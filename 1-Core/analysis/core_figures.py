"""4DEVA-Core figures C02-C10 (C01 has its own script). Each figure is recomputed from the data files named in its
footer; rules are those of 4DEVA-Core/tools/core_analysis.py (fallback, failed edit, sign test).

Usage: python core_figures.py [C02 ... C10]      (no argument: all)
Data: 4DEVA-Meta/data/ (runs 18-20, 23, 25, 27-32).
Writes 4DEVA-SUBMISSION-Kaggle/1-Core/figures/.
"""
import csv
import os
import re
import sys
from collections import Counter, defaultdict
from math import comb
from pathlib import Path

import numpy as np
from scipy.stats import beta

HERE = Path(__file__).resolve().parent
_R = next(p for p in Path(__file__).resolve().parents if (p / "4DEVA-Meta").is_dir())
sys.path.insert(0, str(_R / "4DEVA-Meta" / "tools"))
from fourdeva_paths import DATA, need, run_folder, table  # noqa: E402
sys.path.insert(0, str(_R / "4DEVA-Meta" / "data-visualisation"))
import fourdeva_style as st  # noqa: E402
FIG = HERE.parent / "figures"
FIG.mkdir(exist_ok=True)

CORE = DATA / "runs"
WORK = DATA / "runs"
A_RUNS = [("L3_S34_bfng", 19), ("L3_S34_bfng_rerun1", 29), ("L3_S34_bfng_rerun2", 31)]
B_RUNS = [("L3_S34_v4", 20), ("L3_S34_v4_rerun1", 30), ("L3_S34_v4_rerun2", 32)]
RUNNO = dict(A_RUNS + B_RUNS)
FALLBACK = re.compile(r"^\s*(?:cd\s+\S+\s*&&\s*)?python3?\b[^\n]*<<")
NOTEBOOKS = "Kaggle notebooks habanwer/gemma4-deva-l3-s34-bfng and -v4, versions 1-3"


def rows(path):
    return list(csv.DictReader(open(path, encoding="utf-8")))


def sign_p(x, y):
    n = x + y
    return 1.0 if n == 0 else min(1.0, 2 * sum(comb(n, i) for i in range(min(x, y) + 1)) / 2 ** n)


