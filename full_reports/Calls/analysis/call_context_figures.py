"""4DEVA call context K06-K09: failures by tool and model, by temperature and context fill, by server state, and
12B against 31B with everything else equal.

Usage: python call_context_figures.py      (writes K06-K09 PNG/SVG, call_context_rates.csv and pair_12b_31b.csv)
Data: 3-dataset/tool_events.csv, reply_events.csv, server_requests.csv (2-extraction/). All paths from calls_paths.py (3-dataset/ in, 5-analysis/ and 6-figures/ out).
"""
import csv
import os
import sys
from pathlib import Path

import numpy as np

CENTRE = next(p for p in Path(__file__).resolve().parents if (p / "calls_paths.py").exists())
if str(CENTRE) not in sys.path:
    sys.path.insert(0, str(CENTRE))
from calls_paths import *  # noqa: E402,F401,F403  (the single path centre)
import fourdeva_style as st  # noqa: E402

X = DATASET
SRC = "Data: 4DEVA-Meta/calls/3-dataset/tool_events.csv, reply_events.csv, server_requests.csv (runs 03, 06-14, 17-33)"
FAILS = ("CMD_FAIL", "ARG_REJECT", "READ_FAIL", "EDIT_MISS", "WRITE_REFUSED", "ARG_INVALID")
LABEL = {"CMD_FAIL": "command failed", "ARG_REJECT": "arguments rejected", "READ_FAIL": "read failed",
         "EDIT_MISS": "edit text not found", "WRITE_REFUSED": "write refused", "ARG_INVALID": "invalid value"}
OUT = []


def rows(n):
    return list(csv.DictReader(open(X / n, encoding="utf-8")))


def num(v):
    return float(v) if v not in ("", None) else None


def per1000(g, codes):
    return 1000 * sum(x["status_code"] in codes for x in g) / len(g) if g else np.nan


def axes_style(ax):
    ax.tick_params(length=0)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(st.GRID)


def record(fig, group, value, g, codes):
    OUT.append({"figure": fig, "group": group, "value": value, "calls": len(g),
                "events": sum(x["status_code"] in codes for x in g), "per_1000": round(per1000(g, codes), 1) if g else ""})


def k06(T):
    """Stacked bars: failure kinds per 1,000 calls, by tool group and model."""
    cats = [(m, tg) for m in ("31B", "12B") for tg in ("edit", "write", "shell", "read")]
    fig = st.figure("wide")
    ax = fig.add_axes([0.08, 0.16, 0.66, 0.62])
    cols = [st.BUDGET_FIT, st.V4, st.ALT, st.GEMMA_12B, st.MUTED, st.TEXT]
    bottom = np.zeros(len(cats))
    for k, code in enumerate(("ARG_REJECT", "CMD_FAIL", "EDIT_MISS", "READ_FAIL", "WRITE_REFUSED", "ARG_INVALID")):
        vals = []
        for m, tg in cats:
            g = [x for x in T if x["model"] == m and x["tool_group"] == tg]
            vals.append(per1000(g, (code,)) if g else 0)
            record("K06", f"{m} {tg}", LABEL[code], g, (code,))
        ax.bar(range(len(cats)), vals, bottom=bottom, color=cols[k], label=LABEL[code], width=0.62, edgecolor=st.BG, linewidth=1.5)
        bottom += np.nan_to_num(vals)
    ns = [len([x for x in T if x["model"] == m and x["tool_group"] == tg]) for m, tg in cats]
    for i, (b, n) in enumerate(zip(bottom, ns)):
        ax.text(i, b + 8, f"{b:.0f}", ha="center", va="bottom", fontsize=10, color=st.TEXT)
    ax.set_xticks(range(len(cats)), [f"{m}\n{tg}\n({n:,} calls)" for (m, tg), n in zip(cats, ns)], fontsize=9)
    ax.axvline(3.5, color=st.GRID, linewidth=1)
    ax.set_ylim(0, max(bottom) * 1.12)
    ax.set_ylabel("failures per 1,000 calls")
    ax.grid(True, axis="y", color=st.GRID)
    axes_style(ax)
    ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1), labelcolor=st.TEXT, fontsize=10, frameon=False)
    st.frame(fig, "Which tools fail, and how",
             "Failures per 1,000 calls by tool and model, split by kind. 12B: run 21 only (edit: 26 calls, write: 5).",
             SRC, "4DEVA-Meta · K06")
    st.save(fig, FIGURES / "k06_failures_by_tool_and_model.png")


