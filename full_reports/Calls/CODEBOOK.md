# Code book: tool-call events

| Item | Value |
|---|---|
| Event tables | `reply_events.csv` (22,353 rows), `tool_events.csv` (21,874 rows), `call_summary.csv` (32 rows) |
| Context tables | `role_setup.csv` (85 rows), `server_states.csv` (13,779), `server_requests.csv` (64), `task_server.csv` (592), `task_patches.csv` (592) |
| Runs | 03, 06-14, 17-33 (27 runs) |
| Runs without step records; traces without steps | 01, 02, 04, 05, 15, 16 |
| Writers | `analysis/call_events.py`, `call_context.py` |
| Code rules | `analysis/call_codes.py` |
| Check | `analysis/calls_check.py` |
| Analysis | `analysis/` (scripts; rate tables `call_patterns.csv`, `failure_metadata.csv`, `call_context_rates.csv`, `pair_12b_31b.csv`) |
| Figures | `figures/` (K01-K09) |
| Content kept | labels, codes, counts, times |
| Content not kept | task statements, test names, file contents, command text, error text, model text, prompts, patch text, file paths, log text |

## Setup (`setup`)
| Code | Source |
|---|---|
| single agent | author `swe_agent` |
| coder + analyzer | author `swe_coder` or `code_analyzer` |
| race lane | author `lane_a`, `lane_b`, `lane_c` (reply_events) |
| race worker | author `worker_a`, `worker_b`, `worker_c` (reply_events) |
| race | run with lane or worker authors (tool_events `setup`) |

Tool calls get their author from the trace (`author`, `role`): each step record is linked to the unused trace tool call with the same tool and the same arguments (first 120 characters of each value, since step records keep shortened values); otherwise to the same tool at the nearest time. `author_link` records which: tool and arguments, or tool and time. All 40 time links had candidates of one author only.

## Tool-call status (`status_code`, tool_events)
| Code | Recorded outcome |
|---|---|
| OK | status ok |
| CMD_FAIL | error type CommandError |
| READ_FAIL | error type FileReadError |
| EDIT_MISS | error type FileEditError |
| WRITE_REFUSED | error type FileWriteError |
| ARG_REJECT | no status error, error message present |
| ARG_INVALID | error type ValueError |
| BUDGET | error type BudgetExceeded |
| TIMEOUT | error type TimeoutExceeded |
| NONE | no status error, no error message |

## Failure reason (`error_code`, tool_events)
| Status | Codes |
|---|---|
| ARG_REJECT | missing required argument; other rejection |
| ARG_INVALID | start line after end line; invalid value |
| READ_FAIL | arguments fused into path; path not found; other read failure |
| WRITE_REFUSED | path outside workspace; other write refusal |
| EDIT_MISS | old text not found; old and new text identical; other edit failure |
| BUDGET | tool budget exhausted |
| TIMEOUT | time limit |
| CMD_FAIL | tests failed; python `<built-in exception name>`; python other exception; git error; wrong command option; path not found; command not found; other command failure; non-zero exit, no message |

Python exception names are kept only when they are Python built-ins. Others are coded "python other exception".

## Shell command class (`cmd_class`, tool `run_command` only)
| Code | Leading words after `cd X &&`, `timeout N`, variable settings |
|---|---|
| python here-doc | `python`/`python3` with `<<` |
| run tests | `pytest`, `python -m pytest` |
| run python | `python`/`python3` |
| search | `grep`, `find`, `ls`, `rg` |
| view | `cat`, `head`, `tail`, `wc`, `nl`, `sed` without `-i` |
| edit by shell | `sed -i`; `cat`, `echo`, `printf` with `>`; `tee` |
| git | `git` |
| file system | `mkdir`, `rm`, `touch`, `cp`, `mv`, `pwd` |
| install or format | `pip`, `pre-commit`, `black`, `isort` |
| shell logic | `if` |
| print | `echo`, `printf` without `>` |
| call token in command | tool-call token text inside the command |
| cd only | `cd` alone |
| other | none of the above |

## Tool group (`tool_group`)
| Code | Tools |
|---|---|
| shell | run_command |
| read | read_file |
| edit | edit_file |
| write | write_file |
| submit | submit_patch |
| delegate | worker_a, worker_b, worker_c, code_analyzer |
| status | get_status |
| skill | run_skill_script, load_skill |
| code_graph | get_code_neighbors |

