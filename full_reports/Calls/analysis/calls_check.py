"""Check the tool-call event tables against the raw run records and for free text.

    python calls_check.py      exit code 1 if any check fails; the output is kept in CHECK-RESULT.txt

Checks 3-dataset/. Checks 1-3 and 5b read the run outputs (see calls_paths.py run_dir); in the release they stop with
the download command if a file is missing.

1. Tool calls per run and task = lines of steps.jsonl.
2. Replies per run and task = agent model calls in trace.json.
3. Status counts per run = statuses in steps.jsonl.
4. Every code column holds only values of the code book.
5. No cell holds free text: every text cell is a code, a run or task id, or an agent label from runs.csv;
   no cell is longer than 80 characters; no cell contains a line break.
6. call_summary.csv totals = event table totals.
"""
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

CENTRE = next(p for p in Path(__file__).resolve().parents if (p / "calls_paths.py").exists())
if str(CENTRE) not in sys.path:
    sys.path.insert(0, str(CENTRE))
from calls_paths import *  # noqa: E402,F401,F403  (the single path centre)
from runs_index import entries  # noqa: E402
import call_codes as K  # noqa: E402
import call_context as CX  # noqa: E402
from extract_snapshots import calls  # noqa: E402

C = DATASET
FAIL = []


def check(ok, msg):
    print(("PASS " if ok else "FAIL ") + msg)
    if not ok:
        FAIL.append(msg)


def rows(n):
    return list(csv.DictReader((C / n).open(encoding="utf-8")))


T, R, S = rows("tool_events.csv"), rows("reply_events.csv"), rows("call_summary.csv")
agents = {r["agent"] for r in csv.DictReader(RUNS_CSV.open(encoding="utf-8"))}

# 1-3 against raw records
bad_t, bad_r, bad_s, n_runs = [], [], [], 0
for e in entries():
    d = run_dir(e["folder"])
    if not CX.usable(e, d):
        continue
    n_runs += 1
    st = [json.loads(x) for x in (d / "steps.jsonl").read_text(encoding="utf-8-sig").splitlines() if x.strip()]
    raw = Counter(s["instance_id"] for s in st)
    got = Counter(x["task"] for x in T if x["run"] == e["run"])
    if raw != got:
        bad_t.append(e["run"])
    raw_s = Counter(K.STATUS.get("ok" if s.get("status") in ("ok", "success") else f"error:{s.get('error_type') or 'other'}" if s.get("status") == "error"
                                 else "rejected arguments" if s.get("error_message") else "no result") for s in st)
    if raw_s != Counter(x["status_code"] for x in T if x["run"] == e["run"]):
        bad_s.append(e["run"])
    tm = [json.loads(x) for x in (d / "task_metrics.jsonl").read_text(encoding="utf-8-sig").splitlines() if x.strip()]
    rc = Counter()
    for t in (x["instance_id"] for x in tm if x.get("status") == "ran"):
        tp = d / "tasks" / t / "trace.json"
        if tp.exists():
            rc[t] = len(list(calls(json.loads(tp.read_text(encoding="utf-8-sig")).get("steps", []))))
    if +rc != Counter(x["task"] for x in R if x["run"] == e["run"]):
        bad_r.append(e["run"])
check(not bad_t, f"tool calls per task match steps.jsonl in {n_runs} runs" + (f" (differ: {bad_t})" if bad_t else ""))
check(not bad_r, f"replies per task match trace.json in {n_runs} runs" + (f" (differ: {bad_r})" if bad_r else ""))
check(not bad_s, f"status counts match steps.jsonl in {n_runs} runs" + (f" (differ: {bad_s})" if bad_s else ""))

# 4 closed code lists
ERR = {"", "missing required argument", "other rejection", "start line after end line", "invalid value", "arguments fused into path",
       "path not found", "other read failure", "path outside workspace", "other write refusal", "old and new text identical",
       "old text not found", "other edit failure", "tool budget exhausted", "time limit", "tests failed", "python other exception",
       "git error", "wrong command option", "command not found", "other command failure", "non-zero exit, no message", "other"} | {f"python {n}" for n in K.BUILTIN_EXC}
CMD = {"", "python here-doc", "run tests", "run python", "search", "view", "edit by shell", "git", "file system", "install or format",
       "shell logic", "print", "call token in command", "cd only", "empty", "other"}
