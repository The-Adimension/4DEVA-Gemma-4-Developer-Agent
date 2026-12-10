"""Figures and numbers of 4DEVA & Models, part 2: M01-M05 and models_numbers.csv.

    python models_figures.py

Reads only release tables (all paths from the release root, found by walking up to the folder holding 4DEVA-Meta/):
  4DEVA-Meta/data/runs/runs.csv, task_runs.csv              run and task outcomes
  4DEVA-Meta/calls/3-dataset/tool_events.csv, reply_events   coded tool calls and replies
  4DEVA-Meta/data/model/parse_trace_replay.csv               59 recorded replies through vLLM's gemma4 parser
  4DEVA-Meta/data/model/feasibility_*.csv                    four model sizes on the competition stack (playground-check)
  4DEVA-Model/notebooks/gemma4-deva-s2-replay-*/output/      replay A and B (codes only)
Writes 4DEVA-SUBMISSION-Kaggle/2-Model/figures/M01-M05 (PNG, SVG) and 2-Model/analysis/models_numbers.csv (every number the writeup uses).
"""
import csv
import sys
from collections import Counter, defaultdict
from math import comb
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RELEASE = next(p for p in HERE.parents if (p / "4DEVA-Meta").is_dir())
sys.path.insert(0, str(RELEASE / "4DEVA-Meta" / "data-visualisation"))
import fourdeva_style as st  # noqa: E402

DATA = RELEASE / "4DEVA-Meta" / "data"
CALLS = RELEASE / "4DEVA-Meta" / "calls" / "3-dataset"
NB = RELEASE / "4DEVA-Model" / "notebooks"
FIG = HERE.parent / "figures"
FIG.mkdir(exist_ok=True)
BF, V4, M12 = ("19", "29", "31"), ("20", "30", "32"), "21"
FAILS = ("CMD_FAIL", "ARG_REJECT", "READ_FAIL", "EDIT_MISS", "WRITE_REFUSED", "ARG_INVALID")
NUMS = []


def rows(p):
    return list(csv.DictReader(open(p, encoding="utf-8")))


def note(name, value, source):
    NUMS.append({"number": name, "value": value, "source": source})
    return value


def sign_p(a, b):
    """Exact two-sided sign test on discordant pairs."""
    n, k = a + b, min(a, b)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n) if n else 1.0


def style(ax):
    ax.tick_params(length=0)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(st.GRID)
    ax.grid(True, axis="y", color=st.GRID)


runs = {r["n"]: r for r in rows(DATA / "runs" / "runs.csv")}
TR = rows(DATA / "runs" / "task_runs.csv")
by = defaultdict(dict)
for t in TR:
    by[t["run"]][t["instance_id"]] = t
solved = lambda n, k: by[runs[n]["run"]].get(k, {}).get("resolved") in ("1", "True", "true")  # noqa: E731
T19 = [k for k, v in by[runs[M12]["run"]].items() if v["status"] == "ran"]
TE, RE = rows(CALLS / "tool_events.csv"), rows(CALLS / "reply_events.csv")


order_all = ("20", "30", "32", "21")