def cp(k, n):
    """Exact (Clopper-Pearson) 95% interval for k of n."""
    lo = 0.0 if k == 0 else beta.ppf(0.025, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(0.975, k + 1, n - k)
    return lo, hi


def solved(path, runs):
    S = defaultdict(dict)
    for r in rows(path):
        if r["run"] in runs and r["status"] != "not_run":
            S[r["run"]][r["instance_id"]] = r["resolved"] in ("1", "True", "true")
    return S


def style_axes(ax):
    ax.tick_params(length=0)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(st.GRID)


def is_edit(c):
    return c["tool"] in ("edit_file", "write_file")


def is_fallback(c):
    return c["tool"] == "run_command" and c["fallback"] == "1"


def calls_by_task(path, runs):
    C = defaultdict(lambda: defaultdict(list))
    for r in rows(path):
        if r["run"] in runs:
            C[r["run"]][r["task"]].append(r)
    for run in C:
        for t in C[run]:
            C[run][t].sort(key=lambda c: int(c["step_id"]))
    return C


# ------------------------------------------------------------------ C02
def c02():
    pairs = [("Budget-Fit", "L3_S34_bfng", "L3_S34_bfng_rerun1", "19", "29", st.BUDGET_FIT),
             ("Budget-Fit", "L3_S34_bfng", "L3_S34_bfng_rerun2", "19", "31", st.BUDGET_FIT),
             ("Budget-Fit", "L3_S34_bfng_rerun1", "L3_S34_bfng_rerun2", "29", "31", st.BUDGET_FIT),
             ("v4", "L3_S34_v4", "L3_S34_v4_rerun1", "20", "30", st.V4),
             ("v4", "L3_S34_v4", "L3_S34_v4_rerun2", "20", "32", st.V4),
             ("v4", "L3_S34_v4_rerun1", "L3_S34_v4_rerun2", "30", "32", st.V4),
             ("v4, race settings", "L3_S34_v4ctl", "L3_S34_v4ctl_rerun", "23", "27", st.V4),
             ("race v5.2", "L3_S34_race52", "L3_S34_race52_rerun", "25", "28", st.ALT)]
    S = solved(WORK / "task_runs.csv", {p[1] for p in pairs} | {p[2] for p in pairs})
    fig = st.figure("wide")
    ax = fig.add_axes([0.22, 0.16, 0.52, 0.62])
    labels, diffs, worst_pair = [], [], ""
    october = {"19", "20", "23", "25"}
    for i, (agent, r1, r2, n1, n2, col) in enumerate(pairs):
        tasks = set(S[r1]) & set(S[r2])
        only1 = sum(S[r1][t] and not S[r2][t] for t in tasks)
        only2 = sum(S[r2][t] and not S[r1][t] for t in tasks)
        diffs.append(only1 + only2)
        if only1 + only2 == max(diffs):
            worst_pair = f"{agent}, runs {n1} and {n2}"
        y = len(pairs) - 1 - i
        ax.barh(y, -only1, color=col, height=0.55)
        ax.barh(y, only2, color=col, height=0.55, alpha=0.55)
        ax.text(-only1 - 0.15, y, f"{only1}", ha="right", va="center", fontsize=12)
        ax.text(only2 + 0.15, y, f"{only2}", ha="left", va="center", fontsize=12)
        period = "same month" if (n1 in october) == (n2 in october) else "October vs December"
        ax.text(8.6, y, f"{only1 + only2} differ · p = {sign_p(only1, only2):.2f} · {period}", va="center", fontsize=12, color=st.MUTED)
        labels.append(f"{agent}: run {n1} vs run {n2}")
    ax.axvline(0, color=st.MUTED, linewidth=1)
    ax.set_yticks(range(len(pairs) - 1, -1, -1), labels, fontsize=12)
    ax.set_xlim(-8, 8)
    ax.set_xticks(range(-8, 9, 2), [str(abs(v)) for v in range(-8, 9, 2)])
    ax.set_xlabel("tasks solved in only one of the two runs (left: first run, right: second run)")
    style_axes(ax)
    st.frame(fig, f"Identical reruns of one notebook differ on {min(diffs)} to {max(diffs)} of 34 tasks",
             "Each row: two runs of one byte-identical notebook on the same 34 tasks; exact two-sided sign test per pair. "
             f"Largest: {worst_pair}.\nOctober runs used Linux kernel 6.18.48, December runs 6.18.55 (run manifests).",
             "Data: 4DEVA-Meta/data/runs/task_runs.csv · notebooks habanwer/gemma4-deva-l3-s34-bfng, -v4, -v4ctl, -race52",
             "4DEVA-Core · C02")
    st.save(fig, FIG / "c02_rerun_noise.png")


# ------------------------------------------------------------------ C03
def c03():
    tok = defaultdict(list)
    for r in rows(CORE / "llm_steps.csv"):
        tok[r["run"]].append(int(float(r["completion_tokens"] or 0)))
    fig = st.figure("wide")
    ax = fig.add_axes([0.08, 0.16, 0.88, 0.62])
    styles = ["-", "--", ":"]
    for runs, col in ((A_RUNS, st.BUDGET_FIT), (B_RUNS, st.V4)):
        for (run, no), ls in zip(runs, styles):
            x = np.sort(np.array(tok[run]))
            grid = np.arange(0, 8300, 25)
            surv = [(x >= g).mean() for g in grid]
            over = int((x > 4096).sum())
            agent = "Budget-Fit" if col == st.BUDGET_FIT else "v4"
            ax.step(grid, surv, where="post", color=col, linestyle=ls, linewidth=2.2,
                    label=f"{agent}, run {no}: {len(x):,} calls, {over} over 4,096")
    for v, lab in ((3000, "3,000"), (4096, "4,096")):
        ax.axvline(v, color=st.MUTED, linestyle=(0, (4, 3)), linewidth=1.2)
        ax.text(v + 60, 0.5, lab, color=st.MUTED, fontsize=12)
    ax.set_yscale("log")
    ax.set_ylim(1e-4, 1.2)
    ax.set_xlim(0, 8300)
    ax.set_xlabel("tokens generated in one model call (thinking + reply)")
    ax.set_ylabel("share of calls at least this long (log)")
    ax.grid(True, axis="y", color=st.GRID)
    style_axes(ax)
    ax.legend(loc="upper right", labelcolor=st.TEXT, fontsize=12)
    st.frame(fig, "Halving the thinking budget removed every call over 4,096 tokens (H1)",
             "Thinking budget 4,096 (Budget-Fit) vs 2,048 (v4); output limit 8,192 vs 6,144. Every model call of six runs.\n"
             "Prediction fixed before the reruns: 0 calls over 4,096 in every v4 run, at least 1 in every Budget-Fit run. Held in all 6.",
             f"Data: 4DEVA-Meta/data/runs/llm_steps.csv · {NOTEBOOKS}", "4DEVA-Core · C03")
    st.save(fig, FIG / "c03_tokens_per_call.png")


# ------------------------------------------------------------------ C04
def c04():
    T = rows(DATA / "core" / "tasks.csv")
    diff = [t for t in T if t["capped_A"] != t["capped_B"]]
    diff.sort(key=lambda t: (int(t["capped_B"]) - int(t["capped_A"]), t["task"]))
    more_a = sum(int(t["capped_A"]) > int(t["capped_B"]) for t in diff)
    more_b = len(diff) - more_a
    fig = st.figure("wide")
    ax = fig.add_axes([0.22, 0.16, 0.62, 0.62])
    for i, t in enumerate(diff):
        a, b = int(t["capped_A"]), int(t["capped_B"])
        ax.plot([a, b], [i, i], color=st.MUTED, linewidth=2, zorder=1)
        ax.scatter([a], [i], s=230, color=st.BUDGET_FIT, zorder=2, label="Budget-Fit" if i == 0 else None)
        ax.scatter([b], [i], s=230, color=st.V4, zorder=3, label="v4" if i == 0 else None)
    ax.set_yticks(range(len(diff)), [t["task"] for t in diff], fontsize=13)
    ax.set_xticks([0, 1, 2, 3], ["0 of 3", "1 of 3", "2 of 3", "3 of 3"])
    ax.set_xlim(-0.4, 3.4)
    ax.set_ylim(-0.7, len(diff) - 0.3)
    ax.set_xlabel("runs of the task stopped at the 8-minute cap")
    ax.grid(True, axis="x", color=st.GRID)
    style_axes(ax)
    ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1.0), labelcolor=st.TEXT)
    st.frame(fig, "Fewer tasks ran out of time with v4, but not significantly (H2)",
             f"Only the {len(diff)} tasks whose number of capped runs differs between the agents. More capped runs: Budget-Fit {more_a} tasks, "
             f"v4 {more_b}.\nExact two-sided sign test over tasks: p = {sign_p(more_a, more_b):.3f} (pre-registered; not significant at 0.05).",
             f"Data: 4DEVA-Meta/data/core/tasks.csv · {NOTEBOOKS}", "4DEVA-Core · C04")
    st.save(fig, FIG / "c04_time_caps_by_task.png")


