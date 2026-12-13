"""4DEVA-Core C01: the score does not differ (H5). Task x run matrix and the per-version paired counts.

Data: 4DEVA-Meta/data/runs/task_runs.csv (runs 19, 29, 31 = Budget-Fit; 20, 30, 32 = v4).
Test: H5 as pre-registered: per task, solved runs of 3 in each arm; exact two-sided sign test over tasks that differ.
Usage: python c01_score_task_matrix.py   (writes c01_score_task_matrix.png and .svg next to this file)
"""
import csv
import sys
from math import comb
from pathlib import Path

from matplotlib.patches import Rectangle

HERE = Path(__file__).resolve().parent
_R = next(p for p in Path(__file__).resolve().parents if (p / "4DEVA-Meta").is_dir())
sys.path.insert(0, str(_R / "4DEVA-Meta" / "tools"))
from fourdeva_paths import DATA, need, run_folder, table  # noqa: E402
sys.path.insert(0, str(_R / "4DEVA-Meta" / "data-visualisation"))
import fourdeva_style as st  # noqa: E402
FIG = HERE.parent / "figures"
FIG.mkdir(exist_ok=True)

DATA_FILE = table("task_runs.csv", "runs")
RUNS = [("L3_S34_bfng", "Budget-Fit", "run 19"), ("L3_S34_bfng_rerun1", "Budget-Fit", "run 29"),
        ("L3_S34_bfng_rerun2", "Budget-Fit", "run 31"), ("L3_S34_v4", "v4", "run 20"),
        ("L3_S34_v4_rerun1", "v4", "run 30"), ("L3_S34_v4_rerun2", "v4", "run 32")]


def sign_p(x, y):
    n = x + y
    return 1.0 if n == 0 else min(1.0, 2 * sum(comb(n, i) for i in range(min(x, y) + 1)) / 2 ** n)


def main():
    S = {}
    for r in csv.DictReader(open(DATA_FILE, encoding="utf-8")):
        S.setdefault(r["run"], {})[r["instance_id"]] = r["resolved"] in ("1", "True", "true")
    tasks = sorted(S[RUNS[0][0]], key=lambda t: (-sum(S[r][t] for r, _, _ in RUNS), t))
    a = {t: sum(S[r][t] for r, arm, _ in RUNS if arm == "Budget-Fit") for t in tasks}
    b = {t: sum(S[r][t] for r, arm, _ in RUNS if arm == "v4") for t in tasks}
    more_b, more_a = sum(b[t] > a[t] for t in tasks), sum(a[t] > b[t] for t in tasks)
    p_h5 = sign_p(more_b, more_a)

    fig = st.figure("wide")
    st.frame(fig, "The score does not differ between Budget-Fit and v4",
             f"34 tasks × 3 unchanged runs per agent. Tasks with more solved runs: v4 {more_b}, Budget-Fit {more_a}, "
             f"equal {len(tasks) - more_a - more_b}.\nExact two-sided sign test over tasks: p = {p_h5:.2f} (H5, pre-registered).",
             "Data: our run records (tables not published) · Kaggle notebooks habanwer/gemma4-deva-l3-s34-bfng and -v4, versions 1-3",
             "4DEVA-Core · C01")

    ax = fig.add_axes([0.15, 0.17, 0.38, 0.60])
    for j, (run, arm, _) in enumerate(RUNS):
        col = st.BUDGET_FIT if arm == "Budget-Fit" else st.V4
        x = j + (0.35 if arm == "v4" else 0)
        for i, t in enumerate(tasks):
            solved = S[run][t]
            ax.add_patch(Rectangle((x + 0.06, i + 0.08), 0.88, 0.84, facecolor=col if solved else st.BG,
                                   edgecolor=col if solved else st.GRID, linewidth=0.8))
    ax.set_xlim(0, 6.35)
    ax.set_ylim(len(tasks), 0)
    labels = [f"{arm}\n{lab}\n{sum(S[run].values())} solved" for run, arm, lab in RUNS]
    ax.set_xticks([j + 0.5 + (0.35 if j >= 3 else 0) for j in range(6)], labels, fontsize=10)
    ax.set_yticks([i + 0.5 for i in range(len(tasks))], tasks, fontsize=8.5)
    ax.tick_params(length=0)
    for s in ("left", "bottom"):
        ax.spines[s].set_visible(False)
    ax.set_title("Each square: one task in one run (filled = solved)", fontsize=13, color=st.MUTED, loc="left", pad=10)

    bx = fig.add_axes([0.70, 0.30, 0.27, 0.42])
    pairs = [("version 1", "run 19", "run 20", RUNS[0][0], RUNS[3][0]),
             ("version 2", "run 29", "run 30", RUNS[1][0], RUNS[4][0]),
             ("version 3", "run 31", "run 32", RUNS[2][0], RUNS[5][0])]
    for k, (name, ra, rb, A, B) in enumerate(pairs):
        only_b = sum(S[B][t] and not S[A][t] for t in tasks)
        only_a = sum(S[A][t] and not S[B][t] for t in tasks)
        y = 2 - k
        bx.barh(y, only_b, color=st.V4, height=0.5)
        bx.barh(y, -only_a, color=st.BUDGET_FIT, height=0.5)
        bx.text(only_b + 0.15, y, f"{only_b}", va="center", fontsize=12)
        bx.text(-only_a - 0.15, y, f"{only_a}", va="center", ha="right", fontsize=12)
        bx.text(7.6, y, f"p = {sign_p(only_a, only_b):.2f}", va="center", fontsize=12, color=st.MUTED)
    bx.axvline(0, color=st.MUTED, linewidth=1)
    bx.set_yticks([2, 1, 0], [f"{n}\n{ra} vs {rb}" for n, ra, rb, _, _ in pairs], fontsize=11)
    bx.tick_params(axis="y", pad=14, length=0)
    bx.tick_params(axis="x", length=0)
    bx.set_xlim(-7, 10.5)
    bx.set_ylim(-1.1, 2.6)
    bx.set_xticks([-6, -4, -2, 0, 2, 4, 6], ["6", "4", "2", "0", "2", "4", "6"])
    bx.set_xlabel("tasks solved by only one agent in the pair")
    bx.text(-3.5, -0.75, "only Budget-Fit", ha="center", color=st.BUDGET_FIT, fontsize=12, fontweight="bold")
    bx.text(3.5, -0.75, "only v4", ha="center", color=st.V4, fontsize=12, fontweight="bold")
    bx.set_title("Same notebook version, paired by task\n(exact two-sided sign test)", fontsize=13, color=st.MUTED,
                 loc="left", pad=12)
    bx.spines["left"].set_visible(False)
    st.save(fig, FIG / "c01_score_task_matrix.png")
    print("H5 sign test p =", round(p_h5, 3), "| v4 more:", more_b, "| Budget-Fit more:", more_a)


if __name__ == "__main__":
    main()
