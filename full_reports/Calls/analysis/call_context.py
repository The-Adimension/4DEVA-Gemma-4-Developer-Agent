"""Context of tool-call events: run setup per role, server state over time, server request outcomes, per-task server
counters and the structure of our patches. Read by call_events.py; also writes its own tables.

    python call_context.py [--publish]

Runs from anywhere; all paths come from calls_paths.py. Sources: FOURDEVA_WORKING_ROOT/kaggle-runs if set, else the
release run folders (traces and step records must be downloaded first; the script stops with the command).
Writes rerun/ and compares with 3-dataset/; --publish copies the result into 3-dataset/.

Tables:
  role_setup.csv      per run and author role: model, context window (--max-model-len), temperature, top_p, output limit,
                      tool budget, turn limit, time limit, prompt characters (counts only; the prompt is not kept)
  server_states.csv   per run: every vLLM engine line: time (UTC), prompt and generation tokens/s, requests running and
                      waiting, KV-cache use %, prefix-cache hit %
  server_requests.csv per run: chat-completion requests by HTTP status, and for each non-200 the time of the nearest
                      preceding timestamped log line
  task_server.csv     per run and task: requests ended by stop, length, abort, error, repetition; preemptions; mean time
                      to first token; mean request latency
  task_patches.csv    per run and task: files, hunks, lines added and removed, test files changed (counts only; no paths)
No prompt, patch or log text is written.
"""
import csv
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

CENTRE = next(p for p in Path(__file__).resolve().parents if (p / "calls_paths.py").exists())
if str(CENTRE) not in sys.path:
    sys.path.insert(0, str(CENTRE))
from calls_paths import *  # noqa: E402,F401,F403  (the single path centre)
from runs_index import entries  # noqa: E402

OUT = RERUN
ENGINE = re.compile(r"INFO (\d\d-\d\d \d\d:\d\d:\d\d) .*Avg prompt throughput: ([\d.]+) tokens/s, Avg generation throughput: ([\d.]+) tokens/s, "
                    r"Running: (\d+) reqs, Waiting: (\d+) reqs, GPU KV cache usage: ([\d.]+)%, Prefix cache hit rate: ([\d.]+)%")
STAMP = re.compile(r"INFO (\d\d-\d\d \d\d:\d\d:\d\d) ")
POST = re.compile(r'"POST /v1/chat/completions HTTP/[\d.]+" (\d{3})')


def yaml_val(text, key):
    m = re.search(rf"^\s*{key}:\s*([^\s#]+)", text or "", re.M)
    return m.group(1) if m else ""


def read(p):
    return p.read_text(encoding="utf-8", errors="replace") if p.exists() else ""


def jl(p):
    return [json.loads(x) for x in p.read_text(encoding="utf-8-sig").splitlines() if x.strip()]


def run_dir_of(e):
    return run_dir(e["folder"])


def usable(e, d):
    """Whether run e enters the analysis. With FOURDEVA_WORKING_ROOT: runs with step records. In the release: the runs
    of the stored dataset; a missing step record, variant folder or trace stops with the download command."""
    if WORKING_ROOT:
        return (d / "steps.jsonl").exists()
    if e["run"] not in EXPECTED:
        return False
    need(d / "steps.jsonl", f"run {e['n']:02d} steps.jsonl")
    need(d / "variant/eval_config.yaml", f"run {e['n']:02d} variant folder (unpacked)")
    first = next(t["instance_id"] for t in jl(d / "task_metrics.jsonl") if t.get("status") == "ran")
    need(d / "tasks" / first / "trace.json", f"run {e['n']:02d} trace.json")
    return True


EXPECTED = {r["value"] for r in csv.DictReader((DATASET / "call_summary.csv").open(encoding="utf-8")) if r["by"] == "run"}


def compare(names):
    """Compare tables written to rerun/ with 3-dataset/; 3-dataset/ is only replaced by --publish."""
    import hashlib
    for n in names:
        a, b = OUT / n, DATASET / n
        same = a.exists() and b.exists() and hashlib.sha256(a.read_bytes()).digest() == hashlib.sha256(b.read_bytes()).digest()
        print(f"{'same as 3-dataset' if same else 'DIFFERS from 3-dataset'}: {n}")


def publish(names):
    """--publish: copy the rerun tables into 3-dataset/ and rewrite its SHA256SUMS."""
    import hashlib
    import shutil
    for n in names:
        shutil.copyfile(OUT / n, DATASET / n)
    lines = [f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}" for p in sorted(DATASET.iterdir()) if p.name != "SHA256SUMS"]
    (DATASET / "SHA256SUMS").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"published {len(names)} tables to {DATASET}")