def k07(T):
    """Left: race workers by temperature. Right: 31B calls by context fill, single agent vs race."""
    fig = st.figure("wide")
    ax = fig.add_axes([0.07, 0.18, 0.38, 0.58])
    temps = ("0.2", "0.6", "1.0")
    codes = (("CMD_FAIL", st.V4), ("ARG_REJECT", st.BUDGET_FIT), ("READ_FAIL", st.GEMMA_12B))
    w = 0.25
    for k, (code, col) in enumerate(codes):
        vals = []
        for tp in temps:
            g = [x for x in T if x["role"] == "race worker" and x["temperature"] == tp]
            vals.append(per1000(g, (code,)))
            record("K07", f"race worker temperature {tp}", LABEL[code], g, (code,))
        ax.bar(np.arange(3) + (k - 1) * w, vals, width=w, color=col, label=LABEL[code], edgecolor=st.BG, linewidth=1.5)
        for i, v in enumerate(vals):
            ax.text(i + (k - 1) * w, v + 2, f"{v:.0f}", ha="center", va="bottom", fontsize=9, color=st.TEXT)
    ns = [len([x for x in T if x["role"] == "race worker" and x["temperature"] == tp]) for tp in temps]
    ax.set_xticks(range(3), [f"{tp}\nworker {c}\n({n:,} calls)" for tp, c, n in zip(temps, "abc", ns)], fontsize=9)
    ax.set_ylabel("per 1,000 tool calls")
    ax.set_title("race workers, by temperature", loc="left", fontsize=13, color=st.TEXT)
    ax.grid(True, axis="y", color=st.GRID)
    axes_style(ax)
    ax.legend(loc="upper left", labelcolor=st.TEXT, fontsize=9)

    ax2 = fig.add_axes([0.56, 0.18, 0.40, 0.58])
    edges = [0, .15, .25, .35, .5, .7, 1.01]
    names = ["<15%", "15-25%", "25-35%", "35-50%", "50-70%", "70%+"]
    for setup, col in (("single agent", st.V4), ("coder + analyzer", st.GEMMA_12B), ("race", st.ALT)):
        ys = []
        for (a, b), nm in zip(zip(edges, edges[1:]), names):
            g = [x for x in T if x["model"] == "31B" and x["setup"] == setup and num(x["context_fill"]) is not None and a <= num(x["context_fill"]) < b]
            ys.append(per1000(g, ("ARG_REJECT",)) if len(g) >= 50 else np.nan)
            record("K07", f"31B {setup} context fill {nm}", "arguments rejected", g, ("ARG_REJECT",))
        ax2.plot(range(len(names)), ys, marker="o", color=col, label=setup)
    ax2.set_xticks(range(len(names)), names, fontsize=9)
    ax2.set_xlabel("context fill at the call (prompt tokens / 32,768)")
    ax2.set_ylabel("arguments rejected per 1,000 tool calls")
    ax2.set_title("31B, by context fill", loc="left", fontsize=13, color=st.TEXT)
    ax2.grid(True, color=st.GRID)
    axes_style(ax2)
    ax2.legend(loc="upper left", labelcolor=st.TEXT, fontsize=9)
    st.frame(fig, "Temperature and context fill",
             "Left: each race worker runs at its own temperature and with its own prompt; the two cannot be separated. Runs 22, 24-26, 28, 33.\n"
             "Right: bins with fewer than 50 calls are left out.",
             SRC, "4DEVA-Meta · K07")
    st.save(fig, FIGURES / "k07_temperature_and_context_fill.png")