def m01():
    """Same bundle (v4), same 19 tasks: 12B (run 21) against 31B (runs 20, 30, 32)."""
    logs = {r["run"]: r for r in rows(DATA / "runs" / "run_logs.csv")}
    for n in order_all:
        note(f"generated tokens per wall-clock second, run {n}", runs[n]["generated_tokens_per_wall_s"], "runs.csv")
        note(f"requests in flight, maximum, run {n}", logs[runs[n]["run"]]["running_max"], "run_logs.csv")
    steps = rows(DATA / "runs" / "llm_steps.csv")
    for n in BF + V4 + (M12,):
        c = [int(x["completion_tokens"]) for x in steps if x["run"] == runs[n]["run"] and x["completion_tokens"]]
        note(f"model calls over 4,096 generated tokens, run {n}", sum(v > 4096 for v in c), "llm_steps.csv")
        note(f"most tokens generated in one call, run {n}", max(c), "llm_steps.csv")
        note(f"edit-fallback uses, run {n}", sum(x["fallback"] == "1" for x in TE if x["run_no"] == n), "tool_events.csv")
    src = "runs.csv, task_runs.csv"
    labels = ["31B · run 20", "31B · run 30", "31B · run 32", "12B · run 21"]
    order = list(V4) + [M12]
    sol = [note(f"solved on the 19 tasks, run {n}", sum(solved(n, k) for k in T19), src) for n in order]
    cap = [note(f"tasks ended at a time or tool cap on the 19 tasks, run {n}",
                sum(by[runs[n]["run"]][k]["termination"] in ("time_budget", "tool_budget") for k in T19), src) for n in order]
    tpr = [note(f"generated tokens per request, run {n}", round(float(runs[n]["generated_tokens"]) / float(runs[n]["vllm_requests"])), src) for n in order]
    med = [note(f"median agent seconds per task on the 19 tasks, run {n}",
                round(float(np.median([float(by[runs[n]["run"]][k]["agent_elapsed_s"]) for k in T19])), 1), src) for n in order]
    for n in V4:
        a = sum(solved(M12, k) and not solved(n, k) for k in T19)
        b = sum(solved(n, k) and not solved(M12, k) for k in T19)
        note(f"run 21 against run {n}: solved only by 12B / only by 31B / sign-test p", f"{a} / {b} / {sign_p(a, b):.4f}", src)
    fig = st.figure("wide")
    cols = [st.V4, st.V4, st.V4, st.GEMMA_12B]
    for i, (vals, title, unit) in enumerate(((sol, "tasks solved", "of 19"), (cap, "tasks ended at a cap", "of 19"),
                                              (tpr, "tokens generated per request", "tokens"), (med, "agent time per task", "median s"))):
        ax = fig.add_axes([0.05 + i * 0.24, 0.2, 0.19, 0.55])
        ax.bar(range(4), vals, color=cols, width=0.65)
        for j, v in enumerate(vals):
            ax.text(j, v, f"{v:g}", ha="center", va="bottom", fontsize=10, color=st.TEXT)
        ax.set_xticks(range(4), labels, rotation=35, ha="right", fontsize=8)
        ax.set_title(title, loc="left", fontsize=12, color=st.TEXT)
        ax.set_ylabel(unit)
        style(ax)
    st.frame(fig, "Same agent design, two model sizes",
             "Bundle v4, task set S34, temperature 0.2, output limit 6,144, budget 28 calls / 8 min; the 19 tasks run 21 reached before it stopped.\n"
             "12B solved 6, each 31B run 15-16. 12B generated about twice the tokens per wall-clock second (62 against 32),\n"
             "yet its tasks took longer: it wrote 2.6x the tokens per request.",
             "Data: 4DEVA-Meta/data/runs/runs.csv, task_runs.csv", "4DEVA & Models · M01")
    st.save(fig, FIG / "m01_same_design_two_sizes.png")


