"""4DEVA & RACE, part 3: figure R05 and race_numbers.csv.

    python race_throughput.py

R05: three ways the same server was used. Single agent on 31B (runs 20, 23, 27, 30, 32), single agent on 12B (run 21)
and the race of three 31B engineers (runs 22, 25, 28, 33): generated tokens per wall-clock second, generated tokens per
second of request time, and the share of tasks solved.
Reads 4DEVA-Meta/data/runs/runs.csv. Writes ../figures/r05_server_use.png (and .svg) and race_numbers.csv.
"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RELEASE = next(p for p in HERE.parents if (p / "4DEVA-Meta").is_dir())
sys.path.insert(0, str(RELEASE / "4DEVA-Meta" / "data-visualisation"))
import fourdeva_style as st  # noqa: E402

DATA = RELEASE / "4DEVA-Meta" / "data"
FIG = HERE.parent / "figures"
FIG.mkdir(exist_ok=True)
GROUPS = [("31B · single agent", ("20", "23", "27", "30", "32"), st.V4),
          ("12B · single agent", ("21",), st.GEMMA_12B),
          ("31B · race of three", ("22", "25", "28", "33"), st.ALT)]
NUMS = []


def note(name, value, source="runs.csv"):
    NUMS.append({"number": name, "value": value, "source": source})
    return value


runs = {r["n"]: r for r in csv.DictReader(open(DATA / "runs" / "runs.csv", encoding="utf-8"))}


def measures(n):
    r = runs[n]
    wall = note(f"generated tokens per wall-clock second, run {n}", float(r["generated_tokens_per_wall_s"]))
    req = note(f"generated tokens per second of request time, run {n}",
               round(float(r["generated_tokens"]) / float(r["vllm_request_latency_s"]), 1))
    inflight = note(f"requests in flight, mean, run {n}", round(float(r["streams_in_flight"]), 2))
    share = note(f"solved share of tasks run, run {n}", round(int(r["resolved"]) / int(r["tasks_ran"]), 3))
    note(f"solved, run {n}", f"{r['resolved']} of {r['tasks_ran']}")
    return wall, req, inflight, share


def r05():
    fig = st.figure("wide")
    order = [(n, lab, col) for lab, ns, col in GROUPS for n in ns]
    vals = {n: measures(n) for n, _, _ in order}
    panels = [(0, "generated tokens per wall-clock second", "tokens/s", "{:.1f}"),
              (1, "generated tokens per second of request time", "tokens/s", "{:.1f}"),
              (3, "share of tasks solved", "share of tasks run", "{:.2f}")]
    xs, x = [], 0
    for i, (n, lab, col) in enumerate(order):
        if i and order[i - 1][1] != lab:
            x += 0.8
        xs.append(x)
        x += 1
    for k, (idx, title, unit, fmt) in enumerate(panels):
        ax = fig.add_axes([0.05 + k * 0.32, 0.22, 0.27, 0.52])
        for xi, (n, lab, col) in zip(xs, order):
            v = vals[n][idx]
            ax.bar(xi, v, color=col, width=0.8)
            ax.text(xi, v, fmt.format(v), ha="center", va="bottom", fontsize=8, color=st.TEXT)
        ax.set_xticks(xs, [f"run {n}" for n, _, _ in order], rotation=60, ha="right", fontsize=8)
        ax.set_title(title, loc="left", fontsize=12, color=st.TEXT)
        ax.set_ylabel(unit)
        if idx == 3:
            ax.set_ylim(0, 1)
        ax.tick_params(length=0)
        ax.grid(True, axis="y", color=st.GRID)
        if k == 0:
            for lab, ns, col in GROUPS:
                ax.bar(0, 0, color=col, label=lab)
            ax.legend(loc="upper left", labelcolor=st.TEXT, fontsize=9, frameon=False)
    st.frame(fig, "Two ways to more tokens per second",
             "Same server, 4x L4, vLLM 0.19.1. A smaller model (12B, at most one request in flight)\n"
             "and three concurrent 31B engineers (2.6-2.8 in flight) both about double the tokens per wall-clock second.\n"
             "Each race request decodes slower than a single 31B request; 12B's requests decode faster.",
             "Data: 4DEVA-Meta/data/runs/runs.csv · S34 runs; run 21 (12B) reached 19 of 34 tasks", "4DEVA & RACE · R05")
    st.save(fig, FIG / "r05_server_use.png")


if __name__ == "__main__":
    r05()
    with open(HERE / "race_numbers.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["number", "value", "source"], lineterminator="\n")
        w.writeheader()
        w.writerows(NUMS)
    print(f"R05 and race_numbers.csv ({len(NUMS)} numbers) written")
