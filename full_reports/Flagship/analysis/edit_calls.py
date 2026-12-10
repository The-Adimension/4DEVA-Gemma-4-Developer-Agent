"""Flagship K10-K13: how a Gemma 4 edit call breaks, what goes with it, what v4's fallback scripts did, and the repeat loop.

    python analysis/edit_calls.py extract <kaggle-runs folder>   # traces -> coded CSVs (codes and counts only)
    python analysis/edit_calls.py draw                           # coded CSVs -> figures and numbers

Also draws Part 1's C06 (the same panels as K12) and writes analysis/fallback_numbers.csv.
Runs: v3 run 18; Budget-Fit runs 19, 29, 31; v4 runs 20, 30, 32 (Gemma 4 31B, the same 34 tasks).
A call is "rejected" when the harness answered "mandatory input parameters are not present".
Copyright 2026 Shehab Anwer - The Adimension. Code: Apache 2.0. Figures: CC BY 4.0.
"""
import csv
import glob
import json
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIG = HERE.parent / "figures"
CALLS_CSV = HERE / "edit_calls.csv"
SCRIPTS_CSV = HERE / "heredoc_scripts.csv"
NUMBERS_CSV = HERE / "edit_call_numbers.csv"
CORE = HERE.parent.parent / "Core"
CORE_NUMBERS_CSV = CORE / "analysis" / "fallback_numbers.csv"

RUNS = {18: "v3", 19: "Budget-Fit", 29: "Budget-Fit", 31: "Budget-Fit", 20: "v4", 30: "v4", 32: "v4"}
LOOP_RUNS = {**RUNS, 23: "v4", 27: "v4"}   # every single-agent 31B run on the 34 tasks
LOOP_RUNS_CSV = HERE / "loop_runs.csv"
LOOP_CASE_CSV = HERE / "loop_case.csv"
PARAMS = ("content", "filepath", "new_string", "old_string", "replace_all")
SCHEMA = {"edit_file": {"filepath", "old_string", "new_string", "replace_all"}, "write_file": {"filepath", "content"}}
REQUIRED = {"edit_file": ("filepath", "new_string", "old_string"), "write_file": ("content", "filepath")}
REJECTED = "mandatory input parameters are not present"
SWALLOWED = re.compile(r"(.),\s*(" + "|".join(PARAMS) + r")\s*:", re.S)
HEREDOC = re.compile(r"^\s*(?:cd\s+\S+\s*&&\s*)?python3?\b[^\n]*<<")
WRITES = re.compile(r"\.write\(|write_text\(|open\([^)]*['\"][wa]\+?['\"]")
PYPATH = re.compile(r"['\"]([\w./-]+\.py)['\"]")
QUOTE_TOKEN = '<|"|>'


# ------------------------------------------------------------------ extract
def calls_of(trace):
    out = []
    for s in json.load(open(trace, encoding="utf-8"))["steps"]:
        for tc in s.get("tool_calls") or []:
            out.append({"fn": tc["function_name"], "args": tc.get("arguments") or {},
                        "obs": (s.get("observation") or {}).get("content", "") or "",
                        "prompt": (s.get("metrics") or {}).get("prompt_tokens")})
    return out


def next_action(calls, i):
    if i + 1 >= len(calls):
        return "none"
    a, b = calls[i], calls[i + 1]
    if b["fn"] == a["fn"] and b["args"] == a["args"]:
        return "identical resend"
    if b["fn"] in SCHEMA:
        return "changed edit call"
    if b["fn"] == "run_command" and HEREDOC.search(str(b["args"].get("command", ""))):
        return "here-doc script"
    if b["fn"] == "run_command":
        return "other command"
    return "read or search"


def boundary_class(ch):
    return {"`": "backtick", '"': "double quote"}.get(ch, "other")


