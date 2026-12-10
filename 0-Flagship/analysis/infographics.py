"""Flagship infographics G01-G05: at a glance, study flow, edit-by-edit results, race design, GPU run logs.

    python 0-Flagship/analysis/infographics.py

Every number is read from the release tables (4DEVA-Meta/data, 4DEVA-Meta/calls/3-dataset) and from the coded edit calls
next to this script (edit_calls.csv, edit_call_numbers.csv, written by edit_calls.py). Writes ../figures/.
Set FOURDEVA_META to the 4DEVA-Meta folder when it is not a parent of this repository.
Copyright 2026 Shehab Anwer - The Adimension. Code: Apache 2.0. Figures: CC BY 4.0.
"""
import csv
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
META = Path(os.environ.get("FOURDEVA_META") or next(p / "4DEVA-Meta" for p in HERE.parents if (p / "4DEVA-Meta").is_dir()))
sys.path.insert(0, str(META / "data-visualisation"))
import fourdeva_style as st  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle  # noqa: E402

DATA = META / "data"
CALLS = META / "calls" / "3-dataset"
FIG = HERE.parent / "figures"
csv.field_size_limit(10**8)


def rows(p):
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


# ---- measures --------------------------------------------------------------
core = {int(r["run_no"]): r for r in rows(DATA / "core" / "runs.csv")}
BF, V4 = (19, 29, 31), (20, 30, 32)
val = lambda runs, k: [int(float(core[r][k])) for r in runs]
solved_bf, solved_v4 = val(BF, "solved"), val(V4, "solved")
long_bf, long_v4 = val(BF, "calls_over_4096"), val(V4, "calls_over_4096")
fallback = sum(val(V4, "fallback_uses"))
NUM = {r["number"]: r["value"] for r in rows(HERE / "edit_call_numbers.csv")}
num = lambda k: int(NUM[k])
script_edits, script_edits_after = num("v4: scripts that edited a file"), num("v4: edits by script after a rejected edit of the same file")
v4_rejected, v4_resent = num("v4: rejected calls"), num("v4: rejected calls followed by identical resend")
EC = rows(HERE / "edit_calls.csv")
oct_edit = {r: [e for e in EC if int(e["run"]) == r and e["tool"] == "edit_file"] for r in (18, 19)}
oct_rej = {r: sum(e["outcome"] == "rejected" for e in v) for r, v in oct_edit.items()}
events = rows(CALLS / "tool_events.csv")
replies = len(rows(CALLS / "reply_events.csv"))
early = [e for e in events if e["model"].startswith("31") and int(e["run_no"]) <= 19 and e["tool"] == "edit_file"]
rejected, edits = sum(e["status_code"] == "ARG_REJECT" for e in early), len(early)
shell = [e for e in events if e["model"].startswith("31") and int(e["run_no"]) <= 19 and e["tool"] == "run_command"]
shell_rejected = sum(e["status_code"] == "ARG_REJECT" for e in shell)
ran_ok = sum(int(e["run_no"]) in V4 and e["cmd_class"] == "python here-doc" and e["status_code"] == "OK" for e in events)
n_runs = len({e["run_no"] for e in events})
runs = {r["run"]: r for r in rows(DATA / "runs" / "runs.csv")}
race = [runs[n] for n in ("L3_S34_race", "L3_S34_race52", "L3_S34_race52_rerun", "L3_S34_race53")]
single = [runs[n] for n in ("L3_S34_v4", "L3_S34_v4ctl", "L3_S34_v4ctl_rerun", "L3_S34_v4_rerun1", "L3_S34_v4_rerun2")]
span = lambda rs, k, fmt: f"{min(float(r[k]) for r in rs):{fmt}}-{max(float(r[k]) for r in rs):{fmt}}"
assert (solved_bf, solved_v4, long_v4) == ([23, 22, 20], [24, 22, 24], [0, 0, 0])
assert (fallback, ran_ok, rejected, edits, len(shell), shell_rejected) == (158, 145, 204, 421, 2316, 0)
assert (script_edits, script_edits_after, v4_rejected, v4_resent) == (17, 16, 73, 41)
assert ([len(oct_edit[18]), oct_rej[18]], [len(oct_edit[19]), oct_rej[19]]) == ([78, 30], [69, 7])