# ------------------------------------------------------------------ C05
def c05():
    H = rows(DATA / "core" / "h3_tasks.csv")
    higher = sum(float(h["capped_share_long"]) > float(h["finished_share_long"]) for h in H)
    lower = sum(float(h["capped_share_long"]) < float(h["finished_share_long"]) for h in H)
    fig = st.figure("wide")
    ax = fig.add_axes([0.10, 0.16, 0.36, 0.60])
    from collections import Counter as _C
    groups = _C((float(h["finished_share_long"]), float(h["capped_share_long"])) for h in H)
    for (f, c), n in sorted(groups.items()):
        col = st.BUDGET_FIT if c > f else st.MUTED
        ax.plot([0, 1], [f, c], color=col, linewidth=1.5 + 1.5 * n, marker="o", markersize=10)
        ax.text(-0.06, f, f"{n} task{'s' if n > 1 else ''}: {f:.0%} → {c:.0%}", va="center", ha="right", fontsize=12,
                color=st.TEXT if c > f else st.MUTED)
    ax.set_xticks([0, 1], ["finished runs", "capped runs"])
    ax.set_xlim(-0.75, 1.15)
    ax.set_ylim(-0.08, 1.08)
    ax.set_yticks([0, 0.5, 1], ["0%", "50%", "100%"])
    ax.set_ylabel("runs with a call over 3,000 tokens")
    ax.yaxis.set_label_coords(-0.42, 0.5)
    ax.set_title("Budget-Fit: the 10 tasks with both capped and finished runs", fontsize=13, color=st.MUTED, loc="left", pad=10)
    style_axes(ax)
    T = rows(DATA / "core" / "tasks.csv")
    pick = next(t["task"] for t in sorted(T, key=lambda t: t["task"]) if t["capped_19"] == "1" and t["long_call_19"] == "1")
    seq = sorted((r for r in rows(CORE / "llm_steps.csv") if r["run"] == "L3_S34_bfng" and r["task"] == pick),
                 key=lambda r: int(r["step_id"]))
    toks = [int(float(r["completion_tokens"] or 0)) for r in seq]
    bx = fig.add_axes([0.58, 0.16, 0.39, 0.60])
    bx.bar(range(1, len(toks) + 1), toks, color=[st.BUDGET_FIT if v > 3000 else st.GRID for v in toks], width=0.8)
    for v, lab in ((3000, "3,000"), (4096, "4,096")):
        bx.axhline(v, color=st.MUTED, linestyle=(0, (4, 3)), linewidth=1.2)
        bx.text(0.8, v + 60, lab, va="bottom", fontsize=11, color=st.MUTED)
    bx.set_ylim(0, 4500)
    bx.set_xlabel("model calls of the task, in order")
    bx.set_ylabel("tokens generated")
    bx.set_title(f"One capped task, run 19 ({pick}): {sum(v > 3000 for v in toks)} of {len(toks)} calls over 3,000 tokens",
                 fontsize=13, color=st.MUTED, loc="left", pad=10)
    style_axes(bx)
    st.frame(fig, "In Budget-Fit, runs that hit the time cap carry the long calls (H3)",
             f"Within each task, the share of runs with a call over 3,000 tokens: higher in capped runs for {higher} tasks, lower for {lower}, "
             f"equal for {len(H) - higher - lower}.\nExact two-sided sign test over tasks: p = {sign_p(higher, lower):.3f} (pre-registered). "
             "Right: the first such task in alphabetical order.",
             "Data: 4DEVA-Meta/data/core/h3_tasks.csv, core/tasks.csv, llm_steps.csv · runs 19, 29, 31",
             "4DEVA-Core · C05")
    st.save(fig, FIG / "c05_long_calls_and_time_caps.png")