def stamp(year, s):
    return datetime.strptime(f"{year}-{s}", "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc).timestamp()


def role_setup(e, d):
    v = d / "variant"
    ev = read(v / "eval_config.yaml")
    cmd = read(d / "vllm_command.json")
    mlen = re.search(r'"--max-model-len",\s*"(\d+)"', cmd)
    model = "12B" if "12b" in read(v / "agent.yaml").lower() or "12b" in cmd.lower() else "31B"
    base = {"run": e["run"], "run_no": e["n"], "model": model, "context_window": int(mlen.group(1)) if mlen else "",
            "tool_budget": yaml_val(ev, "max_tool_calls"), "turn_limit": yaml_val(ev, "max_turns"),
            "time_limit_min": yaml_val(ev, "max_time_minutes")}
    if next(v.rglob("lane_sampling.yaml"), None):
        roles = [(f"lane_{x}", next(v.rglob("lane_sampling.yaml")), v / f"prompts/lane_{x}.md") for x in "abc"]
        roles += [(f"worker_{x}", v / f"worker_{x}_sampling.yaml", v / f"prompts/worker_{x}.md") for x in "abc"]
        roles = [(a, s if s.exists() else next(v.rglob(s.name), s), p if p.exists() else next(v.rglob(p.name), p)) for a, s, p in roles]
    else:
        s = v / "configs/sampling.yaml"
        roles = [("swe_agent", s, v / "prompts/system.md"), ("swe_coder", s, v / "prompts/system.md")]
        an = next(v.rglob("analyzer.md"), None)
        if an:
            roles.append(("code_analyzer", s, an))
    out = []
    for a, s, p in roles:
        t = read(s)
        out.append({**base, "author": a, "temperature": yaml_val(t, "temperature"), "top_p": yaml_val(t, "top_p"),
                    "output_limit": yaml_val(t, "max_output_tokens"), "prompt_chars": len(read(p)) if p and p.exists() else ""})
    return out


def server(e, d):
    year = json.loads(read(d / "times.json") or "{}").get("created", "2026")[:4]
    states, reqs, last = [], {}, None
    bad = []
    for line in read(d / "vllm_server.log").splitlines():
        m = STAMP.search(line)
        if m:
            last = m.group(1)
        g = ENGINE.search(line)
        if g:
            states.append({"run": e["run"], "run_no": e["n"], "time_utc": stamp(year, g.group(1)), "prompt_tok_s": float(g.group(2)),
                           "gen_tok_s": float(g.group(3)), "running": int(g.group(4)), "waiting": int(g.group(5)),
                           "kv_cache_pct": float(g.group(6)), "prefix_hit_pct": float(g.group(7))})
        p = POST.search(line)
        if p:
            reqs[p.group(1)] = reqs.get(p.group(1), 0) + 1
            if p.group(1) != "200":
                bad.append({"run": e["run"], "run_no": e["n"], "http_status": p.group(1), "time_utc": stamp(year, last) if last else ""})
    req_rows = [{"run": e["run"], "run_no": e["n"], "http_status": k, "requests": n, "time_utc": ""} for k, n in sorted(reqs.items())]
    return states, req_rows + bad


def task_server(e, d):
    rows = []
    for t in jl(d / "task_metrics.jsonl"):
        if t.get("status") != "ran":
            continue
        v = t.get("vllm") or {}
        g = lambda k: v.get(k) or 0  # noqa: E731
        n_ttft, n_lat = g("vllm:time_to_first_token_seconds_count"), g("vllm:e2e_request_latency_seconds_count")
        rows.append({"run": e["run"], "run_no": e["n"], "task": t["instance_id"],
                     "ended_stop": g("requests_finished_stop"), "ended_length": g("requests_finished_length"),
                     "ended_abort": g("requests_finished_abort"), "ended_error": g("requests_finished_error"),
                     "ended_repetition": g("requests_finished_repetition"), "preemptions": g("vllm:num_preemptions_total"),
                     "ttft_mean_s": round(g("vllm:time_to_first_token_seconds_sum") / n_ttft, 3) if n_ttft else "",
                     "latency_mean_s": round(g("vllm:e2e_request_latency_seconds_sum") / n_lat, 3) if n_lat else "",
                     "server_counters": int(bool(v))})
    return rows


def patches(e, d):
    rows = []
    for t in jl(d / "task_metrics.jsonl"):
        if t.get("status") != "ran":
            continue
        txt = read(d / "tasks" / t["instance_id"] / "patch.diff")
        files = re.findall(r"^diff --git a/(\S+)", txt, re.M)
        rows.append({"run": e["run"], "run_no": e["n"], "task": t["instance_id"], "patch_files": len(files),
                     "test_files": sum(bool(re.search(r"(^|/)(tests?/|test_[^/]*$|[^/]*_test\.py$|conftest\.py$)", f)) for f in files),
                     "hunks": len(re.findall(r"^@@ ", txt, re.M)),
                     "lines_added": len(re.findall(r"^\+(?!\+\+ )", txt, re.M)), "lines_removed": len(re.findall(r"^-(?!-- )", txt, re.M))})
    return rows


def build():
    setup, states, reqs, ts, pt = [], [], [], [], []
    for e in entries():
        d = run_dir_of(e)
        if not usable(e, d):
            continue
        setup += role_setup(e, d)
        s, r = server(e, d)
        states += s
        reqs += r
        ts += task_server(e, d)
        pt += patches(e, d)
    return {"role_setup.csv": setup, "server_states.csv": states, "server_requests.csv": reqs, "task_server.csv": ts, "task_patches.csv": pt}


def write(tables):
    OUT.mkdir(parents=True, exist_ok=True)
    for name, rows in tables.items():
        with (OUT / name).open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
        print(f"{OUT / name}: {len(rows)} rows")


if __name__ == "__main__":
    tables = build()
    write(tables)
    compare(tables)
    if "--publish" in sys.argv:
        publish(tables)