# ---- drawing helpers (canvas unit = 0.1 inch) -------------------------------
def canvas(w, h, title, subtitle, source, tag):
    st.apply()
    fig = st.plt.figure(figsize=(w / 10, h / 10), dpi=st.DPI)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.axis("off")
    ax.text(3, h - 2.6, tag, fontsize=13, color=st.MUTED, fontweight="bold", va="top")
    ax.text(3, h - 5.4, title, fontsize=26, color=st.TEXT, fontweight="bold", va="top")
    ax.text(3, h - 10.6, subtitle, fontsize=15, color=st.MUTED, va="top")
    ax.text(3, 3.6, source, fontsize=10, color=st.MUTED, va="bottom")
    ax.text(3, 1.4, st.RIGHTS, fontsize=10, color=st.MUTED, va="bottom")
    return fig, ax


def box(ax, x, y, w, h, accent=None, fill=None, edge=None):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.4", linewidth=1.4,
                                facecolor=fill or st.PANEL, edgecolor=edge or st.GRID))
    if accent:
        ax.add_patch(Rectangle((x, y + 1.4), 0.9, h - 2.8, facecolor=accent, edgecolor="none"))


def text(ax, x, y, s, size=15, color=None, bold=False, ha="left", va="center"):
    ax.text(x, y, s, fontsize=size, color=color or st.TEXT, fontweight="bold" if bold else "normal",
            ha=ha, va=va, linespacing=1.35)


def arrow(ax, a, b, color=None):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=22, linewidth=2.2,
                                 color=color or st.MUTED, shrinkA=0, shrinkB=0))


def chip(ax, x, y, w, label, color):
    ax.add_patch(FancyBboxPatch((x, y - 2.4), w, 4.8, boxstyle="round,pad=0,rounding_size=2.4", linewidth=0, facecolor=color))
    text(ax, x + w / 2, y, label, 13, st.BG, True, "center")