def m02():
    """Model change against tool-call design change: solved share and coded failures per run."""
    groups = [("Budget-Fit · 31B", BF, st.BUDGET_FIT), ("v4 · 31B", V4, st.V4), ("v4 · 12B", (M12,), st.GEMMA_12B)]
    fig = st.figure("wide")
    panels = [("solved share", "share of tasks run"), ("tool calls failed", "per 1,000 tool calls"),
              ("replies with markers, loop, cut or raw call text", "per 1,000 replies")]
    vals = {}
    for n in BF + V4 + (M12,):
        t = [x for x in TE if x["run_no"] == n]
        r = [x for x in RE if x["run_no"] == n]
        vals[n] = (note(f"solved share, run {n}", round(int(runs[n]["resolved"]) / int(runs[n]["tasks_ran"]), 3), "runs.csv"),
                   note(f"tool calls failed per 1,000, run {n}", round(1000 * sum(x["status_code"] in FAILS for x in t) / len(t), 1), "tool_events.csv"),
                   note(f"marker, loop or cut replies per 1,000, run {n}",
                        round(1000 * sum(x["reply_code"] in ("MARKERS", "LOOP", "CUT_AT_LIMIT", "RAW_CALL") for x in r) / len(r), 1), "reply_events.csv"))
    labels = []
    for i, (title, unit) in enumerate(panels):
        ax = fig.add_axes([0.06 + i * 0.32, 0.2, 0.26, 0.55])
        for g, (lab, ns, col) in enumerate(groups):
            ys = [vals[n][i] for n in ns]
            ax.scatter([g] * len(ys), ys, color=col, s=70, zorder=3)
            ax.plot([g - 0.25, g + 0.25], [np.mean(ys)] * 2, color=col, linewidth=2)
            same = defaultdict(list)
            for n, y in zip(ns, ys):
                same[y].append(n)
            labels.append((g, same))
        lo, hi = ax.get_ylim() if i else (0, 1)
        gap = (hi - lo) * 0.045
        for g, same in labels:
            placed = []
            for y in sorted(same):
                yy = max([y] + [p + gap for p in placed])
                placed.append(yy)
                ax.text(g + 0.3, yy, "run " + ", ".join(same[y]), fontsize=9, color=st.MUTED, va="center")
        labels.clear()
        ax.set_xticks(range(3), [g[0] for g in groups], fontsize=9)
        ax.set_xlim(-0.5, 2.9)
        ax.set_title(title, loc="left", fontsize=12, color=st.TEXT)
        ax.set_ylabel(unit)
        if i == 0:
            ax.set_ylim(0, 1)
        style(ax)
    st.frame(fig, "What moved the outcome: the model, more than our four edits",
             "Left to right: 31B with the public Budget-Fit bundle, 31B with v4 (Budget-Fit plus two prompt edits, output limit 8,192 to 6,144, thinking budget\n"
             "4,096 to 2,048), three runs each, same 34 tasks; then 12B with v4 (19 tasks). Dots: runs; line: mean. Edits moved 31B within its rerun spread.",
             "Data: 4DEVA-Meta/data/runs/runs.csv; 4DEVA-Meta/calls/3-dataset/tool_events.csv, reply_events.csv", "4DEVA & Models · M02")
    st.save(fig, FIG / "m02_size_against_design.png")