def k08(T, SR):
    """Left: failure rate by KV-cache use and by requests running. Right: rejected requests per run."""
    fig = st.figure("wide")
    ax = fig.add_axes([0.07, 0.18, 0.40, 0.58])
    kv = [(0, 5, "<5%"), (5, 10, "5-10%"), (10, 15, "10-15%"), (15, 20, "15-20%")]
    for running, col in (("1", st.V4), ("2", st.GEMMA_12B), ("3", st.ALT)):
        ys = []
        for a, b, nm in kv:
            g = [x for x in T if x["model"] == "31B" and x["srv_running"] == running and num(x["srv_kv_cache_pct"]) is not None
                 and a <= num(x["srv_kv_cache_pct"]) < b]
            ys.append(per1000(g, FAILS) if len(g) >= 50 else np.nan)
            record("K08", f"31B running {running} kv {nm}", "any failure", g, FAILS)
        ax.plot(range(len(kv)), ys, marker="o", color=col, label=f"{running} request{'s' if running != '1' else ''} running")
    ax.set_xticks(range(len(kv)), [k[2] for k in kv], fontsize=9)
    ax.set_xlabel("KV-cache use at the call")
    ax.set_ylabel("failures per 1,000 tool calls")
    ax.set_ylim(0, None)
    ax.set_title("31B, by server load", loc="left", fontsize=13, color=st.TEXT)
    ax.grid(True, color=st.GRID)
    axes_style(ax)
    ax.legend(loc="lower left", labelcolor=st.TEXT, fontsize=9)

    ax2 = fig.add_axes([0.58, 0.18, 0.38, 0.58])
    tot = {}
    bad = {}
    for r in SR:
        if r["requests"]:
            tot[r["run_no"]] = tot.get(r["run_no"], 0) + int(r["requests"])
            if r["http_status"] != "200":
                bad[r["run_no"]] = bad.get(r["run_no"], 0) + int(r["requests"])
    runs = sorted(tot, key=int)
    vals = [bad.get(r, 0) for r in runs]
    ax2.bar(range(len(runs)), vals, color=[st.BUDGET_FIT if v else st.GRID for v in vals], width=0.65)
    for i, v in enumerate(vals):
        if v:
            ax2.text(i, v + 0.15, str(v), ha="center", va="bottom", fontsize=9, color=st.TEXT)
    ax2.set_xticks(range(len(runs)), runs, fontsize=8)
    ax2.set_xlabel("run")
    ax2.set_ylabel("requests rejected by the server (HTTP 400)")
    ax2.set_title("prompt + output limit over 32,768 tokens", loc="left", fontsize=13, color=st.TEXT)
    ax2.grid(True, axis="y", color=st.GRID)
    axes_style(ax2)
    for r, v in zip(runs, vals):
        OUT.append({"figure": "K08", "group": f"run {r}", "value": "HTTP 400", "calls": tot[r], "events": v, "per_1000": round(1000 * v / tot[r], 2)})
    st.frame(fig, "Server load and server rejections",
             "Left: KV cache stayed under 20% at 99.9% of calls; bins with fewer than 50 calls are left out. Right: in runs 22, 24-26, 28 and 33\n"
             "the counts equal the context-window overflows found in the logs; run 21's one rejection was not traced to its cause.",
             SRC, "4DEVA-Meta · K08")
    st.save(fig, FIGURES / "k08_server_load_and_rejections.png")


PAIR_31B = ("20", "30", "32")
PAIR_12B = "21"