# ------------------------------------------------------------------ C06
def c06():
    C = calls_by_task(CORE / "tool_calls.csv", {r for r, _ in A_RUNS + B_RUNS})
    E = {r["run"]: r for r in rows(DATA / "core" / "e4_runs.csv")}
    fig = st.figure("wide")
    ax = fig.add_axes([0.07, 0.16, 0.38, 0.58])
    names = [r for r, _ in A_RUNS + B_RUNS]
    for i, run in enumerate(names):
        total = sum(is_fallback(c) for t in C[run] for c in C[run][t])
        untrig = int(E[run]["fallback_without_failed_edit"])
        trig = total - untrig
        col = st.BUDGET_FIT if run.startswith("L3_S34_bfng") else st.V4
        ax.bar(i, untrig, color=col, width=0.65)
        ax.bar(i, trig, bottom=untrig, color=st.TEXT, width=0.65)
        ax.text(i, total + 1.5, f"{total}", ha="center", fontsize=12)
    ax.set_xticks(range(len(names)), [f"{'Budget-Fit' if n.startswith('L3_S34_bfng') else 'v4'}\nrun {RUNNO[n]}" for n in names], fontsize=11)
    ax.set_ylabel("fallback uses (run_command with python <<)")
    ax.set_title(f"Fallback uses: blue = no failed edit before it; {'dark' if st.THEME == 'light' else 'white'} = after a failed edit", fontsize=12.5,
                 color=st.MUTED, loc="left", pad=10)
    style_axes(ax)
    bx = fig.add_axes([0.56, 0.16, 0.41, 0.58])
    cats = [("next_fallback", "fallback"), ("next_edit_again", "edit call again"), ("next_other", "other command"), ("next_none", "nothing")]
    for k, (arm, runs, col) in enumerate((("Budget-Fit", A_RUNS, st.BUDGET_FIT), ("v4", B_RUNS, st.V4))):
        vals = [sum(int(E[r][key]) for r, _ in runs) for key, _ in cats]
        n = sum(vals)
        ys = np.arange(len(cats)) * 1.0 + k * 0.38
        bx.barh(ys, vals, height=0.34, color=col, label=f"{arm} ({n} failed edits)")
        for y, v in zip(ys, vals):
            bx.text(v + 1, y, f"{v}", va="center", fontsize=12)
    bx.set_yticks(np.arange(len(cats)) + 0.19, [lab for _, lab in cats], fontsize=12)
    bx.invert_yaxis()
    bx.set_xlabel("failed edit calls, three runs per agent")
    bx.set_title("What came next after a failed edit call", fontsize=12.5, color=st.MUTED, loc="left", pad=10)
    bx.legend(loc="lower right", labelcolor=st.TEXT)
    style_axes(bx)
    st.frame(fig, "v4's fallback rule became a habit",
             "The rule says: if an edit call is rejected, edit through run_command with a Python here-document. "
             "Budget-Fit has no such rule.\nH4 (fixed in advance): v4 uses it in every run, Budget-Fit never; held. E4 (exploratory): what follows a failed edit.",
             f"Data: 4DEVA-Meta/data/runs/tool_calls.csv, core/e4_runs.csv · {NOTEBOOKS}", "4DEVA-Core · C06")
    st.save(fig, FIG / "c06_fallback_habit.png")