def m03():
    """Fix attempts: parser repairs (replay A) and generation settings (replay B), 12B against 31B."""
    A = rows(NB / "gemma4-deva-s2-replay-a/output/replay_a/replay_a.csv")
    B12 = rows(NB / "gemma4-deva-s2-replay-b/output/replay_out/replay_b_codes.csv")
    B31 = rows(NB / "gemma4-deva-s2-replay-b-31b/output/replay_out/replay_b_codes.csv")
    src_a, src_b = "replay_a.csv", "replay_b_codes.csv"
    fig = st.figure("wide")
    ax = fig.add_axes([0.06, 0.2, 0.26, 0.55])
    reps = ["as recorded", "markers removed", "separator fixed", "both"]
    rep_lab = ["as\nrecorded", "markers\nremoved", "separator\nfixed", "both"]
    for k, (n, col, lab) in enumerate((("21", st.GEMMA_12B, "12B · run 21"), ("32", st.V4, "31B · run 32"))):
        g = [r for r in A if r["run"] == n and r["valid_tool_call"] == "0"]
        note(f"replay A: replies without a call, run {n}", len(g), src_a)
        rec = [sum(str(r[x]).startswith("call") for r in g) for x in reps]
        for x, v in zip(reps, rec):
            note(f"replay A: recovered by '{x}', run {n}", v, src_a)
        ax.bar(np.arange(4) + (k - 0.5) * 0.35, [len(g)] * 4, width=0.33, color=col, alpha=0.25)
        ax.bar(np.arange(4) + (k - 0.5) * 0.35, rec, width=0.33, color=col, label=f"{lab}: {len(g)} replies without a call")
    ax.set_xticks(range(4), rep_lab, fontsize=9)
    ax.set_ylabel("replies (faint: without a call; solid: recovered)")
    ax.set_title("A · parser repairs: 0 recovered", loc="left", fontsize=12, color=st.TEXT)
    ax.set_ylim(0, 45)
    ax.legend(loc="upper left", labelcolor=st.TEXT, fontsize=9, frameon=False)
    style(ax)
    setups = ["S0", "S1", "S2", "S3"]
    names = {"S0": "as run", "S1": "model-card\nsampling", "S2": "loop stop", "S3": "both"}
    for i, (meas, title, pred) in enumerate((("loop or at the output limit", "B · loop or at the limit", lambda r: r["kind"] == "loop" or r["hit_token_cap"] == "True"),
                                              ("replies with thought markers", "B · thought markers", lambda r: r["kind"] == "markers"))):
        ax = fig.add_axes([0.40 + i * 0.30, 0.2, 0.25, 0.55])
        for k, (B, col, lab) in enumerate(((B12, st.GEMMA_12B, "12B (81 replies per setup)"), (B31, st.V4, "31B (57 replies per setup)"))):
            ys = []
            for s in setups:
                g = [r for r in B if r["setup"] == s and not r["error"]]
                v = sum(pred(r) for r in g)
                ys.append(v)
                note(f"replay B {lab[:3]}: {meas}, {s}", v, src_b)
                if i == 0:
                    note(f"replay B {lab[:3]}: valid tool calls, {s}", sum(r["valid_tool_call"] == "True" for r in g), src_b)
            ax.bar(np.arange(4) + (k - 0.5) * 0.35, ys, width=0.33, color=col, label=lab)
            for j, v in enumerate(ys):
                ax.text(j + (k - 0.5) * 0.35, v, str(v), ha="center", va="bottom", fontsize=9, color=st.TEXT)
        ax.set_xticks(range(4), [names[s] for s in setups], fontsize=9)
        ax.set_title(title, loc="left", fontsize=12, color=st.TEXT)
        ax.set_ylabel("replies")
        ax.yaxis.set_major_locator(__import__("matplotlib").ticker.MaxNLocator(integer=True))
        if i == 0:
            ax.legend(loc="upper right", labelcolor=st.TEXT, fontsize=9)
        style(ax)
    st.frame(fig, "Can the parser or the settings fix 12B?",
             "A: every recorded reply without a call, re-parsed by vLLM's gemma4 parser after three repairs: none became a call.\n"
             "B: recorded requests re-sent, 3 repeats: model-card sampling removed 12B's runaway replies with no fewer valid calls; 31B unchanged.",
             "Data: 4DEVA-Model/notebooks/gemma4-deva-s2-replay-a, -replay-b, -replay-b-31b (codes only)", "4DEVA & Models · M03")
    st.save(fig, FIG / "m03_fix_attempts.png")