def k09(T, R):
    """12B against 31B with everything else equal: run 21 against runs 20, 30, 32 (bundle v4, S34, temperature 0.2,
    output limit 6,144, tool budget 28). Left: tool-call status per 1,000 tool calls. Right: reply codes per 1,000 replies."""
    tool_codes = [("CMD_FAIL", "command failed"), ("EDIT_MISS", "edit text not found"), ("ARG_REJECT", "arguments rejected"),
                  ("READ_FAIL", "read failed"), ("BUDGET", "tool budget exhausted")]
    reply_codes = [("MARKERS", "thought markers"), ("LOOP", "loop"), ("CUT_AT_LIMIT", "cut at output limit"),
                   ("RAW_CALL", "raw tool-call text"), ("NO_CALL", "no tool call")]
    runs = PAIR_31B + (PAIR_12B,)
    tab = []
    for n in runs:
        t = [x for x in T if x["run_no"] == n]
        r = [x for x in R if x["run_no"] == n]
        base = {"run_no": n, "model": "12B" if n == PAIR_12B else "31B", "tasks": len({x["task"] for x in t}),
                "tool_calls": len(t), "replies": len(r)}
        for c, _ in tool_codes:
            tab.append({**base, "measure": c, "per": "1,000 tool calls", "events": sum(x["status_code"] == c for x in t),
                        "rate": round(1000 * sum(x["status_code"] == c for x in t) / len(t), 1)})
        for c, _ in reply_codes:
            tab.append({**base, "measure": c, "per": "1,000 replies", "events": sum(x["reply_code"] == c for x in r),
                        "rate": round(1000 * sum(x["reply_code"] == c for x in r) / len(r), 1)})
    with open(ANALYSIS / "pair_12b_31b.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(tab[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(tab)
    rate = {(x["run_no"], x["measure"]): x["rate"] for x in tab}
    fig = st.figure("wide")
    for k, (codes, unit, x0) in enumerate(((tool_codes, "per 1,000 tool calls", 0.15), (reply_codes, "per 1,000 replies", 0.64))):
        ax = fig.add_axes([x0, 0.16, 0.32, 0.60])
        for i, (c, lab) in enumerate(codes):
            v31 = [rate[(n, c)] for n in PAIR_31B]
            ax.plot([min(v31), max(v31)], [i, i], color=st.V4, linewidth=6, alpha=0.35, solid_capstyle="round")
            ax.scatter(v31, [i] * 3, color=st.V4, s=40, zorder=3, label="31B, runs 20, 30, 32" if i == 0 else None)
            ax.scatter([rate[(PAIR_12B, c)]], [i], color=st.GEMMA_12B, marker="D", s=70, zorder=4, label="12B, run 21" if i == 0 else None)
            ax.text(max(max(v31), rate[(PAIR_12B, c)]) + 2, i, f"{rate[(PAIR_12B, c)]:.0f} vs {min(v31):.0f}-{max(v31):.0f}",
                    va="center", fontsize=9, color=st.TEXT)
        ax.set_yticks(range(len(codes)), [lab for _, lab in codes], fontsize=10)
        ax.invert_yaxis()
        ax.set_xlim(0, max(rate[(n, c)] for n in runs for c, _ in codes) * 1.35)
        ax.set_xlabel(unit)
        ax.set_title("tool calls" if k == 0 else "model replies", loc="left", fontsize=13, color=st.TEXT)
        ax.grid(True, axis="x", color=st.GRID)
        axes_style(ax)
        if k == 0:
            ax.legend(loc="lower right", labelcolor=st.TEXT, fontsize=9)
    n12 = next(x for x in tab if x["run_no"] == PAIR_12B)
    st.frame(fig, "12B against 31B, everything else equal",
             "Bundle v4, task set S34, temperature 0.2, output limit 6,144, tool budget 28. Band: spread of the three 31B runs (rerun noise).\n"
             f"12B reached {n12['tasks']} of 34 tasks ({n12['tool_calls']} tool calls, {n12['replies']} replies); each 31B run reached 34.",
             "Data: 4DEVA-Meta/calls/3-dataset/tool_events.csv, reply_events.csv (runs 20, 21, 30, 32)", "4DEVA-Meta · K09")
    st.save(fig, FIGURES / "k09_12b_against_31b.png")


def main():
    T = rows("tool_events.csv")
    k06(T)
    k07(T)
    k08(T, rows("server_requests.csv"))
    k09(T, rows("reply_events.csv"))
    with open(ANALYSIS / "call_context_rates.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(OUT[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(OUT)
    print("K06-K09, call_context_rates.csv and pair_12b_31b.csv written")


if __name__ == "__main__":
    main()