CTX = {"", "<4k", "4-6k", "6-8k", "8-10k", "10-13k", "13-17k", "17-25k", "25k+"}
CODES = {"tool_events.csv": (T, {"setup": {"single agent", "coder + analyzer", "race"}, "status_code": set(K.STATUS.values()), "error_code": ERR,
                                 "cmd_class": CMD, "tool_group": set(K.TOOL_GROUP.values()) | {"other"}, "ctx_bin": CTX,
                                 "size_bin": {"<100", "100-250", "250-500", "500+"}, "pos_bin": {f"Q{i}" for i in range(1, 6)},
                                 "retry": {"first try", "after a failure", "after same failure"},
                                 "role": set(K.SETUP.values()), "author_link": {"tool and arguments", "tool and time"},
                                 "author": set(K.SETUP), "issued": {"alone", "with others"},
                                 "recovery": {"", "next call", "2-3 calls", "4+ calls", "never"}, "model": {"31B", "12B"}}),
         "reply_events.csv": (R, {"setup": set(K.SETUP.values()), "reply_code": set(K.REPLY.values()) | {"CUT_AT_LIMIT"}, "ctx_bin": CTX,
                                  "pos_bin": {f"Q{i}" for i in range(1, 6)}, "raw_call_separator": {"", "colon", "space", "comma", "brace"},
                                  "model": {"31B", "12B"}})}
for name, (data, spec) in CODES.items():
    for col, allowed in spec.items():
        extra = {x[col] for x in data} - allowed
        check(not extra, f"{name} {col}: only code-book values" + (f" (unexpected: {sorted(extra)[:5]})" if extra else ""))

# 4b race tool calls split by role; every time link had candidates of one author only
check(all(x["role"] in ("race lane", "race worker") for x in T if x["setup"] == "race"), "race tool calls: every call has a lane or worker role")

# 5 free-text scan
TASK = re.compile(r"^[A-Za-z0-9_.\-]+$")
NUM = re.compile(r"^-?\d+(\.\d+)?$")
for name, (data, spec) in CODES.items():
    allowed_cols = set(spec) | {"agent_version", "run", "task", "author", "tool", "outcome", "reply_kind"}
    bad = []
    for x in data:
        for k, v in x.items():
            if v == "" or NUM.match(v):
                continue
            if "\n" in v or len(v) > 80:
                bad.append((k, "long or multi-line"))
            elif k not in allowed_cols:
                bad.append((k, "text in a numeric column"))
            elif k == "agent_version" and v not in agents:
                bad.append((k, "not a runs.csv label"))
            elif k == "task" and not TASK.match(v):
                bad.append((k, "not a task id"))
    check(not bad, f"{name}: no free text in {len(data)} rows" + (f" (first: {bad[:3]})" if bad else ""))

# 5b context tables: rows against raw records, setup against vllm_command.json, no text
raw = CX.build()
for name, rows_ in raw.items():
    got = rows(name)
    same = len(got) == len(rows_) and all(str(a[k]) == b[k] for a, b in zip(rows_, got) for k in a)
    check(same, f"{name}: {len(got)} rows equal a fresh read of the raw files")
win = {r["context_window"] for r in rows("role_setup.csv")}
check(win == {"32768"}, f"role_setup.csv: context window from --max-model-len = {sorted(win)}")
pairs = {(x["run"], x["author"]) for x in R} | {(x["run"], x["author"]) for x in T if x["author"]}
have = {(r["run"], r["author"]) for r in rows("role_setup.csv")}
check(pairs <= have, f"role_setup.csv covers every run and author of the events ({len(pairs)} pairs)")
n400 = {r["run_no"]: int(r["requests"]) for r in rows("server_requests.csv") if r["requests"] and r["http_status"] != "200"}
print("     non-200 requests per run:", n400)
check(all(x["temperature"] != "" for x in T + R), "every event has the temperature of its author")
for name in ("role_setup.csv", "server_states.csv", "server_requests.csv", "task_server.csv", "task_patches.csv"):
    bad = [(k, v) for r in rows(name) for k, v in r.items()
           if v and not NUM.match(v) and k not in ("run", "task", "author", "model", "http_status") ]
    check(not bad, f"{name}: no free text" + (f" (first: {bad[:3]})" if bad else ""))

# 6 summary totals
for by in ("run", "setup", "model"):
    s = [r for r in S if r["by"] == by]
    check(sum(int(r["tool_calls"]) for r in s) == len(T), f"call_summary by {by}: tool calls add up to {len(T)}")
check(sum(int(r["OK"]) for r in S if r["by"] == "run") == sum(x["status_code"] == "OK" for x in T), "call_summary OK counts add up")

print(f"\n{'ALL CHECKS PASS' if not FAIL else f'{len(FAIL)} CHECK(S) FAIL'}")
sys.exit(1 if FAIL else 0)