def m04():
    """How each size fails at the tool call: format slips (31B) against runaway replies (12B)."""
    P = rows(DATA / "model" / "parse_trace_replay.csv")
    src = "parse_trace_replay.csv"
    fig = st.figure("wide")
    ax = fig.add_axes([0.19, 0.2, 0.30, 0.55])
    shapes = sorted({r["shape"] for r in P})
    for k, (mdl, col) in enumerate((("31B", st.V4), ("12B", st.GEMMA_12B))):
        g = [r for r in P if (r["run"] == "21") == (mdl == "12B")]
        tot = [sum(r["shape"] == s for r in g) for s in shapes]
        fix = [sum(r["shape"] == s and r["parsed_after_separator_fix"] == "True" for r in g) for s in shapes]
        for s, a, b in zip(shapes, tot, fix):
            note(f"parse trace {mdl}: '{s}' replies / parsed after separator fix", f"{a} / {b}", src)
        ax.barh(np.arange(len(shapes)) + (k - 0.5) * 0.35, tot, height=0.33, color=col, alpha=0.35)
        ax.barh(np.arange(len(shapes)) + (k - 0.5) * 0.35, fix, height=0.33, color=col, label=f"{mdl} (faint: replies; solid: a call after one-character fix)")
    ax.set_yticks(range(len(shapes)), shapes, fontsize=9)
    ax.invert_yaxis()
    ax.set_xlabel("recorded replies the server did not parse")
    ax.set_title("tool-call text the parser rejected", loc="left", fontsize=12, color=st.TEXT)
    ax.legend(loc="lower right", labelcolor=st.TEXT, fontsize=8)
    ax.grid(True, axis="x", color=st.GRID)
    ax.tick_params(length=0)
    ax2 = fig.add_axes([0.56, 0.2, 0.40, 0.55])
    codes = [("ARG_REJECT", "arguments rejected"), ("EDIT_MISS", "edit text not found"), ("CMD_FAIL", "command failed")]
    groups = [("31B · v4 (20, 30, 32)", V4, st.V4), ("12B · v4 (21)", (M12,), st.GEMMA_12B)]
    for k, (lab, ns, col) in enumerate(groups):
        t = [x for x in TE if x["run_no"] in ns]
        note(f"{lab}: tool calls", len(t), "tool_events.csv")
        ys = [round(1000 * sum(x["status_code"] == c for x in t) / len(t), 1) for c, _ in codes]
        for (c, _), y in zip(codes, ys):
            note(f"{lab}: {c} per 1,000 tool calls", y, "tool_events.csv")
        ax2.bar(np.arange(3) + (k - 0.5) * 0.35, ys, width=0.33, color=col, label=lab)
        for j, v in enumerate(ys):
            ax2.text(j + (k - 0.5) * 0.35, v, f"{v:g}", ha="center", va="bottom", fontsize=9, color=st.TEXT)
    ax2.set_xticks(range(3), [b for _, b in codes], fontsize=10)
    ax2.set_ylabel("per 1,000 tool calls")
    ax2.set_title("tool calls the harness ran or refused", loc="left", fontsize=12, color=st.TEXT)
    ax2.legend(loc="upper left", labelcolor=st.TEXT, fontsize=9)
    style(ax2)
    st.frame(fig, "Two sizes, two ways to fail at the tool call",
             "Left: replies recorded across our runs that vLLM's gemma4 parser did not turn into a call; all format slips are 31B's, and a one-character fix\n"
             "recovers most. Right: calls that reached the harness; 31B's arguments get rejected, 12B's edits miss their text and its commands fail.",
             "Data: 4DEVA-Meta/data/model/parse_trace_replay.csv; 4DEVA-Meta/calls/3-dataset/tool_events.csv", "4DEVA & Models · M04")
    st.save(fig, FIG / "m04_two_ways_to_fail.png")


