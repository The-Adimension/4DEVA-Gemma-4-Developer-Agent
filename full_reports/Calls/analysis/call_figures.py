"""4DEVA call patterns K01-K04: tool-call outcomes per run, calls per task, when failures and leaks happen in a session,
and how their rates move with the setup, the model and the point in the session.

Usage: python call_figures.py            (writes K01-K04 PNG/SVG and call_patterns.csv here)
Data: 3-dataset/reply_events.csv and tool_events.csv (2-extraction/call_events.py), runs.csv.
      All paths from calls_paths.py (3-dataset/ in, 5-analysis/ and 6-figures/ out).
"""
import csv
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

CENTRE = next(p for p in Path(__file__).resolve().parents if (p / "calls_paths.py").exists())
if str(CENTRE) not in sys.path:
    sys.path.insert(0, str(CENTRE))
from calls_paths import *  # noqa: E402,F401,F403  (the single path centre)
import fourdeva_style as st  # noqa: E402

X = DATASET
SRC = "Data: 4DEVA-Meta/calls/3-dataset/tool_events.csv, reply_events.csv (from steps.jsonl and trace.json of runs 03, 06-14, 17-33)"
OUTCOMES = [("ok", "ok"), ("error:CommandError", "command failed"), ("error:FileReadError", "read failed"),
            ("error:FileEditError", "edit text not found"), ("error:FileWriteError", "write refused"),
            ("rejected arguments", "arguments rejected"), ("error:BudgetExceeded", "budget exceeded"), ("no result", "no result")]


def rows(p):
    return list(csv.DictReader(open(p, encoding="utf-8")))


def style_axes(ax):
    ax.tick_params(length=0)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(st.GRID)


def group_of(run, model, author=""):
    if model == "12B":
        return "12B single agent"
    if "race" in run:
        return "31B race engineers"
    return "31B single agent"