# ------------------------------------------------------------------ C07
def c07():
    S = solved(CORE / "task_runs.csv", {r for r, _ in A_RUNS + B_RUNS})
    C = calls_by_task(CORE / "tool_calls.csv", {r for r, _ in B_RUNS})
    used = {t for r, _ in B_RUNS for t in C[r] if any(is_fallback(c) for c in C[r][t])}
    tasks = sorted(S["L3_S34_bfng"])
    groups = [(f"the {len(used)} tasks where v4 used the fallback", [t for t in tasks if t in used]),
              (f"the other {len(tasks) - len(used)} tasks", [t for t in tasks if t not in used])]
    fig = st.figure("wide")
    ax = fig.add_axes([0.30, 0.16, 0.50, 0.60])
    for g, (label, ts) in enumerate(groups):
        for k, (arm, runs, col) in enumerate((("Budget-Fit", A_RUNS, st.BUDGET_FIT), ("v4", B_RUNS, st.V4))):
            kk = sum(S[r][t] for r, _ in runs for t in ts)
            n = len(runs) * len(ts)
            lo, hi = cp(kk, n)
            y = g * 1.2 + k * 0.4
            ax.plot([lo, hi], [y, y], color=col, linewidth=3)
            ax.scatter([kk / n], [y], s=240, color=col, zorder=3)
            ax.text(hi + 0.015, y, f"{arm}: {kk} of {n} task runs ({kk / n:.0%}; 95% CI {lo:.0%}-{hi:.0%})", va="center", fontsize=12)
    ax.set_yticks([0.2, 1.4], [g[0] for g in groups], fontsize=13)
    ax.invert_yaxis()
    ax.set_xlim(0.2, 1.5)
    ax.set_xticks([0.2, 0.4, 0.6, 0.8, 1.0], ["20%", "40%", "60%", "80%", "100%"])
    ax.set_xlabel("task runs solved (exact Clopper-Pearson 95% intervals)")
    ax.grid(True, axis="x", color=st.GRID)
    style_axes(ax)
    st.frame(fig, "The habit did not change the score",
             "Tasks split by whether v4 used the fallback in any of its runs. Budget-Fit, which has no fallback rule, solves those tasks as often as v4.\n"
             "Exploratory comparison, not pre-registered; three runs per agent cannot exclude a small effect.",
             f"Data: 4DEVA-Meta/data/runs/task_runs.csv, tool_calls.csv · {NOTEBOOKS}", "4DEVA-Core · C07")
    st.save(fig, FIG / "c07_habit_and_score.png")