def m05():
    """Four Gemma 4 sizes on the competition stack: size on disk, bundles built, one CPU tool call (playground-check)."""
    M = {r["model"]: r for r in rows(DATA / "model" / "feasibility_models.csv")}
    C = rows(DATA / "model" / "feasibility_compile.csv")
    U = {r["model"]: r for r in rows(DATA / "model" / "feasibility_cpu.csv")}
    models, setups = ["31B", "12B", "E4B", "E2B"], ["Original Harness", "Budget-Fit", "4DEVA"]
    cols = [st.V4, st.GEMMA_12B, st.ALT, st.BUDGET_FIT]
    fig = st.figure("wide")
    ax = fig.add_axes([0.06, 0.2, 0.25, 0.55])
    gb = [note(f"size on disk, {m}", round(int(M[m]["bytes_on_disk"]) / 1e9, 1), "feasibility_models.csv") for m in models]
    ax.bar(range(4), gb, color=cols, width=0.65)
    for j, (m, v) in enumerate(zip(models, gb)):
        ax.text(j, v, f"{v:g} GB", ha="center", va="bottom", fontsize=10, color=st.TEXT)
        extra = note(f"extra vLLM server argument needed, {m}", "yes" if M[m]["extra_server_args"] else "no", "feasibility_models.csv")
        if extra == "yes":
            ax.text(j, v / 2, "needs\narch.\noverride", ha="center", va="center", fontsize=9, color=st.BG)
    ax.set_xticks(range(4), models)
    ax.set_ylabel("GB (10^9 bytes)")
    ax.set_title("weights on disk (w4a16)", loc="left", fontsize=12, color=st.TEXT)
    style(ax)
    ax = fig.add_axes([0.42, 0.2, 0.22, 0.55])
    ok = np.array([[next(r for r in C if r["setup"] == s and r["model"] == m)["compiled"] == "True" for m in models] for s in setups])
    note("bundles built (setup x model)", f"{int(ok.sum())} of {ok.size}", "feasibility_compile.csv")
    for s in setups:
        r = next(r for r in C if r["setup"] == s)
        note(f"{s}: output limit / thinking budget / tools", f"{r['max_tokens']} / {r['thinking_budget']} / {r['tools']}", "feasibility_compile.csv")
    lim = {r["setup"]: r for r in C}
    for i, sname in enumerate(setups):
        for j in range(4):
            ax.add_patch(__import__("matplotlib").patches.Rectangle((j + 0.06, i + 0.08), 0.88, 0.84, color=st.V4 if ok[i, j] else st.BUDGET_FIT))
            ax.text(j + 0.5, i + 0.5, "built" if ok[i, j] else "failed", ha="center", va="center", fontsize=10, color=st.BG)
    ax.set_xlim(0, 4)
    ax.set_ylim(3, 0)
    ax.set_xticks(np.arange(4) + 0.5, models)
    ax.set_yticks(np.arange(3) + 0.5, [f"{x}\n{lim[x]['max_tokens']} out · {lim[x]['thinking_budget']} think · {lim[x]['tools']} tools" for x in setups], fontsize=8)
    ax.set_title("agent bundle built against each model", loc="left", fontsize=12, color=st.TEXT)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.tick_params(length=0)
    ax = fig.add_axes([0.71, 0.2, 0.25, 0.55])
    cm = ["E2B", "E4B", "12B"]
    secs = [note(f"CPU: seconds to one {U[m]['reply_tokens']}-token reply, {m}", float(U[m]["reply_s"]), "feasibility_cpu.csv") for m in cm]
    for m in cm:
        note(f"CPU: valid tool call, {m}", U[m]["valid_tool_call"], "feasibility_cpu.csv")
        note(f"CPU: resident memory after load, {m}", f"{U[m]['rss_gb_loaded']} GB", "feasibility_cpu.csv")
    ax.bar(range(3), secs, color=[st.BUDGET_FIT, st.ALT, st.GEMMA_12B], width=0.65)
    for j, (m, v) in enumerate(zip(cm, secs)):
        ax.text(j, v, f"{v:,.0f} s\nvalid call: {U[m]['tool_calls']}", ha="center", va="bottom", fontsize=9, color=st.TEXT)
    ax.set_xticks(range(3), cm)
    ax.set_ylabel("seconds")
    ax.set_ylim(0, max(secs) * 1.25)
    ax.set_title("one toy-task reply on CPU (31B not run)", loc="left", fontsize=12, color=st.TEXT)
    style(ax)
    st.frame(fig, "Four Gemma 4 sizes on the competition stack",
             "Notebook gemma4-deva-s2-playground-check (CPU, internet off): three agent bundles each build against all four sizes in the hosts'\n"
             "wheelhouse; 12B alone needs an architecture override in vLLM 0.19.1. On a toy one-line fix, E2B, E4B and 12B each returned a valid tool call.",
             "Data: 4DEVA-Meta/data/model/feasibility_models.csv, feasibility_compile.csv, feasibility_cpu.csv", "4DEVA & Models · M05")
    st.save(fig, FIG / "m05_four_sizes_one_stack.png")


if __name__ == "__main__":
    m01()
    m02()
    m03()
    m04()
    m05()
    with open(HERE / "models_numbers.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["number", "value", "source"], lineterminator="\n")
        w.writeheader()
        w.writerows(NUMS)
    print(f"M01-M05 and models_numbers.csv ({len(NUMS)} numbers) written")
