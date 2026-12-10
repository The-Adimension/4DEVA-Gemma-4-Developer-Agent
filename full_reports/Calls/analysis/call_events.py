"""Events of every model reply and every tool call in all runs, for the call-pattern figures.

    python call_events.py [--publish]

Runs from anywhere; all paths come from calls_paths.py. Sources: FOURDEVA_WORKING_ROOT/kaggle-runs if set, else the
release run folders (traces and step records must be downloaded first; the script stops with the command).
Writes rerun/ and compares with 3-dataset/; --publish copies the result into 3-dataset/.

Tables:
  reply_events.csv  one row per agent model call (trace.json): run, task, author, call index and share of the session,
                    elapsed seconds, completion tokens, reply kind (classify.py rules: tool_call, raw_tool_call_text,
                    markers, loop, no_tool_call), raw tool-call shape (separator after `call`), hit the output limit
                    + context (prompt tokens), cached tokens, output/context ratio, thinking/visible/tool-argument characters,
                    tool-argument share of the output, seconds to the next call, share of the task's elapsed time
  tool_events.csv   one row per tool call (steps.jsonl): run, task, call index and share of the session, elapsed seconds,
                    tool, outcome (ok, error:<type>, rejected arguments, no result), fallback, failed edit,
                    argument and result characters, context tokens of the reply that issued it, seconds since the previous tool
  call_summary.csv  counts of every status, reply and recovery code per run, per setup and per model
Code columns (setup, status_code, error_code, cmd_class, reply_code, bins, retry, recovery) follow call_codes.py and CODEBOOK.md.
No text from tasks, tests or repositories is written: only labels, codes, counts and times.
"""
import csv
import json
import re
import sys
from pathlib import Path

CENTRE = next(p for p in Path(__file__).resolve().parents if (p / "calls_paths.py").exists())
if str(CENTRE) not in sys.path:
    sys.path.insert(0, str(CENTRE))
from calls_paths import *  # noqa: E402,F401,F403  (the single path centre)
from runs_index import entries  # noqa: E402
import rules  # noqa: E402
import call_codes as K  # noqa: E402
import call_context as X  # noqa: E402
import bisect  # noqa: E402
from datetime import datetime  # noqa: E402
from extract_snapshots import calls  # noqa: E402
from classify import classify, from_trace_call  # noqa: E402

OUT = RERUN


def jl(p):
    return [json.loads(x) for x in p.read_text(encoding="utf-8-sig").splitlines() if x.strip()]


def author(call):
    for s in call:
        tcs = s.get("tool_calls") or []
        a = ((tcs[0].get("extra") or {}).get("author") if tcs else None) or (s.get("extra") or {}).get("author")
        if a:
            return a
    return ""


def canon(a):
    if isinstance(a, str):
        try:
            a = json.loads(a)
        except ValueError:
            return a
    if not isinstance(a, dict):
        return str(a)[:120]
    return json.dumps({k: str(v).strip()[:120] for k, v in a.items()}, sort_keys=True)


def link_authors(ss, tcs):
    """Author of each step: the unused trace tool call with the same tool and arguments (first 120 characters of each);
    else the same tool at the nearest time. Step records keep shortened argument values."""
    used, out = set(), []
    for s in ss:
        key = (s.get("tool"), canon(s.get("args") or {}))
        j = next((k for k, c in enumerate(tcs) if k not in used and (c[0], c[1]) == key), None)
        how = "tool and arguments"
        if j is None:
            cand = [k for k, c in enumerate(tcs) if k not in used and c[0] == s.get("tool")]
            j = min(cand, key=lambda k: abs(tcs[k][3] - (s.get("elapsed_s") or 0))) if cand else None
            how = "tool and time" if j is not None else "not linked"
        if j is not None:
            used.add(j)
        out.append((tcs[j][2] if j is not None else "", how, tcs[j][4] if j is not None else None))
    return out