# ------------------------------------------------------------------ C08
def c08():
    H = rows(DATA / "core" / "h6_tasks.csv")
    fig = st.figure("wide")
    ax = fig.add_axes([0.20, 0.16, 0.62, 0.60])
    from matplotlib.patches import Rectangle
    for i, h in enumerate(H):
        y = len(H) - 1 - i
        for j in range(3):
            a, b = int(h[f"pair{j + 1}_A"]), int(h[f"pair{j + 1}_B"])
            if b and not a:
                col, lab, txt = st.V4, "only v4", st.BG
            elif a and not b:
                col, lab, txt = st.BUDGET_FIT, "only Budget-Fit", st.BG
            else:
                col, lab, txt = st.PANEL, ("both" if a else "neither"), st.MUTED
            ax.add_patch(Rectangle((j + 0.05, y + 0.08), 0.9, 0.84, facecolor=col, edgecolor=st.GRID, linewidth=1))
            ax.text(j + 0.5, y + 0.5, lab, ha="center", va="center", fontsize=13, color=txt, fontweight="bold")
        win = "v4" if h["picked_winner"] == "B" else "Budget-Fit"
        kept = {"one": "one of the 2 new pairs", "neither": "neither new pair", "both": "both new pairs"}.get(h["kept_in_new_pairs"], h["kept_in_new_pairs"])
        ax.text(3.15, y + 0.5, f"picked: {win} wins\nwon again in: {kept}", va="center", fontsize=12, color=st.MUTED)
    ax.set_xlim(0, 5.2)
    ax.set_ylim(0, len(H))
    ax.set_xticks([0.5, 1.5, 2.5], ["version 1\nruns 19 / 20\n(used to pick)", "version 2\nruns 29 / 30", "version 3\nruns 31 / 32"], fontsize=12)
    ax.set_yticks([len(H) - 1 - i + 0.5 for i in range(len(H))], [h["task"] for h in H], fontsize=13)
    ax.tick_params(length=0)
    for s in ("left", "bottom"):
        ax.spines[s].set_visible(False)
    st.frame(fig, "The task-level wins seen in the first pair did not repeat (H6)",
             "Five tasks picked from version 1 because one agent won them. Prediction fixed in advance: each keeps its direction in both new pairs.\n"
             "Result: none of the 5 did.",
             f"Data: 4DEVA-Meta/data/core/h6_tasks.csv · {NOTEBOOKS}", "4DEVA-Core · C08")
    st.save(fig, FIG / "c08_task_wins.png")


# ------------------------------------------------------------------ C09
def c09():
    E = rows(CORE / "edit_by_call12.csv")
    fig = st.figure("wide")
    ax = fig.add_axes([0.07, 0.16, 0.42, 0.58])
    bx = fig.add_axes([0.62, 0.16, 0.35, 0.58])
    for k, (arm, runs, col) in enumerate((("Budget-Fit", A_RUNS, st.BUDGET_FIT), ("v4", B_RUNS, st.V4))):
        names = {r for r, _ in runs}
        rs = [e for e in E if e["run"] in names]
        first = [int(e["first_source_edit_call"]) for e in rs if e["first_source_edit_call"] not in ("", None)]
        xs = np.arange(1, 29)
        ax.step(xs, [sum(f <= x for f in first) / len(rs) for x in xs], where="post", color=col, linewidth=2.5,
                label=f"{arm} ({len(rs)} task runs; no source edit in {len(rs) - len(first)})")
        for g, flag in enumerate(("1", "0")):
            sub = [e for e in rs if e["edited_by_call12"] == flag]
            kk = sum(e["resolved"] in ("1", "True", "true") for e in sub)
            lo, hi = cp(kk, len(sub))
            y = g * 1.1 + k * 0.4
            bx.plot([lo, hi], [y, y], color=col, linewidth=3)
            bx.scatter([kk / len(sub)], [y], s=220, color=col, zorder=3)
            bx.text(hi + 0.02, y, f"{arm}: {kk}/{len(sub)} ({kk / len(sub):.0%})", va="center", fontsize=12)
    ax.axvline(12, color=st.MUTED, linestyle=(0, (4, 3)))
    ax.text(12.3, 0.95, "call 12: the prompts' edit deadline", color=st.MUTED, fontsize=12, va="top")
    ax.set_xlabel("tool call at which the first source file was edited")
    ax.set_ylabel("share of task runs edited by then")
    ax.set_ylim(0, 1)
    ax.set_xlim(1, 28)
    ax.legend(loc="lower right", labelcolor=st.TEXT, fontsize=11)
    ax.grid(True, axis="y", color=st.GRID)
    style_axes(ax)
    bx.set_yticks([0.2, 1.3], ["source edit\nby call 12", "no source edit\nby call 12"], fontsize=13)
    bx.invert_yaxis()
    bx.set_xlim(0, 1.45)
    bx.set_xticks([0, 0.25, 0.5, 0.75, 1.0], ["0%", "25%", "50%", "75%", "100%"])
    bx.set_xlabel("task runs solved (exact 95% intervals)")
    bx.grid(True, axis="x", color=st.GRID)
    style_axes(bx)
    st.frame(fig, "Task runs with a source edit by call 12 were solved more often (E2)",
             "Both prompts ask for a source edit by the 12th tool call. Left: when the first edit came. Right: solved share with and without it.\n"
             "Exploratory and observational: an early edit may mark an easier task rather than cause the solve.",
             f"Data: 4DEVA-Meta/data/runs/edit_by_call12.csv · {NOTEBOOKS}", "4DEVA-Core · C09")
    st.save(fig, FIG / "c09_early_edit.png")