def extract(root):
    root = Path(root)
    call_rows, script_rows = [], []
    for run, agent in RUNS.items():
        folder = next(root.glob(f"{run:02d}_*"))
        for trace in sorted(glob.glob(str(folder / "output/diag_out/harness_results/traces/trace_*.json"))):
            task = Path(trace).stem[len("trace_"):]
            calls = calls_of(trace)
            n = len(calls)
            rejected_files = set()
            for i, c in enumerate(calls):
                fn, args = c["fn"], c["args"]
                if fn in SCHEMA:
                    rej = REJECTED in c["obs"]
                    try:
                        status = json.loads(c["obs"]).get("status")
                    except (ValueError, AttributeError):
                        status = None
                    outcome = "rejected" if rej else ("accepted" if status in ("ok", "success") else "other error")
                    values = "\x00".join(f"{k}\x00{v}" for k, v in args.items())
                    m = SWALLOWED.search(values)
                    ticks = values.count("`")
                    bclass = boundary_class(m.group(1)) if m else "none"
                    call_rows.append({
                        "run": run, "agent": agent, "task": task, "repo": task.split("_")[0], "tool": fn,
                        "call_no": i + 1, "calls_in_task": n, "prompt_tokens": c["prompt"], "outcome": outcome,
                        "arg_chars": sum(len(str(k)) + len(str(v)) for k, v in args.items()),
                        "backticks": ticks, "backticks_besides_boundary": ticks - (bclass == "backtick"),
                        "param_name_inside_value": m.group(2) if m else "",
                        "char_before_param_name": bclass,
                        "stray_params": sum(1 for k in args if k not in SCHEMA[fn]),
                        "missing_params": " ".join(p for p in REQUIRED[fn] if p not in args),
                        "quote_token_in_args": int(QUOTE_TOKEN in values),
                        "next_action": next_action(calls, i) if rej else "",
                    })
                    if rej and isinstance(args.get("filepath"), str):
                        rejected_files.add(args["filepath"].lstrip("./"))
                elif fn == "run_command" and HEREDOC.search(str(args.get("command", ""))):
                    cmd = str(args.get("command", ""))
                    writes = bool(WRITES.search(cmd))
                    targets = {p.lstrip("./") for p in PYPATH.findall(cmd)}
                    try:
                        ok = json.loads(c["obs"]).get("exit_code") == 0
                    except (ValueError, AttributeError):
                        ok = False
                    script_rows.append({
                        "run": run, "agent": agent, "task": task, "call_no": i + 1,
                        "wrote_file": "yes" if writes else "no",
                        "file_kind": ("test" if any("test" in t for t in targets) else "source") if writes else "",
                        "after_rejected_edit_of_same_file": ("yes" if targets & rejected_files else "no") if writes else "",
                        "exit_code_0": "yes" if ok else "no",
                    })
    for path, rows in ((CALLS_CSV, call_rows), (SCRIPTS_CSV, script_rows)):
        with open(path, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    print(f"wrote {len(call_rows)} edit calls and {len(script_rows)} here-doc scripts")
    extract_loops(root)


def step_calls(trace):
    """Tool calls with the seconds the model spent producing each one (from the previous step's time stamp)."""
    out, prev = [], None
    for s in json.load(open(trace, encoding="utf-8"))["steps"]:
        tcs = s.get("tool_calls") or []
        t = (s.get("extra") or {}).get("timestamp") or next(((tc.get("extra") or {}).get("timestamp") for tc in tcs), None)
        obs = (s.get("observation") or {}).get("content", "") or ""
        for tc in tcs:
            out.append({"fn": tc["function_name"], "args": tc.get("arguments") or {}, "obs": obs,
                        "start": prev if prev is not None else t, "end": t})
        if t is not None:
            prev = t
    return out


def extract_loops(root):
    """Per task run: rejected edit calls, repeats of the same rejected call, and the time they took (LOOP_RUNS)."""
    run_rows, cases = [], {}
    for run, agent in LOOP_RUNS.items():
        folder = next(Path(root).glob(f"{run:02d}_*"))
        met = {x["instance_id"]: x for x in map(json.loads, open(folder / "output/diag_out/task_metrics.jsonl", encoding="utf-8"))}
        for trace in sorted(glob.glob(str(folder / "output/diag_out/harness_results/traces/trace_*.json"))):
            task = Path(trace).stem[len("trace_"):]
            calls = step_calls(trace)
            rej = [c["fn"] in SCHEMA and REJECTED in c["obs"] for c in calls]
            same = [i > 0 and rej[i - 1] and calls[i]["fn"] == calls[i - 1]["fn"] and calls[i]["args"] == calls[i - 1]["args"]
                    for i in range(len(calls))]
            streak = best = 0
            for i in range(len(calls)):
                streak = streak + 1 if (rej[i] and same[i]) else (1 if rej[i] else 0)
                best = max(best, streak)
            times = [c for c in calls if c["start"] is not None and c["end"] is not None]
            span = (times[-1]["end"] - times[0]["start"]) if times else 0
            x = met[task]
            run_rows.append({
                "run": run, "agent": agent, "task": task, "solved": "yes" if x["resolved"] else "no",
                "termination": x["termination"], "tool_calls_in_trace": len(calls),
                "tool_calls_counted_by_harness": x["tool_calls_used"],
                "edit_calls": sum(c["fn"] in SCHEMA for c in calls), "rejected_edit_calls": sum(rej),
                "identical_resends": sum(same), "identical_resends_rejected": sum(s and r for s, r in zip(same, rej)),
                "longest_identical_rejected_streak": best,
                "seconds_on_rejected_edit_calls": round(sum(c["end"] - c["start"] for c, r in zip(calls, rej)
                                                             if r and c["start"] is not None and c["end"] is not None), 1),
                "seconds_span": round(span, 1),
            })
            cases[(run, task)] = (calls, rej, same)
    with open(LOOP_RUNS_CSV, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(run_rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(run_rows)
    top = max(run_rows, key=lambda r: (r["longest_identical_rejected_streak"], r["rejected_edit_calls"]))
    calls, rej, same = cases[(top["run"], top["task"])]
    t0 = calls[0]["start"]
    with open(LOOP_CASE_CSV, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["run", "task", "call_no", "tool", "rejected", "identical_to_previous_rejected", "start_s", "end_s"])
        for i, (c, r, s) in enumerate(zip(calls, rej, same), 1):
            w.writerow([top["run"], top["task"], i, c["fn"], "yes" if r else "no", "yes" if s else "no",
                        round(c["start"] - t0, 1), round(c["end"] - t0, 1)])
    print(f"wrote {len(run_rows)} task runs and the loop case (run {top['run']}, {top['task']})")


# ------------------------------------------------------------------ analysis
def load(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def cp(k, n, a=0.05):
    from scipy.stats import beta
    lo = beta.ppf(a / 2, k, n - k + 1) if k else 0.0
    hi = beta.ppf(1 - a / 2, k + 1, n - k) if k < n else 1.0
    return lo, hi


def tertiles(vals):
    s = sorted(vals)
    return s[len(s) // 3], s[2 * len(s) // 3]


def analyse():
    C = [r for r in load(CALLS_CSV) if r["outcome"] in ("accepted", "rejected")]
    S = load(SCRIPTS_CSV)
    for r in C:
        r["rej"] = r["outcome"] == "rejected"
        r["pos"] = int(r["call_no"]) / int(r["calls_in_task"])
        r["pt"] = int(r["prompt_tokens"] or 0)
        r["chars"] = int(r["arg_chars"])
        r["code_ticks"] = int(r["backticks_besides_boundary"]) > 0
    rej = [r for r in C if r["rej"]]
    acc = [r for r in C if not r["rej"]]
    N = {}
    N["edit or write calls, accepted"] = len(acc)
    N["edit or write calls, rejected"] = len(rej)
    N["rejected calls with a parameter name inside a value"] = sum(bool(r["param_name_inside_value"]) for r in rej)
    N["accepted calls with a parameter name inside a value"] = sum(bool(r["param_name_inside_value"]) for r in acc)
    for k in ("backtick", "double quote", "other", "none"):
        N[f"rejected calls, character before the swallowed name: {k}"] = sum(r["char_before_param_name"] == k for r in rej)
    for p in ("old_string", "new_string", "filepath", "content"):
        N[f"rejected calls, swallowed parameter: {p}"] = sum(r["param_name_inside_value"] == p for r in rej)
        N[f"rejected calls, missing parameter includes: {p}"] = sum(p in r["missing_params"].split() for r in rej)
    N["rejected calls with stray parameter names"] = sum(int(r["stray_params"]) > 0 for r in rej)
    N["rejected calls with the <|\"|> token inside the arguments"] = sum(int(r["quote_token_in_args"]) for r in rej)
    N["rejected calls whose code has a backtick besides the boundary"] = sum(r["code_ticks"] for r in rej)
    N["accepted calls whose code has a backtick"] = sum(r["code_ticks"] for r in acc)

    # strata for K11
    t1, t2 = tertiles([r["pt"] for r in C])
    strata = [
        ("Agent", [(a, lambda r, a=a: r["agent"] == a) for a in ("v3", "Budget-Fit", "v4")]),
        ("Run", [(f"run {n}", lambda r, n=n: int(r["run"]) == n) for n in (18, 19, 29, 31, 20, 30, 32)]),
        ("Repository", [(x, lambda r, x=x: r["repo"] == x) for x in ("fastapi", "rich")]),
        ("Tool", [(x, lambda r, x=x: r["tool"] == x) for x in ("edit_file", "write_file")]),
        ("Context at the call", [(f"under {t1:,} tokens", lambda r: r["pt"] < t1),
                                 (f"{t1:,} to {t2 - 1:,} tokens", lambda r: t1 <= r["pt"] < t2),
                                 (f"{t2:,} tokens or more", lambda r: r["pt"] >= t2)]),
        ("Point in the task", [("first half of its calls", lambda r: r["pos"] <= 0.5),
                               ("second half of its calls", lambda r: r["pos"] > 0.5)]),
        ("Backtick in the code itself", [("yes", lambda r: r["code_ticks"]), ("no", lambda r: not r["code_ticks"])]),
    ]
    table = []
    for group, items in strata:
        for label, f in items:
            sub = [r for r in C if f(r)]
            k = sum(r["rej"] for r in sub)
            table.append((group, label, k, len(sub)))
    # backtick in the code, within each agent, repository and context band
    within = []
    for gi in (0, 2, 4):
        for label, f in strata[gi][1]:
            for yes in (True, False):
                sub = [r for r in C if f(r) and r["code_ticks"] == yes]
                within.append((label, yes, sum(r["rej"] for r in sub), len(sub)))
    # task-runs holding both kinds of call
    by_tr = defaultdict(list)
    for r in C:
        by_tr[(r["run"], r["task"])].append(r)
    both = [v for v in by_tr.values() if any(r["code_ticks"] for r in v) and any(not r["code_ticks"] for r in v)]
    N["task-runs with calls both with and without a backtick in the code"] = len(both)
    N["in those task-runs, calls with a backtick in the code: rejected"] = sum(r["rej"] for v in both for r in v if r["code_ticks"])
    N["in those task-runs, calls with a backtick in the code: all"] = sum(1 for v in both for r in v if r["code_ticks"])
    N["in those task-runs, calls without a backtick in the code: rejected"] = sum(r["rej"] for v in both for r in v if not r["code_ticks"])
    N["in those task-runs, calls without a backtick in the code: all"] = sum(1 for v in both for r in v if not r["code_ticks"])

    # next action after a rejected call
    nxt = {a: Counter(r["next_action"] for r in rej if r["agent"] == a) for a in ("v3", "Budget-Fit", "v4")}
    for a, cnt in nxt.items():
        for k, v in cnt.items():
            N[f"{a}: rejected calls followed by {k}"] = v
        N[f"{a}: rejected calls"] = sum(cnt.values())
    for run in (18, 19, 29, 31, 20, 30, 32):
        N[f"run {run}: rejected calls"] = sum(int(r["run"]) == run for r in rej)
        N[f"run {run}: identical resends"] = sum(int(r["run"]) == run and r["next_action"] == "identical resend" for r in rej)

    # v4 here-doc scripts
    V = [s for s in S if s["agent"] == "v4"]
    for run in (20, 30, 32):
        sub = [s for s in V if int(s["run"]) == run]
        N[f"run {run}: here-doc scripts"] = len(sub)
        N[f"run {run}: scripts that wrote no file"] = sum(s["wrote_file"] == "no" for s in sub)
        N[f"run {run}: scripts that edited a file after a rejected edit of it"] = sum(s["after_rejected_edit_of_same_file"] == "yes" for s in sub)
        N[f"run {run}: scripts that edited a file with no rejected edit of it before"] = sum(s["after_rejected_edit_of_same_file"] == "no" for s in sub)
    N["v4: here-doc scripts"] = len(V)
    N["v4: scripts that wrote no file"] = sum(s["wrote_file"] == "no" for s in V)
    N["v4: scripts that edited a file"] = sum(s["wrote_file"] == "yes" for s in V)
    N["v4: scripts that edited a source file"] = sum(s["file_kind"] == "source" for s in V)
    N["v4: scripts that edited a test file"] = sum(s["file_kind"] == "test" for s in V)
    N["v4: edits by script after a rejected edit of the same file"] = sum(s["after_rejected_edit_of_same_file"] == "yes" for s in V)
    N["v4: scripts with exit code 0"] = sum(s["exit_code_0"] == "yes" for s in V)
    N["Budget-Fit: here-doc scripts"] = sum(s["agent"] == "Budget-Fit" for s in S)
    N["v3: here-doc scripts"] = sum(s["agent"] == "v3" for s in S)
    return C, rej, N, table, within, nxt, (t1, t2)


def example(rej):
    """The most common pattern among v4's rejected calls, then the first such call in run order."""
    v4 = [r for r in rej if r["agent"] == "v4"]
    key = lambda r: (r["tool"], r["char_before_param_name"], r["param_name_inside_value"], int(r["stray_params"]) > 0)
    mode = Counter(map(key, v4)).most_common(1)[0]
    pick = sorted((r for r in v4 if key(r) == mode[0]), key=lambda r: (int(r["run"]), r["task"], int(r["call_no"])))[0]
    return pick, mode


# ------------------------------------------------------------------ drawing
def style():
    meta = os.environ.get("FOURDEVA_META") or next((str(p / "4DEVA-Meta") for p in HERE.parents if (p / "4DEVA-Meta").is_dir()), None)
    sys.path.insert(0, str(Path(meta) / "data-visualisation"))
    import fourdeva_style as st
    return st


SOURCE = ("Data: analysis/edit_calls.csv, heredoc_scripts.csv · Kaggle notebooks habanwer/gemma4-deva-l3-s34-v3, "
          "-bfng and -v4 (runs 18-20, 29-32)")


def k10(st, rej, N, pick, mode):
    from matplotlib.patches import FancyBboxPatch
    fig = st.figure("wide")
    ax = fig.add_axes([0.02, 0.10, 0.96, 0.74])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    def seg(x, y, w, label, fill, txt=None, size=12.5, bold=False):
        ax.add_patch(FancyBboxPatch((x, y), w, 7.5, boxstyle="round,pad=0.25,rounding_size=0.8",
                                    facecolor=fill, edgecolor=st.GRID, linewidth=1.2))
        ax.text(x + w / 2, y + 3.75, label, ha="center", va="center", fontsize=size, color=txt or st.TEXT,
                fontweight="bold" if bold else "normal", family="DejaVu Sans Mono")
        return x + w + 0.6

    tok, code, bad = "#dfe7f5", st.BG, "#fde3cf"
    ax.text(0, 95, "1 · The format the model is asked to write (Gemma 4 chat template; strings are closed by the token <|\"|>)",
            fontsize=15, fontweight="bold", va="center")
    x = 0.6
    for lab, fill, w in (("call:edit_file{filepath:", tok, 17), ('<|"|>', tok, 4.6), ("path", code, 5), ('<|"|>', tok, 4.6),
                         (",new_string:", tok, 9.5), ('<|"|>', tok, 4.6), ("new code", code, 9), ('<|"|>', tok, 4.6),
                         (",old_string:", tok, 9.5), ('<|"|>', tok, 4.6), ("old code", code, 9), ('<|"|>', tok, 4.6), ("}", tok, 2.4)):
        x = seg(x, 82, w, lab, fill)

    run, task = pick["run"], pick["task"]
    ax.text(0, 70, f"2 · One recorded call: v4 run {run}, task {task}, tool call {pick['call_no']} of {pick['calls_in_task']}, "
                   f"{int(pick['prompt_tokens']):,} tokens of context", fontsize=15, fontweight="bold", va="center")
    x = 0.6
    for lab, fill, w in (("call:edit_file{filepath:", tok, 17), ('<|"|>', tok, 4.6), ("path", code, 5), ('<|"|>', tok, 4.6),
                         (",new_string:", tok, 9.5), ('<|"|>', tok, 4.6), ("new code", code, 9), ("`", bad, 2.4),
                         (",old_string:", bad, 9.5), ('<|"|>', tok, 4.6), ("old code", bad, 9), ('<|"|>', tok, 4.6), ("}", tok, 2.4)):
        x = seg(x, 57, w, lab, fill)
    ax.annotate("a backtick where the closing\n<|\"|> belongs", xy=(68.1, 57), xytext=(58, 44), fontsize=12.5, color=st.BUDGET_FIT,
                ha="center", arrowprops=dict(arrowstyle="->", color=st.BUDGET_FIT))
    ax.annotate("new_string runs on: it swallows\nthe name ,old_string: as text", xy=(74.6, 57), xytext=(80, 44), fontsize=12.5,
                color=st.BUDGET_FIT, ha="center", arrowprops=dict(arrowstyle="->", color=st.BUDGET_FIT))
    ax.text(0, 32, f"3 · What the harness received: filepath and new_string, {pick['stray_params']} stray parameter name(s) cut from the old code "
                   f"at ':' and ',', and no old_string.", fontsize=14, va="center")
    ax.text(0, 25, f"   Harness answer: edit_file() failed, mandatory input parameters are not present: {pick['missing_params']}.",
            fontsize=14, va="center", family="DejaVu Sans Mono", color=st.MUTED)
    ax.text(0, 18, f"   Next tool call: {pick['next_action']}, with the same rejection. The code in this call also holds backticks of its own "
                   f"({pick['backticks_besides_boundary']} besides the boundary).", fontsize=14, va="center")
    n = N["edit or write calls, rejected"]
    ax.text(0, 5, (f"Across all {n} rejected edit and write calls (runs 18-20, 29-32): a parameter name sits inside a value in "
                   f"{N['rejected calls with a parameter name inside a value']}; in accepted calls, "
                   f"{N['accepted calls with a parameter name inside a value']} of {N['edit or write calls, accepted']}.\n"
                   f"The character just before the swallowed name: backtick {N['rejected calls, character before the swallowed name: backtick']}, "
                   f"double quote {N['rejected calls, character before the swallowed name: double quote']}, "
                   f"other {N['rejected calls, character before the swallowed name: other']}.\n"
                   f"The example's pattern (edit_file, backtick, old_string swallowed, stray names) is shared by {mode[1]} of v4's "
                   f"{sum(r['agent'] == 'v4' for r in rej)} rejected calls, the most common one."), fontsize=13.5, va="center", color=st.TEXT)
    st.frame(fig, "How a Gemma 4 edit call is rejected",
             "A string runs past its end because its closing token is missing; the next parameter's name becomes text, and that "
             "parameter never arrives.\nCode text is not shown: the boxes give its place. Descriptive counts, not a test.",
             SOURCE, "4DEVA · K10")
    st.save(fig, FIG / "k10_how_an_edit_call_breaks.png")


def k11(st, table, within, tt):
    fig = st.figure("wide")
    ax = fig.add_axes([0.22, 0.13, 0.33, 0.63])
    y, ticks, labs, last = 0, [], [], None
    for group, label, k, n in table:
        if group != last:
            if last is not None:
                y += 0.6
            ax.text(-0.02, y, group, ha="right", va="center", fontsize=12.5, fontweight="bold", transform=ax.get_yaxis_transform())
            y += 1
            last = group
        lo, hi = cp(k, n)
        ax.plot([lo, hi], [y, y], color=st.V4, linewidth=2.5)
        ax.scatter([k / n], [y], s=70, color=st.V4, zorder=3)
        ax.text(1.0, y, f"{k} of {n}", va="center", fontsize=11.5, transform=ax.get_yaxis_transform())
        ticks.append(y)
        labs.append(label)
        y += 1
    ax.set_yticks(ticks, labs, fontsize=11.5)
    ax.invert_yaxis()
    ax.set_xlim(0, 0.8)
    ax.set_xticks([0, 0.2, 0.4, 0.6, 0.8], ["0%", "20%", "40%", "60%", "80%"])
    ax.set_xlabel("edit and write calls rejected (exact 95% intervals)")
    ax.grid(True, axis="x", color=st.GRID)
    ax.set_title("Rejected share, one variable at a time", loc="left", fontsize=13, color=st.MUTED)

    bx = fig.add_axes([0.77, 0.13, 0.20, 0.63])
    for i, (label, yes, k, n) in enumerate(within):
        yy = i // 2 + (0.18 if yes else -0.18)
        col = st.BUDGET_FIT if yes else st.V4
        if n:
            lo, hi = cp(k, n)
            bx.plot([lo, hi], [yy, yy], color=col, linewidth=2.5)
            bx.scatter([k / n], [yy], s=70, color=col, zorder=3)
            bx.text(hi + 0.02, yy, f"{k} of {n}", va="center", fontsize=11)
    bx.set_yticks(range(len(within) // 2), [w[0] for w in within[::2]], fontsize=11.5)
    bx.invert_yaxis()
    bx.set_xlim(0, 1.25)
    bx.set_xticks([0, 0.5, 1], ["0%", "50%", "100%"])
    bx.grid(True, axis="x", color=st.GRID)
    bx.set_title("Backtick in the code:\nyes (orange), no (blue)", loc="left", fontsize=13, color=st.MUTED)
    st.frame(fig, "A backtick in the code goes with rejection in every group checked",
             "Accepted and rejected edit and write calls, Gemma 4 31B, seven runs. Exploratory, not pre-registered; rows overlap.\nThe backtick in the closing token's place is not counted as code. Argument size is left out: a rejected "
             "call loses part of its text.",
             SOURCE, "4DEVA · K11")
    st.save(fig, FIG / "k11_what_goes_with_rejected_calls.png")


def k12(st, N, nxt, tag="4DEVA · K12", path=None, source=None):
    import numpy as np
    fig = st.figure("wide")
    ax = fig.add_axes([0.07, 0.16, 0.36, 0.60])
    parts = (("scripts that wrote no file", st.GRID, "wrote no file (ran or tested code)"),
             ("scripts that edited a file after a rejected edit of it", st.V4, "edited a file after a rejected edit of it"),
             ("scripts that edited a file with no rejected edit of it before", st.BUDGET_FIT, "edited a file with no rejected edit before"))
    for i, run in enumerate((20, 30, 32)):
        b = 0
        for key, col, _ in parts:
            v = N[f"run {run}: {key}"]
            ax.bar(i, v, bottom=b, color=col, width=0.6)
            if v >= 4:
                ax.text(i, b + v / 2, f"{v}", ha="center", va="center", fontsize=12)
            elif v:
                ax.text(i + 0.33, b + v / 2 + (2.2 if col == st.BUDGET_FIT else -0.6), f"{v}", ha="left", va="center", fontsize=12)
            b += v
        ax.text(i, b + 1.5, f"{b}", ha="center", fontsize=12.5, fontweight="bold")
    ax.set_xticks(range(3), ["v4 run 20", "v4 run 30", "v4 run 32"])
    ax.set_ylabel("python here-document scripts")
    ax.set_ylim(0, 92)
    ax.set_title("What v4's here-document scripts did", loc="left", fontsize=13, color=st.MUTED)
    ax.legend(handles=[__import__("matplotlib.patches", fromlist=["Patch"]).Patch(color=c, label=l) for _, c, l in parts],
              loc="upper left", fontsize=11)
    bx = fig.add_axes([0.56, 0.16, 0.41, 0.60])
    cats = ("identical resend", "changed edit call", "here-doc script", "other command", "read or search", "none")
    for k, (arm, col) in enumerate((("Budget-Fit", st.BUDGET_FIT), ("v4", st.V4))):
        vals = [nxt[arm].get(c, 0) for c in cats]
        ys = np.arange(len(cats)) + k * 0.38
        bx.barh(ys, vals, height=0.34, color=col, label=f"{arm}: {sum(vals)} rejected calls, three runs")
        for yy, v in zip(ys, vals):
            bx.text(v + 0.8, yy, f"{v}", va="center", fontsize=12)
    bx.set_yticks(np.arange(len(cats)) + 0.19, cats)
    bx.invert_yaxis()
    bx.set_xlabel("rejected edit and write calls")
    bx.set_title("The next tool call after a rejected call", loc="left", fontsize=13, color=st.MUTED)
    bx.legend(loc="lower right")
    st.frame(fig, "v4's fallback fired on its trigger, but did not stop identical resends",
             f"{N['v4: here-doc scripts']} here-document scripts in v4's three runs; {N['v4: scripts that edited a file']} edited a file, "
             f"{N['v4: edits by script after a rejected edit of the same file']} of them after a rejected edit of that file. "
             "Descriptive counts, not a test.\nThe rule tells the model not to resend a rejected call unchanged.",
             source or SOURCE, tag)
    st.save(fig, path or FIG / "k12_what_the_fallback_did.png")


def sign_p(a, b):
    from math import comb
    n = a + b
    return 1.0 if n == 0 else min(1.0, 2 * sum(comb(n, i) for i in range(min(a, b) + 1)) / 2 ** n)


def loop_numbers():
    R = load(LOOP_RUNS_CSV)
    for r in R:
        r["s"] = r["solved"] == "yes"
        r["k"] = int(r["longest_identical_rejected_streak"])
    N = {"loop: task runs (nine single-agent 31B runs)": len(R)}
    N["loop: identical resends of a rejected call"] = sum(int(r["identical_resends"]) for r in R)
    N["loop: identical resends rejected again"] = sum(int(r["identical_resends_rejected"]) for r in R)
    N["loop: minutes on rejected edit calls"] = round(sum(float(r["seconds_on_rejected_edit_calls"]) for r in R) / 60)
    N["loop: minutes of agent span"] = round(sum(float(r["seconds_span"]) for r in R) / 60)
    buckets = [("none", 0, 0), ("1-2 in a row", 1, 2), ("3-7 in a row", 3, 7), ("8 or more in a row", 8, 10 ** 6)]
    for lab, lo, hi in buckets:
        g = [r for r in R if lo <= r["k"] <= hi]
        N[f"loop: task runs, longest repeat {lab}"] = len(g)
        N[f"loop: solved, longest repeat {lab}"] = sum(r["s"] for r in g)
    E = [r for r in R if int(r["edit_calls"]) > 0]
    by = defaultdict(list)
    for r in E:
        by[r["task"]].append(r)
    a = b = n = 0
    for v in by.values():
        y = [r for r in v if int(r["rejected_edit_calls"])]
        z = [r for r in v if not int(r["rejected_edit_calls"])]
        if y and z:
            n += 1
            ry, rz = sum(r["s"] for r in y) / len(y), sum(r["s"] for r in z) / len(z)
            a += rz > ry
            b += ry > rz
    N["loop: tasks with runs both with and without a rejected edit"] = n
    N["loop: of those, solved more often without a rejected edit"] = a
    N["loop: of those, solved more often with a rejected edit"] = b
    N["loop: sign test p"] = round(sign_p(a, b), 3)
    top = max(R, key=lambda r: (r["k"], int(r["rejected_edit_calls"])))
    for k in ("run", "agent", "task", "termination", "tool_calls_in_trace", "tool_calls_counted_by_harness",
              "rejected_edit_calls", "longest_identical_rejected_streak", "seconds_on_rejected_edit_calls", "seconds_span"):
        v = top[k]
        N[f"loop case: {k}"] = float(v) if k.startswith("seconds") else (int(v) if str(v).isdigit() else v)
    same_task = [r for r in R if r["task"] == top["task"] and r["agent"] == "v4" and int(r["run"]) in (20, 30, 32)]
    N["loop case: v4 runs 20, 30, 32 solving the same task"] = sum(r["s"] for r in same_task)
    return N, buckets, R


def k13(st, N, buckets, R):
    from matplotlib.patches import Patch
    C = load(LOOP_CASE_CSV)
    fig = st.figure("wide")
    ax = fig.add_axes([0.06, 0.45, 0.90, 0.30])
    col = {("yes", "yes"): st.BUDGET_FIT, ("yes", "no"): "#e9a77a", ("no", "no"): st.V4}
    for c in C:
        s, e = float(c["start_s"]), float(c["end_s"])
        ax.barh(0, max(e - s, 0.8), left=s, height=0.6, color=col[(c["rejected"], c["identical_to_previous_rejected"])],
                edgecolor=st.BG, linewidth=0.6)
    ax.axvline(480, color=st.TEXT, linestyle=(0, (4, 3)), linewidth=1.4)
    ax.text(478, 0.42, "8-minute cap", ha="right", va="bottom", fontsize=12)
    ax.axhline(0.55, color=st.PANEL, linewidth=0)
    ax.set_xlim(0, 500)
    ax.set_ylim(-0.5, 1.1)
    ax.set_yticks([])
    ax.set_xlabel("seconds since the task started (each bar is one tool call, from the previous step to this call)")
    ax.legend(handles=[Patch(color=st.V4, label="other tool call"), Patch(color="#e9a77a", label="rejected edit call"),
                       Patch(color=st.BUDGET_FIT, label="the same rejected call, sent again unchanged")],
              loc="upper left", ncol=3, fontsize=12)
    ax.set_title(f"Budget-Fit run {N['loop case: run']}, task {N['loop case: task']}: "
                 f"{N['loop case: tool_calls_in_trace']} tool calls, {N['loop case: rejected_edit_calls']} rejected, "
                 f"{N['loop case: longest_identical_rejected_streak']} identical in a row; the harness counted "
                 f"{N['loop case: tool_calls_counted_by_harness']} calls", loc="left", fontsize=13, color=st.MUTED, pad=8)
    bx = fig.add_axes([0.20, 0.11, 0.28, 0.22])
    labs = [lab for lab, _, _ in buckets]
    n = [N[f"loop: task runs, longest repeat {lab}"] for lab in labs]
    s = [N[f"loop: solved, longest repeat {lab}"] for lab in labs]
    for i, (k, m) in enumerate(zip(s, n)):
        lo, hi = cp(k, m)
        bx.plot([lo, hi], [i, i], color=st.BUDGET_FIT, linewidth=2.5)
        bx.scatter([k / m], [i], s=70, color=st.BUDGET_FIT, zorder=3)
        bx.text(1.02, i, f"{k} of {m} solved", va="center", fontsize=12, transform=bx.get_yaxis_transform())
    bx.set_yticks(range(len(labs)), labs, fontsize=11.5)
    bx.set_ylabel("longest run of the same\nrejected call", fontsize=11.5)
    bx.invert_yaxis()
    bx.set_xlim(0, 1)
    bx.set_xticks([0, 0.5, 1], ["0%", "50%", "100%"])
    bx.grid(True, axis="x", color=st.GRID)
    bx.set_title(f"All {N['loop: task runs (nine single-agent 31B runs)']} task runs, solved share (pooled, not adjusted for task)",
                 loc="left", fontsize=13, color=st.MUTED)
    cx = fig.add_axes([0.66, 0.11, 0.30, 0.22])
    cx.axis("off")
    lines = [("identical resends of a rejected call", f"{N['loop: identical resends of a rejected call']} calls"),
             ("rejected again", f"{N['loop: identical resends rejected again']} calls"),
             ("time on rejected edit calls, all runs",
              f"{N['loop: minutes on rejected edit calls']} of {N['loop: minutes of agent span']} min"),
             ("same task: worse with a rejected edit",
              f"{N['loop: of those, solved more often without a rejected edit']} of "
              f"{N['loop: of those, solved more often without a rejected edit'] + N['loop: of those, solved more often with a rejected edit']} tasks"),
             ("sign test, chosen after the runs", f"p = {N['loop: sign test p']}")]
    for i, (k, v) in enumerate(lines):
        cx.text(0, 0.9 - i * 0.21, k, fontsize=12.5, color=st.MUTED, va="center")
        cx.text(1, 0.9 - i * 0.21, v, fontsize=12.5, fontweight="bold", ha="right", va="center")
    st.frame(fig, "Gemma 4 can resend the same broken edit call until the clock runs out",
             f"The harness rejects the call and the model sends it again unchanged. Here the harness counted "
             f"{N['loop case: tool_calls_counted_by_harness']} of {N['loop case: tool_calls_in_trace']} calls, so the call limit never "
             f"stopped it; the 8-minute cap did.\n{N['loop case: seconds_on_rejected_edit_calls']:.0f} of "
             f"{N['loop case: seconds_span']:.0f} s went to rejected edit calls. Exploratory; nine runs of Budget-Fit, v3 and v4.",
             "Data: analysis/loop_runs.csv, loop_case.csv · Kaggle notebooks habanwer/gemma4-deva-l3-s34-v3, -bfng, "
             "-v4 and -v4ctl (runs 18-20, 23, 27, 29-32)", "4DEVA · K13")
    st.save(fig, FIG / "k13_the_repeat_loop.png")


def source_of(key):
    if key.startswith("loop"):
        return "loop_runs.csv"
    return "heredoc_scripts.csv" if "script" in key and "followed by" not in key else "edit_calls.csv"


def draw():
    st = style()
    C, rej, N, table, within, nxt, tt = analyse()
    pick, mode = example(rej)
    for group, label, k, n in table:
        N[f"rejected share, {group}: {label}: rejected"] = k
        N[f"rejected share, {group}: {label}: all"] = n
    for label, yes, k, n in within:
        N[f"{label}, backtick in the code {'yes' if yes else 'no'}: rejected"] = k
        N[f"{label}, backtick in the code {'yes' if yes else 'no'}: all"] = n
    N["example: run"], N["example: task"], N["example: call"] = pick["run"], pick["task"], pick["call_no"]
    N["example pattern: v4 rejected calls sharing it"] = mode[1]
    LN, buckets, LR = loop_numbers()
    N.update(LN)
    with open(NUMBERS_CSV, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["number", "value", "source"])
        for k, v in N.items():
            w.writerow([k, v, source_of(k)])
    k10(st, rej, N, pick, mode)
    k11(st, table, within, tt)
    k12(st, N, nxt)
    k13(st, N, buckets, LR)
    keep = [k for k in N if k.startswith(("v4:", "Budget-Fit:", "v3:")) or "here-doc" in k or "script" in k
            or k.endswith(("rejected calls", "identical resends"))]
    with open(CORE_NUMBERS_CSV, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["number", "value", "source"])
        for k in keep:
            w.writerow([k, N[k], "analysis/" + source_of(k)])
    k12(st, N, nxt, "4DEVA-Core · C06", CORE / "figures" / "c06_what_the_fallback_did.png",
        "Data: analysis/fallback_numbers.csv (from the Flagship edit_calls.py) · Kaggle notebooks "
        "habanwer/gemma4-deva-l3-s34-bfng and -v4, versions 1-3")
    print(f"wrote {len(N)} numbers, K10-K13, C06 and {len(keep)} Part 1 numbers")


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "extract":
        extract(sys.argv[2])
    elif len(sys.argv) == 2 and sys.argv[1] == "draw":
        draw()
    else:
        sys.exit(__doc__)