def main():
    R = {r["run"]: r for r in csv.DictReader(RUNS_CSV.open(encoding="utf-8"))}
    replies, tools = [], []
    ctx_by_task, tc_by_task, t0_by_task, calls_per_reply = {}, {}, {}, {}
    ctxt = X.build()
    X.write(ctxt)
    setup_by = {(r_["run"], r_["author"]): r_ for r_ in ctxt["role_setup.csv"]}
    states = {}
    for s_ in ctxt["server_states.csv"]:
        states.setdefault(s_["run"], []).append(s_)
    for v_ in states.values():
        v_.sort(key=lambda s_: s_["time_utc"])

    def state_at(run, ts):
        """Engine line at or before ts, at most 15 s earlier (vLLM logs about every 10 s while busy)."""
        lst = states.get(run, [])
        k = bisect.bisect_right([s_["time_utc"] for s_ in lst], ts) - 1 if lst else -1
        if k < 0 or ts - lst[k]["time_utc"] > 15:
            return {"srv_running": "", "srv_waiting": "", "srv_kv_cache_pct": "", "srv_gen_tok_s": "", "srv_prefix_hit_pct": ""}
        s_ = lst[k]
        return {"srv_running": s_["running"], "srv_waiting": s_["waiting"], "srv_kv_cache_pct": s_["kv_cache_pct"],
                "srv_gen_tok_s": s_["gen_tok_s"], "srv_prefix_hit_pct": s_["prefix_hit_pct"]}

    def role_cols(run, a, pt):
        rs = setup_by.get((run, a)) or setup_by.get((run, "swe_agent")) or {}
        win = rs.get("context_window") or 0
        lim = int(rs["output_limit"]) if rs.get("output_limit") else 0
        return {"temperature": rs.get("temperature", ""), "output_limit": lim or "", "context_window": win,
                "context_fill": round(pt / win, 3) if win and pt not in ("", None) else "",
                "headroom_tokens": win - pt - lim if win and lim and pt not in ("", None) else ""}
    for e in entries():
        d = run_dir(e["folder"])
        if not X.usable(e, d):
            continue
        cap = None
        z = d / "variant/configs/sampling.yaml"
        if z.exists():
            m = re.search(r"max_output_tokens:\s*(\d+)", z.read_text(encoding="utf-8"))
            cap = int(m.group(1)) if m else None
        model = "12B" if "12b" in (R[e["run"]].get("agent") or "").lower() or e["run"].endswith("12b") else "31B"
        tm = {t["instance_id"]: t for t in jl(d / "task_metrics.jsonl") if t.get("status") == "ran"}
        for t in tm:
            tp = d / "tasks" / t / "trace.json"
            if not tp.exists():
                continue
            steps = json.loads(tp.read_text(encoding="utf-8-sig")).get("steps", [])
            t0 = datetime.fromisoformat(tm[t]["started_at"]).timestamp() if tm[t].get("started_at") else None
            cs = list(calls(steps))
            reply_of = {id(s_): k for k, (_, c_) in enumerate(cs) for s_ in c_}
            starts = [round((c_[0].get("extra") or {}).get("elapsed_s") or 0, 1) for _, c_ in cs]
            for i, (_, call) in enumerate(cs):
                lim_ = (setup_by.get((e["run"], author(call))) or setup_by.get((e["run"], "swe_agent")) or {}).get("output_limit")
                c = classify(from_trace_call(call, int(lim_) if lim_ else (cap or 6144)))
                vis = "".join(s.get("message") or "" for s in call if (s.get("extra") or {}).get("event_type") in ("text", "final"))
                sep = re.match(r"\s*<\|tool_call>\s*call(.)", vis)
                think = sum(len(s.get("message") or "") for s in call if (s.get("extra") or {}).get("event_type") == "thinking")
                targs = sum(len(json.dumps(tc.get("arguments") or tc.get("args") or {})) for s in call for tc in (s.get("tool_calls") or []))
                mt = call[0].get("metrics") or {}
                pt, ct = mt.get("prompt_tokens") or 0, mt.get("completion_tokens") or 0
                replies.append({"run": e["run"], "run_no": e["n"], "model": model, "task": t, "author": author(call),
                                "call_index": i + 1, "calls_in_task": len(cs), "session_share": round((i + 1) / len(cs), 3),
                                "elapsed_s": round((call[0].get("extra") or {}).get("elapsed_s") or 0, 1),
                                "completion_tokens": c["completion_tokens"], "reply_kind": c["kind"],
                                "raw_call_separator": {":": "colon", " ": "space", ",": "comma", "{": "brace"}.get(sep.group(1), sep.group(1)) if sep else "",
                                "hit_output_limit": int(c["hit_token_cap"]),
                                "prompt_tokens": pt, "cached_tokens": mt.get("cached_tokens") or 0,
                                "output_to_context": round(ct / pt, 4) if pt else "",
                                "thinking_chars": think, "visible_chars": len(vis), "tool_args_chars": targs,
                                "tool_args_share_of_output": round(targs / (think + len(vis) + targs), 3) if (think + len(vis) + targs) else "",
                                "seconds_to_next_call": round(starts[i + 1] - starts[i], 1) if i + 1 < len(cs) else "",
                                "task_elapsed_share": round(starts[i] / starts[-1], 3) if starts[-1] else ""})
                r_ = replies[-1]
                r_.update({"setup": K.SETUP.get(r_["author"], "unknown"), "agent_version": R[e["run"]].get("agent", ""),
                           "reply_code": "CUT_AT_LIMIT" if r_["hit_output_limit"] and c["kind"] != "loop" else K.REPLY.get(c["kind"], "OTHER"),
                           "ctx_bin": K.ctx_bin(pt), "pos_bin": K.pos_bin(r_["session_share"]),
                           "tool_calls_in_reply": sum(len(s.get("tool_calls") or []) for s in call)})
                r_.update(role_cols(e["run"], r_["author"], pt))
                r_.update(state_at(e["run"], t0 + r_["elapsed_s"]) if t0 else state_at("", 0))
            ctx = [(starts[i], (c_[0].get("metrics") or {}).get("prompt_tokens") or 0) for i, (_, c_) in enumerate(cs)]
            ctx_by_task[(e["run"], t)] = ctx
            tc_by_task[(e["run"], t)] = [(tc.get("function_name"), canon(tc.get("arguments")), (tc.get("extra") or {}).get("author") or "",
                                          (s.get("extra") or {}).get("elapsed_s") or 0, reply_of.get(id(s))) for s in steps for tc in (s.get("tool_calls") or [])]
            t0_by_task[(e["run"], t)] = t0
            calls_per_reply[(e["run"], t)] = {k: sum(len(s_.get("tool_calls") or []) for s_ in c_) for k, (_, c_) in enumerate(cs)}
        roles = {r_["setup"] for r_ in replies if r_["run"] == e["run"]}
        run_setup = "race" if roles & {"race lane", "race worker"} else "coder + analyzer" if "coder + analyzer" in roles else "single agent"
        st = jl(d / "steps.jsonl") if (d / "steps.jsonl").exists() else []
        per = {}
        for s in st:
            per.setdefault(s["instance_id"], []).append(s)
        for t, ss in per.items():
            ss.sort(key=lambda s: s["step_id"])
            ctx = ctx_by_task.get((e["run"], t), [])
            auth = link_authors(ss, tc_by_task.get((e["run"], t), []))
            for i, s in enumerate(ss):
                a = s.get("args") or {}
                el = s.get("elapsed_s") or 0
                prev = [p_ for ts, p_ in ctx if ts <= el]
                status = s.get("status")
                outcome = ("ok" if status in ("ok", "success") else f"error:{s.get('error_type') or 'other'}" if status == "error"
                           else "rejected arguments" if s.get("error_message") else "no result")
                tools.append({"run": e["run"], "run_no": e["n"], "model": model, "task": t, "call_index": i + 1, "calls_in_task": len(ss),
                              "session_share": round((i + 1) / len(ss), 3), "elapsed_s": round(s.get("elapsed_s") or 0, 1),
                              "tool": s.get("tool"), "outcome": outcome,
                              "fallback": int(rules.is_fallback(s.get("tool"), str(a.get("command", "")))),
                              "failed_edit": int(rules.is_failed_edit(s.get("tool"), status, s.get("error_message"))),
                              "args_chars": len(json.dumps(a)) if not isinstance(a, str) else len(a),
                              "observation_chars": s.get("observation_chars") or 0,
                              "context_tokens_at_call": prev[-1] if prev else "",
                              "seconds_since_previous_tool": round(el - (ss[i - 1].get("elapsed_s") or 0), 1) if i else ""})
                x = tools[-1]
                code = K.STATUS.get(outcome, "OTHER")
                cpr = calls_per_reply.get((e["run"], t), {}).get(auth[i][2], "")
                x.update(role_cols(e["run"], auth[i][0] or "swe_agent", x["context_tokens_at_call"] if x["context_tokens_at_call"] != "" else None))
                t0 = t0_by_task.get((e["run"], t))
                x.update(state_at(e["run"], t0 + el) if t0 else state_at("", 0))
                x.update({"author": auth[i][0], "author_link": auth[i][1], "tool_calls_in_reply": cpr,
                          "issued": "" if cpr == "" else "alone" if cpr == 1 else "with others",
                          "role": K.SETUP.get(auth[i][0], run_setup) if run_setup == "race" or auth[i][0] else run_setup,
                          "setup": run_setup, "agent_version": R[e["run"]].get("agent", ""), "tool_group": K.TOOL_GROUP.get(x["tool"], "other"),
                          "cmd_class": K.cmd_class(str(a.get("command", ""))) if x["tool"] == "run_command" else "",
                          "status_code": code, "error_code": K.error_code(code, x["tool"], s.get("error_message")),
                          "size_bin": K.size_bin(x["args_chars"]), "ctx_bin": K.ctx_bin(x["context_tokens_at_call"]),
                          "pos_bin": K.pos_bin(x["session_share"])})
            seq = tools[len(tools) - len(ss):]
            for i, x in enumerate(seq):
                p_ = seq[i - 1] if i else None
                x["retry"] = ("first try" if not p_ or p_["status_code"] == "OK" else
                              "after same failure" if (p_["tool"], p_["status_code"]) == (x["tool"], x["status_code"]) else "after a failure")
                if x["status_code"] in ("OK", "NONE"):
                    x["recovery_calls"], x["recovery"] = "", ""
                else:
                    nxt = next((j - i for j in range(i + 1, len(seq)) if seq[j]["status_code"] == "OK"), None)
                    x["recovery_calls"] = nxt if nxt is not None else ""
                    x["recovery"] = "never" if nxt is None else "next call" if nxt == 1 else "2-3 calls" if nxt <= 3 else "4+ calls"
    OUT.mkdir(parents=True, exist_ok=True)
    summary = []
    for keyname in ("run", "setup", "model"):
        for k in sorted({x[keyname] for x in tools}):
            g = [x for x in tools if x[keyname] == k]
            rp = [r_ for r_ in replies if (r_["setup"] in ("race lane", "race worker") if (keyname, k) == ("setup", "race") else r_[keyname] == k)]
            row = {"by": keyname, "value": k, "tool_calls": len(g), "replies": len(rp), "tasks": len({(x["run"], x["task"]) for x in g})}
            for sc in ("OK", "CMD_FAIL", "READ_FAIL", "EDIT_MISS", "WRITE_REFUSED", "ARG_REJECT", "ARG_INVALID", "BUDGET", "TIMEOUT", "NONE"):
                row[sc] = sum(x["status_code"] == sc for x in g)
            for rc in ("CALL", "RAW_CALL", "MARKERS", "LOOP", "CUT_AT_LIMIT", "NO_CALL"):
                row[rc] = sum(r_["reply_code"] == rc for r_ in rp)
            fails = [x for x in g if x["recovery"]]
            for rv in ("next call", "2-3 calls", "4+ calls", "never"):
                row["recovered " + rv] = sum(x["recovery"] == rv for x in fails)
            summary.append(row)
    for name, rows in (("reply_events.csv", replies), ("tool_events.csv", tools), ("call_summary.csv", summary)):
        with (OUT / name).open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
        print(f"{OUT / name}: {len(rows)} rows")
    names = ["reply_events.csv", "tool_events.csv", "call_summary.csv"]
    X.compare(names)
    if "--publish" in sys.argv:
        X.publish(names)


if __name__ == "__main__":
    main()