def main():
    T, Rp = rows(X / "tool_events.csv"), rows(X / "reply_events.csv")
    runs = {r["run"]: r for r in rows(RUNS_CSV)}
    order = sorted({(int(t["run_no"]), t["run"]) for t in T})
    labels = [f"{n:02d} " + runs[r]["agent"].split(" =")[0].split(" (")[0] + (" on 12B" if "12b" in r.lower() else "") for n, r in order]

    # ---- K01 heatmap: share of each outcome per run
    M = np.zeros((len(order), len(OUTCOMES)))
    for i, (_, r) in enumerate(order):
        c = Counter(t["outcome"] for t in T if t["run"] == r)
        n = sum(c.values())
        for j, (k, _) in enumerate(OUTCOMES):
            M[i, j] = 100 * c.get(k, 0) / n if n else 0
    fig = st.figure("document")
    ax = fig.add_axes([0.30, 0.17, 0.62, 0.65])
    im = ax.imshow(np.log10(M + 0.1), aspect="auto", cmap=st.HEAT)
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            ax.text(j, i, f"{M[i, j]:.0f}" if M[i, j] >= 1 else (f"{M[i, j]:.1f}" if M[i, j] > 0 else ""), ha="center", va="center",
                    fontsize=7.5, color=st.TEXT if M[i, j] < (12 if st.THEME == "light" else 40) else st.BG)
    ax.set_yticks(range(len(labels)), labels, fontsize=8)
    ax.set_xticks(range(len(OUTCOMES)), [b for _, b in OUTCOMES], rotation=35, ha="right", fontsize=9)
    style_axes(ax)
    st.frame(fig, "Tool-call outcomes, run by run",
             "Share of each run's tool calls, in % (colour on a log scale). Rejected arguments: the call never ran because\n"
             "a required argument was missing or garbled. No result: the call was cancelled or returned nothing.",
             SRC, "4DEVA-Meta · K01")
    st.save(fig, FIGURES / "k01_outcomes_by_run.png")

    # ---- K02 tool calls per task, per run
    per = defaultdict(Counter)
    for t in T:
        per[t["run"]][t["task"]] += 1
    fig = st.figure("wide")
    ax = fig.add_axes([0.06, 0.22, 0.90, 0.56])
    data = [list(per[r].values()) for _, r in order]
    bp = ax.boxplot(data, patch_artist=True, widths=0.6, showfliers=True,
                    flierprops={"marker": "o", "markersize": 2.5, "markerfacecolor": st.MUTED, "markeredgecolor": "none"})
    for k, (b, (_, r)) in enumerate(zip(bp["boxes"], order)):
        g = group_of(r, "12B" if "12b" in r else "31B")
        b.set_facecolor({"31B single agent": st.V4, "31B race engineers": st.ALT, "12B single agent": st.GEMMA_12B}[g])
        b.set_edgecolor(st.BG)
    for part in ("medians", "whiskers", "caps"):
        for x in bp[part]:
            x.set_color(st.TEXT)
    ax.set_xticks(range(1, len(order) + 1), [f"{n:02d}" for n, _ in order], fontsize=9)
    ax.set_xlabel("run")
    ax.set_ylabel("tool calls per task")
    ax.grid(True, axis="y", color=st.GRID)
    style_axes(ax)
    h = [st.plt.Rectangle((0, 0), 1, 1, color=c, label=l) for l, c in
         (("31B single agent", st.V4), ("31B race (three engineers)", st.ALT), ("12B single agent", st.GEMMA_12B))]
    ax.legend(handles=h, loc="upper left", labelcolor=st.TEXT, ncol=3)
    st.frame(fig, "How many tool calls a task takes, run by run",
             "Box: middle half of the tasks; line: median; dots: single tasks. Race runs count the calls of all three engineers.",
             SRC, "4DEVA-Meta · K02")
    st.save(fig, FIGURES / "k02_calls_per_task.png")

    # ---- K03 timeline: where in the session failures and leaks happen
    EV = [("arguments rejected", lambda: [(t["run"], float(t["session_share"])) for t in T if t["outcome"] == "rejected arguments"], "o", st.BUDGET_FIT),
          ("raw tool-call text", lambda: [(r["run"], float(r["session_share"])) for r in Rp if r["reply_kind"] == "raw_tool_call_text"], "D", st.ALT),
          ("thought markers or loop", lambda: [(r["run"], float(r["session_share"])) for r in Rp if r["reply_kind"] in ("markers", "loop")], "s", st.GEMMA_12B),
          ("reply hit the output limit", lambda: [(r["run"], float(r["session_share"])) for r in Rp if r["hit_output_limit"] == "1"], "^", st.V4)]
    ypos = {r: i for i, (_, r) in enumerate(order)}
    fig = st.figure("document")
    ax = fig.add_axes([0.30, 0.15, 0.62, 0.62])
    rng = np.random.default_rng(0)
    for k, (name, get, mk, col) in enumerate(EV):
        pts = get()
        if pts:
            ax.scatter([p[1] for p in pts], [ypos[p[0]] + (k - 1.5) * 0.17 + rng.uniform(-0.04, 0.04) for p in pts], s=11, marker=mk,
                       color=col, alpha=0.75, label=f"{name} ({len(pts)})", linewidths=0)
    ax.set_yticks(range(len(labels)), labels, fontsize=8)
    ax.invert_yaxis()
    ax.set_xlim(0, 1)
    ax.set_xlabel("point in the task's session (share of its calls)")
    ax.grid(True, axis="x", color=st.GRID)
    style_axes(ax)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.01), ncol=2, labelcolor=st.TEXT, fontsize=9, markerscale=1.8)
    st.frame(fig, "When failures and leaks happen within a task",
             "Each mark is one event, placed at its position in the task's sequence of calls (0 = first, 1 = last).",
             SRC, "4DEVA-Meta · K03")
    st.save(fig, FIGURES / "k03_event_timeline.png")

    # ---- K04 rates by group and session decile
    bins = np.linspace(0, 1, 6)
    out = []
    fig = st.figure("wide")
    kinds = [("arguments rejected per 1,000 tool calls", T, lambda x: x["outcome"] == "rejected arguments"),
             ("edit text not found per 1,000 tool calls", T, lambda x: x["outcome"] == "error:FileEditError"),
             ("raw tool-call text or markers per 1,000 replies", Rp, lambda x: x["reply_kind"] in ("raw_tool_call_text", "markers", "loop")),
             ("replies at the output limit per 1,000 replies", Rp, lambda x: x["hit_output_limit"] == "1")]
    cols = {"31B single agent": st.V4, "31B race engineers": st.ALT, "12B single agent": st.GEMMA_12B}
    for k, (name, src, hit) in enumerate(kinds):
        ax = fig.add_axes([0.06 + (k % 2) * 0.48, 0.52 - (k // 2) * 0.38, 0.42, 0.25])
        for g in cols:
            xs, ys = [], []
            for a, b in zip(bins, bins[1:]):
                sel = [x for x in src if group_of(x["run"], x["model"]) == g and a < float(x["session_share"]) <= b]
                if sel:
                    rate = 1000 * sum(hit(x) for x in sel) / len(sel)
                    xs.append((a + b) / 2); ys.append(rate)
                    out.append({"measure": name, "group": g, "session_from": round(a, 1), "session_to": round(b, 1), "events": sum(hit(x) for x in sel),
                                "denominator": len(sel), "per_1000": round(rate, 1)})
            ax.plot(xs, ys, marker="o", color=cols[g], label=g)
        ax.set_title(name, loc="left", fontsize=13, color=st.TEXT)
        ax.set_xlim(0, 1)
        ax.grid(True, color=st.GRID)
        style_axes(ax)
        if k == 0:
            ax.legend(loc="upper right", labelcolor=st.TEXT, fontsize=9)
    st.frame(fig, "Failure and leak rates by setup and by point in the session",
             "Session split in five equal parts (share of the task's calls). Groups: 31B single agent (runs 03-20, 23, 27, 29-32), 31B race\n"
             "engineers (22, 24-26, 28, 33), 12B single agent (21). Rates per 1,000 calls of that kind in that part of the session.",
             SRC, "4DEVA-Meta · K04")
    st.save(fig, FIGURES / "k04_rates_by_setup_and_session.png")
    with open(ANALYSIS / "call_patterns.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    print("K01-K04 and call_patterns.csv written")


def k05():
    """K05: metadata of each failure and leak kind against successful calls, and failure rates by context size."""
    T, Rp = rows(X / "tool_events.csv"), rows(X / "reply_events.csv")
    num = lambda v: float(v) if v not in ("", None) else None
    def med(g, k):
        v = [num(r[k]) for r in g if num(r[k]) is not None]
        return float(np.median(v)) if v else np.nan
    groups = [("tool call ok", T, lambda r: r["outcome"] == "ok", "context_tokens_at_call", "args_chars"),
              ("command failed", T, lambda r: r["outcome"] == "error:CommandError", "context_tokens_at_call", "args_chars"),
              ("arguments rejected", T, lambda r: r["outcome"] == "rejected arguments", "context_tokens_at_call", "args_chars"),
              ("edit text not found", T, lambda r: r["outcome"] == "error:FileEditError", "context_tokens_at_call", "args_chars"),
              ("raw tool-call text", Rp, lambda r: r["reply_kind"] == "raw_tool_call_text", "prompt_tokens", "completion_tokens"),
              ("thought markers", Rp, lambda r: r["reply_kind"] == "markers", "prompt_tokens", "completion_tokens")]
    cols = ["context tokens", "call size", "point in session", "seconds since previous"]
    M, N, out = [], [], []
    for name, src, sel, ck, sk in groups:
        g = [r for r in src if sel(r)]
        tk = "seconds_since_previous_tool" if src is T else "seconds_to_next_call"
        vals = [med(g, ck), med(g, sk), med(g, "session_share"), med(g, tk)]
        M.append(vals); N.append(len(g))
        out.append({"kind": name, "n": len(g), "context_tokens": vals[0], "call_size": vals[1], "session_share": vals[2], "seconds": vals[3]})
    M = np.array(M)
    base = M[0]
    fig = st.figure("wide")
    ax = fig.add_axes([0.17, 0.20, 0.33, 0.58])
    R_ = M / base
    ax.imshow(np.log2(R_), aspect="auto", cmap="coolwarm", vmin=-3, vmax=3)
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            v = M[i, j]
            ax.text(j, i, (f"{v:,.0f}" if v >= 10 else f"{v:.2f}") + ("" if i == 0 else f"\n×{R_[i, j]:.1f}"), ha="center", va="center", fontsize=8.5, color="#0d1b3a")
    ax.set_yticks(range(len(groups)), [f"{g[0]} ({n:,})" for g, n in zip(groups, N)], fontsize=9)
    ax.set_xticks(range(len(cols)), cols, fontsize=9, rotation=20, ha="right")
    style_axes(ax)
    ax.set_title("median per kind; ×: ratio to successful calls", loc="left", fontsize=11, color=st.TEXT)
    ax2 = fig.add_axes([0.58, 0.20, 0.38, 0.58])
    edges = [0, 4000, 6000, 8000, 10000, 13000, 17000, 25000, 1e9]
    mids = list(range(len(edges) - 1))
    for name, src, sel, key, colr in (("arguments rejected", T, lambda r: r["outcome"] == "rejected arguments", "context_tokens_at_call", st.BUDGET_FIT),
                                      ("edit text not found", T, lambda r: r["outcome"] == "error:FileEditError", "context_tokens_at_call", st.V4),
                                      ("raw tool-call text or markers", Rp, lambda r: r["reply_kind"] in ("raw_tool_call_text", "markers", "loop"), "prompt_tokens", st.ALT)):
        ys = []
        for a, b in zip(edges, edges[1:]):
            g = [r for r in src if num(r[key]) is not None and a <= num(r[key]) < b]
            ys.append(1000 * sum(sel(r) for r in g) / len(g) if g else np.nan)
        ax2.plot(mids, ys, marker="o", color=colr, label=name)
    ax2.set_xticks(mids, ["<4k", "4-6k", "6-8k", "8-10k", "10-13k", "13-17k", "17-25k", "25k+"], fontsize=9)
    ax2.set_xlabel("context at the call (prompt tokens)")
    ax2.set_ylabel("per 1,000 calls")
    ax2.grid(True, color=st.GRID)
    style_axes(ax2)
    ax2.legend(loc="upper left", labelcolor=st.TEXT, fontsize=9)
    st.frame(fig, "What failing calls have in common",
             "Left: median context, size of the call (argument characters for tool calls, completion tokens for replies), point in the session and\n"
             "gap to the neighbouring call. Right: failure and leak rate by context size, runs 03, 06-14, 17-33. Context window: 32,768 tokens in every run.",
             SRC, "4DEVA-Meta · K05")
    st.save(fig, FIGURES / "k05_failure_metadata.png")
    with open(ANALYSIS / "failure_metadata.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(out)


if __name__ == "__main__":
    main()
    k05()