# ---- G01 at a glance --------------------------------------------------------
def g01():
    fig, ax = canvas(120, 66, "One gold medal, read through its logs",
                     "Gemma 4 31B developer agent: a public base, four small edits, three unchanged reruns of each.",
                     "Data: leaderboard; 4DEVA-Meta/data/core; 4DEVA-Meta/calls/3-dataset; 0-Flagship/analysis/edit_call_numbers.csv", "4DEVA · G01")
    tiles = [
        ("11th", "of 7,142 teams\nprivate leaderboard, gold medal", st.TEXT),
        ("0", f"model calls over 4,096 tokens\nwith v4 (Budget-Fit: {min(long_bf)}-{max(long_bf)} per run)", st.V4),
        ("p = 0.79", "score: no difference shown\nbetween v4 and its public base", st.BUDGET_FIT),
        (f"{script_edits_after} of {script_edits}", "fallback edits that followed a\nrejected edit of the same file", st.ALT),
        ("4-10", "of 34 tasks differ between\nidentical reruns of one notebook", st.BUDGET_FIT),
        (f"{len(events):,}", f"tool calls coded, from {n_runs} runs,\nwith {replies:,} model replies", st.GEMMA_12B),
    ]
    for i, (big, small, col) in enumerate(tiles):
        x, y = 3 + (i % 3) * 38.6, 31 - (i // 3) * 22
        box(ax, x, y, 36.8, 20, accent=col)
        text(ax, x + 3.4, y + 13.4, big, 34, col, True)
        text(ax, x + 3.4, y + 5, small, 12.5, st.MUTED)
    st.save(fig, FIG / "g01_at_a_glance.png")


# ---- G02 study flow ---------------------------------------------------------
def g02():
    fig, ax = canvas(120, 100, "From logs to edits to a test",
                     "How the agent was changed, and how the changes were checked afterwards.",
                     "Data: 4DEVA-Core/documentation (V4-CHANGE-EVIDENCE, CORE-PROTOCOL); 4DEVA-Meta/calls/3-dataset; 0-Flagship/analysis/edit_calls.csv",
                     "4DEVA · G02")

    def step(y, h, n, head, body, col):
        box(ax, 3, y, 114, h, accent=col)
        text(ax, 9, y + h / 2, str(n), 28, col, True, "center")
        text(ax, 15, y + h - 3.6, head, 17, bold=True)
        text(ax, 15, y + (h - 6.4) / 2 + 0.4, body, 13.5, st.MUTED)

    step(73, 11.5, 1, "Start from a public base", "W. E. Henao's Budget-Fit, itself built on the hosts' sample.", st.BUDGET_FIT)
    step(56, 13, 2, "Read the logs",
         f"Long thinking calls and time-outs. Rejected edit calls: v3 {oct_rej[18]} of {len(oct_edit[18])}, Budget-Fit {oct_rej[19]} of "
         f"{len(oct_edit[19])} (runs 18, 19);\nshell calls {shell_rejected} of {len(shell):,} (runs 03-19).", st.GEMMA_12B)
    step(39, 13, 3, "Make four edits, three of them from the logs and arithmetic",
         "Thinking budget 4,096 to 2,048; output limit 8,192 to 6,144; an edit fallback through the shell.\n"
         "A fourth edit, a documentation rule, had no measured basis.", st.V4)
    step(22, 13, 4, "Write the predictions, then rerun unchanged",
         "Budget-Fit and v4, three runs each, same 34 tasks, same model, hardware and harness.\n"
         "Sign tests with the task as the unit.", st.ALT)
    for a, b in ((73, 69), (56, 52), (39, 35)):
        arrow(ax, (60, a), (60, b))
    for x, col, head, body in ((3, st.V4, "Behaviour changed", "no call over 4,096 tokens; fallback fired on trigger"),
                               (61, st.BUDGET_FIT, "Score did not", "solved: 23, 22, 20 against 24, 22, 24 of 34")):
        box(ax, x, 7.5, 56, 10, fill=st.BG, edge=col)
        text(ax, x + 28, 14.3, head, 17, col, True, "center")
        text(ax, x + 28, 10.3, body, 13, st.MUTED, ha="center")
        arrow(ax, (x + 28, 22), (x + 28, 17.8), col)
    st.save(fig, FIG / "g02_study_flow.png")


# ---- G03 edit by edit -------------------------------------------------------
def g03():
    fig, ax = canvas(120, 88, "Results, edit by edit",
                     "What each of v4's four edits rested on, and what three v4 runs showed.",
                     "Data: 4DEVA-Meta/data/core/runs.csv; 0-Flagship/analysis/edit_calls.csv, edit_call_numbers.csv", "4DEVA · G03")
    for x, h in ((5, "Edit"), (32, "Signal before"), (63, "In the v4 runs"), (94, "Verdict")):
        text(ax, x, 72.5, h, 13, st.MUTED, True)
    data = [
        ("Thinking budget\n4,096 to 2,048", f"{long_bf[0]} calls over 4,096\ntokens in Budget-Fit\n(run 19)",
         "0 calls over 4,096\ntokens in all three\nruns", "CHANGED", st.V4),
        ("Output limit\n8,192 to 6,144", "arithmetic:\nthinking plus reply\nwithin the context", "changed together\nwith the thinking\nbudget",
         "TESTED JOINTLY", st.V4),
        ("Edit fallback\nthrough the shell", f"edit calls rejected:\nv3 {oct_rej[18]} of {len(oct_edit[18])}, Budget-Fit\n{oct_rej[19]} of {len(oct_edit[19])} (runs 18, 19)",
         f"{script_edits_after} of {script_edits} script edits after\na rejected edit; {v4_resent} of {v4_rejected}\nrejected calls resent", "FIRED ON TRIGGER", st.ALT),
        ("Documentation\nrule reworded", "no measured basis", "no documentation\ntask in the test set", "NOT TESTED", st.MUTED),
    ]
    for i, (edit, before, after, verdict, col) in enumerate(data):
        y = 57.2 - i * 14.3
        box(ax, 3, y, 114, 12.8, accent=col)
        text(ax, 6, y + 6.5, edit, 14, bold=True)
        text(ax, 32, y + 6.5, before, 13, st.MUTED)
        arrow(ax, (56.5, y + 6.5), (60.5, y + 6.5), col)
        text(ax, 63, y + 6.5, after, 13)
        chip(ax, 92, y + 6.5, 23, verdict, col)
    box(ax, 3, 6.2, 114, 5.2, fill=st.BG, edge=st.BUDGET_FIT)
    text(ax, 60, 8.8, "Score, all edits together: no difference shown (sign test over tasks, p = 0.79)", 14, st.BUDGET_FIT, True, "center")
    st.save(fig, FIG / "g03_edit_by_edit.png")


# ---- G04 race design --------------------------------------------------------
def g04():
    fig, ax = canvas(120, 92, "RACE: three engineers, one server, first claim wins",
                     "Rapid Agentic Coding Engine. Race runs against single-agent runs on the same 34 tasks.",
                     "Data: 4DEVA-Meta/data/runs/runs.csv; 3-RACE/WRITEUP.md (design and task groups)", "4DEVA · G04")
    box(ax, 3, 52, 18, 12)
    text(ax, 12, 58, "One task", 15, bold=True, ha="center")
    for y, name, temp, tree, col in ((64, "Engineer a", "temperature 0.2", "in /workspace", st.V4),
                                     (52, "Engineer b", "temperature 0.6", "own git worktree", st.GEMMA_12B),
                                     (40, "Engineer c", "temperature 1.0", "own git worktree", st.ALT)):
        box(ax, 32, y, 36, 10.4, accent=col)
        text(ax, 36, y + 7, name, 15, bold=True)
        text(ax, 36, y + 3.2, f"{temp}, {tree}", 12, st.MUTED)
        arrow(ax, (21, 58), (32, y + 5.2))
        arrow(ax, (68, y + 5.2), (78, 58), col)
    box(ax, 78, 52, 17, 12)
    text(ax, 86.5, 58, "Claim lock\nfirst one in", 14, bold=True, ha="center")
    arrow(ax, (95, 58), (101, 58))
    box(ax, 101, 52, 16, 12)
    text(ax, 109, 58, "Submit\nthe patch", 14, bold=True, ha="center")
    ax.add_patch(FancyBboxPatch((29, 32), 42, 44.4, boxstyle="round,pad=0,rounding_size=2", fill=False,
                                linewidth=1.8, linestyle=(0, (5, 3)), edgecolor=st.TEXT))
    text(ax, 50, 35.6, "all three share one Gemma 4 31B server", 12.5, bold=True, ha="center")

    stats = [(span(race, "streams_in_flight", ".1f"), "requests in flight\n(single agent: about 1)", st.GEMMA_12B),
             (span(race, "generated_tokens_per_wall_s", ".0f"),
              f"tokens per second\n(single agent: {span(single, 'generated_tokens_per_wall_s', '.0f')})", st.GEMMA_12B),
             ("7 of 28", "attempts solved on tasks no\nsingle-agent run solved", st.V4),
             ("5 of 68", "attempts lost on tasks every\nsingle-agent run solved", st.BUDGET_FIT)]
    for i, (big, small, col) in enumerate(stats):
        x = 3 + i * 28.8
        box(ax, x, 9, 27.2, 18, accent=col)
        text(ax, x + 2.8, 21.6, big, 24, col, True)
        text(ax, x + 2.8, 13.6, small, 10.5, st.MUTED)
    st.save(fig, FIG / "g04_race_design.png")


# ---- G05 the six GPU runs' logs ---------------------------------------------
def g05():
    fig, ax = canvas(120, 118, "Same GPU server, two agents: the run logs",
                     "Budget-Fit and v4, three runs each: same 34 tasks, 4x L4, vLLM 0.19.1,\nand the same server settings.",
                     "Data: 4DEVA-Meta/data/runs/runs.csv, run_logs.csv, llm_steps.csv; data/core/runs.csv; 0-Flagship/analysis/edit_call_numbers.csv",
                     "4DEVA · G05")
    names = {19: "L3_S34_bfng", 29: "L3_S34_bfng_rerun1", 31: "L3_S34_bfng_rerun2",
             20: "L3_S34_v4", 30: "L3_S34_v4_rerun1", 32: "L3_S34_v4_rerun2"}
    order = BF + V4
    logs = {r["run"]: r for r in rows(DATA / "runs" / "run_logs.csv")}
    steps = rows(DATA / "runs" / "llm_steps.csv")
    run = lambda k: [float(runs[names[n]][k]) for n in order]
    c = lambda k: [float(core[n][k]) for n in order]
    tokens = [sum(float(s["completion_tokens"] or 0) for s in steps if s["run"] == names[n]) / 1000 for n in order]
    rejected_calls = [num(f"run {n}: rejected calls") for n in order]
    resent = [num(f"run {n}: identical resends") for n in order]

    for i, (col, lab) in enumerate(((st.BUDGET_FIT, "Budget-Fit, runs 19, 29, 31"), (st.V4, "v4, runs 20, 30, 32"))):
        x = 3 + i * 34
        ax.add_patch(Rectangle((x, 98.4), 2.4, 2.4, facecolor=col, edgecolor="none"))
        text(ax, x + 3.6, 99.6, lab, 13)

    def panel(x, y, title, values, fmt, note=None):
        box(ax, x, y, 27.6, 19.6)
        text(ax, x + 1.6, y + 17.4, title, 11, bold=True)
        top = max(values) or 1
        for k, v in enumerate(values):
            bx = x + 2.2 + k * 3.8 + (1.2 if k > 2 else 0)
            height = 9.6 * v / top
            ax.add_patch(Rectangle((bx, y + 4.4), 3.0, height, facecolor=st.BUDGET_FIT if k < 3 else st.V4, edgecolor="none"))
            text(ax, bx + 1.5, y + 4.4 + height + 1.1, fmt.format(v), 9.5, ha="center")
        ax.plot([x + 1.8, x + 25.8], [y + 4.4, y + 4.4], color=st.MUTED, linewidth=0.8)
        if note is None:
            a, b = values[:3], values[3:]
            note = "ranges overlap" if max(min(a), min(b)) <= min(max(a), max(b)) else "ranges do not overlap"
        text(ax, x + 13.8, y + 2.2, note, 9.5, st.MUTED, ha="center")

    columns = [3 + i * 28.8 for i in range(4)]
    text(ax, 3, 93.4, "The GPU server did the same work", 15, bold=True)
    server = [("Tokens generated per second", run("generated_tokens_per_wall_s"), "{:.1f}"),
              ("Requests in flight, mean", run("streams_in_flight"), "{:.2f}"),
              ("Prefix cache hit rate, %", [100 * v for v in run("prefix_cache_hit_rate")], "{:.1f}"),
              ("Peak KV cache use, %", [float(logs[names[n]]["kv_cache_pct_max"]) for n in order], "{:.1f}")]
    for x, (title, values, fmt) in zip(columns, server):
        panel(x, 71.5, title, values, fmt, f"all six: {fmt.format(min(values))} to {fmt.format(max(values))}")
    text(ax, 3, 67, "The agents used it differently", 15, bold=True)
    agent = [("Calls over 4,096 tokens", c("calls_over_4096"), "{:.0f}"),
             ("Generated tokens, thousands", tokens, "{:.0f}"),
             ("Agent time per run, minutes", [v / 60 for v in run("agent_s_total")], "{:.0f}"),
             ("Tasks at the 8-minute cap", c("time_capped"), "{:.0f}")]
    for x, (title, values, fmt) in zip(columns, agent):
        panel(x, 45.5, title, values, fmt)
    more = [("Model calls", c("model_calls"), "{:.0f}"),
            ("Edit or write calls rejected", rejected_calls, "{:.0f}"),
            ("Rejected calls resent", resent, "{:.0f}"),
            ("Tasks solved, of 34", c("solved"), "{:.0f}")]
    for x, (title, values, fmt) in zip(columns, more):
        panel(x, 24, title, values, fmt)
    box(ax, 3, 8, 114, 12.4, fill=st.BG, edge=st.V4)
    text(ax, 60, 16.6, "v4 generated less and finished sooner, at the same server throughput", 15, st.V4, True, "center")
    text(ax, 60, 11.6, "Rejected edit calls did not fall, and the score did not move (p = 0.79). Token and time totals were not\n"
                       "among the predictions written in advance and are not tested.", 11.5, st.MUTED, ha="center")
    st.save(fig, FIG / "g05_gpu_runs.png")


if __name__ == "__main__":
    FIG.mkdir(exist_ok=True)
    for f in (g01, g02, g03, g04, g05):
        f()
        print(f.__name__, "written")