## Reply code (`reply_code`, reply_events)
| Code | Rule |
|---|---|
| CALL | parsed tool call |
| RAW_CALL | `<\|tool_call>` text in the visible reply, no parsed call |
| MARKERS | thought-channel markers in the visible reply |
| LOOP | 20 or more repeats of the loop string |
| CUT_AT_LIMIT | completion tokens at the output limit, not a loop |
| NO_CALL | no tool call |

`raw_call_separator`: character after `call` in a raw call: colon, space, comma, brace.

## Bins
| Column | Values |
|---|---|
| `ctx_bin` | <4k, 4-6k, 6-8k, 8-10k, 10-13k, 13-17k, 17-25k, 25k+ prompt tokens |
| `size_bin` | <100, 100-250, 250-500, 500+ argument characters |
| `pos_bin` | Q1-Q5: fifth of the task's calls |

## Sequence (tool_events)
| Column | Values |
|---|---|
| `retry` | first try (previous call OK or none); after a failure; after same failure (same tool, same status). The last value uses the current call's own result, so it cannot be used as a predictor of failure |
| `recovery_calls` | calls until the next OK in the task; empty for OK and NONE |
| `recovery` | next call; 2-3 calls; 4+ calls; never |

## Numeric columns
| Column | Unit |
|---|---|
| `prompt_tokens`, `context_tokens_at_call`, `completion_tokens`, `cached_tokens` | tokens |
| `thinking_chars`, `visible_chars`, `tool_args_chars`, `args_chars`, `observation_chars` | characters |
| `output_to_context` | completion tokens / prompt tokens |
| `tool_args_share_of_output` | argument characters / (thinking + visible + argument characters) |
| `elapsed_s`, `seconds_to_next_call`, `seconds_since_previous_tool` | seconds |
| `session_share`, `task_elapsed_share` | 0-1 |


## Setup per role (`role_setup.csv`; joined to every event)
| Column | Source |
|---|---|
| `context_window` | `--max-model-len` in `vllm_command.json` (32,768 in all 27 runs) |
| `temperature`, `top_p`, `output_limit` | `variant/configs/sampling.yaml` (single agent, coder + analyzer); `lane_sampling.yaml`, `worker_<x>_sampling.yaml` (race) |
| `tool_budget`, `turn_limit`, `time_limit_min` | `variant/eval_config.yaml` |
| `prompt_chars` | length of the role's prompt file (`system.md`, `analyzer.md`, `lane_<x>.md`, `worker_<x>.md`); text not kept |

Event columns from it: `temperature`, `output_limit`, `context_window`, `context_fill` (prompt tokens / context window), `headroom_tokens` (context window − prompt tokens − output limit). `reply_code` CUT_AT_LIMIT uses the author's own output limit.

## Server state (`server_states.csv`; joined to every event)
| Column | Source |
|---|---|
| `time_utc` | vLLM engine log line time (year from `times.json`) |
| `prompt_tok_s`, `gen_tok_s`, `running`, `waiting`, `kv_cache_pct`, `prefix_hit_pct` | the engine line |

Event columns `srv_running`, `srv_waiting`, `srv_kv_cache_pct`, `srv_gen_tok_s`, `srv_prefix_hit_pct`: the last engine line at or before the call (task `started_at` + `elapsed_s`), at most 15 s earlier; empty otherwise.

## Server requests (`server_requests.csv`)
Rows with `requests`: chat-completion requests per HTTP status per run. Rows without: one per non-200 request, `time_utc` = time of the nearest preceding timestamped log line.

## Per task (`task_server.csv`, `task_patches.csv`)
| Column | Source |
|---|---|
| `ended_stop`, `ended_length`, `ended_abort`, `ended_error`, `ended_repetition`, `preemptions` | vLLM counters in `task_metrics.jsonl` |
| `ttft_mean_s`, `latency_mean_s` | sum / count of the vLLM histograms |
| `server_counters` | 1 if the task has vLLM counters |
| `patch_files`, `test_files`, `hunks`, `lines_added`, `lines_removed` | counts from our `patch.diff`; test file = path with `test/`, `tests/`, `test_*`, `*_test.py`, `conftest.py` |

## Parallel calls
| Column | Values |
|---|---|
| `tool_calls_in_reply` | tool calls issued by the same model reply |
| `issued` (tool_events) | alone; with others |