# ------------------------------------------------------------------ C10
def c10():
    runs = {"L3_S34_v3": "run 18 (v3, thinking 2,048)", "L3_S34_bfng": "run 19 (Budget-Fit, thinking 4,096)"}
    tok = defaultdict(list)
    for r in rows(WORK / "llm_steps.csv"):
        if r["run"] in runs:
            tok[r["run"]].append(int(float(r["completion_tokens"] or 0)))
    R = {r["run"]: r for r in rows(WORK / "runs.csv") if r["run"] in runs}
    C = calls_by_task(WORK / "tool_calls.csv", set(runs))
    meas = [("Model calls over 3,000 tokens", lambda r: sum(v > 3000 for v in tok[r])),
            ("Model calls over 4,096 tokens", lambda r: sum(v > 4096 for v in tok[r])),
            ("Tasks stopped at the time cap", lambda r: int(R[r]["tasks_at_time_cap"])),
            ("Calls rejected for invalid arguments", lambda r: int(float(R[r]["invalid_args_total"]))),
            ("Failed edit calls", lambda r: sum(is_edit(c) and c["status"] != "ok" for t in C[r] for c in C[r][t]))]
    fig = st.figure("wide")
    ax = fig.add_axes([0.27, 0.16, 0.66, 0.60])
    cols = {"L3_S34_v3": st.MUTED, "L3_S34_bfng": st.BUDGET_FIT}
    for i, (name, f) in enumerate(meas):
        y = len(meas) - 1 - i
        v = {r: f(r) for r in runs}
        ax.plot([v["L3_S34_v3"], v["L3_S34_bfng"]], [y, y], color=st.GRID, linewidth=3, zorder=1)
        for r in runs:
            ax.scatter([v[r]], [y], s=260, color=cols[r], zorder=2, label=runs[r] if i == 0 else None)
            ax.text(v[r], y + 0.28, f"{v[r]}", ha="center", fontsize=12, color=st.TEXT)
    ax.set_yticks(range(len(meas) - 1, -1, -1), [m for m, _ in meas], fontsize=13)
    ax.set_xlabel("count in one run of the 34 tasks")
    ax.set_ylim(-0.6, len(meas) - 0.2)
    ax.grid(True, axis="x", color=st.GRID)
    style_axes(ax)
    ax.legend(loc="upper right", labelcolor=st.TEXT)
    st.frame(fig, "The two runs whose differences shaped v4's edits",
             "Run 18 (our v3, thinking 2,048, 5-minute cap) and run 19 (Budget-Fit, thinking 4,096, 8-minute cap) ran side by side on 2026-10-10.\n"
             "One run each, different prompts and limits: descriptive only, which is why 4DEVA-Core reran both agents three times.",
             "Data: 4DEVA-Meta/data/runs/llm_steps.csv, runs.csv, tool_calls.csv · notebooks habanwer/gemma4-deva-l3-s34-v3 v1, -bfng v1",
             "4DEVA-Core · C10")
    st.save(fig, FIG / "c10_runs_behind_v4.png")


FIGS = {"C02": c02, "C03": c03, "C04": c04, "C05": c05, "C06": c06, "C07": c07, "C08": c08, "C09": c09, "C10": c10}

if __name__ == "__main__":
    for k in (sys.argv[1:] or FIGS):
        FIGS[k]()
        print(k, "written")
