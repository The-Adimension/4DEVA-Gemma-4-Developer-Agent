# 4DEVA & Models · Part 2: For a developer agent, what matters more: the model size or the tool call?

For Data-Evaluative Artifacts (4DEVA) @ Google DeepMind · The Gemma 4 Developer Agent Competition on Kaggle

![Overview: concept, implementation and outcome of the Model report](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/full_reports/Model/kaggle/00_overview.png)

## The question

The same agent bundle ran on Gemma 4 31B and Gemma 4 12B. The same model ran with two bundles. Every tool call and model reply of these runs is coded. This part reports what changed the outcome, how each model size fails at the tool call, and what a parser or a setting repairs.

## In short

- **The model size moved the outcome.** With the same bundle on the same 19 tasks, 12B solved 6 and 31B solved 15, 15 and 16 in three runs.
- **The tool-call design moved 31B only within its rerun spread.** Budget-Fit solved 23, 22 and 20 of 34 tasks; v4 solved 24, 22 and 24.
- **Each size fails at the tool call in its own way.** 31B slips on the format (one character after `call`), which a parser change recovers. 12B runs long, loops, misses its edits and fails its commands; no parser change recovered one of its replies.
- **One setting repaired 12B in replay:** the model card's sampling removed its runaway replies without losing valid calls. It is not tested on full tasks.
- **Every competition submission ran 31B.** The submission on the team's private-leaderboard row is 31B with v4.

## What was compared

| Run | Model | Bundle | Tasks run | Kaggle notebook | Version |
|---|---|---|---|---|---|
| 19 | 31B | Budget-Fit | 34 tasks | [`gemma4-deva-l3-s34-bfng`](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-bfng) | 1 |
| 29 | 31B | Budget-Fit | 34 tasks | [`gemma4-deva-l3-s34-bfng`](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-bfng) | 2 |
| 31 | 31B | Budget-Fit | 34 tasks | [`gemma4-deva-l3-s34-bfng`](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-bfng) | 3 |
| 20 | 31B | v4 | 34 tasks | [`gemma4-deva-l3-s34-v4`](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4) | 1 |
| 30 | 31B | v4 | 34 tasks | [`gemma4-deva-l3-s34-v4`](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4) | 2 |
| 32 | 31B | v4 | 34 tasks | [`gemma4-deva-l3-s34-v4`](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4) | 3 |
| 21 | 12B | v4 | 19 tasks | [`gemma4-deva-l3-s34-v4-12b`](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4-12b) | 1 |

Held equal in all seven runs: task set S34, harness swegemma 0.2.11, vLLM 0.19.1, 4x L4, GPU memory share 0.8, compaction every 5 turns, temperature 0.2, top_p 0.95, 8 tools, budget 28 tool calls and 8 minutes per task.

| Setting | Budget-Fit | v4 | v4 for 12B |
|---|---|---|---|
| output limit | 8,192 tokens | 6,144 tokens | 6,144 tokens |
| thinking budget | 4,096 tokens | 2,048 tokens | 2,048 tokens |
| system prompt | system.v6 | system.v7 | system.v7 |
| model in `agent.yaml` | 31B | 31B | 12B |

v4 for 12B has the same prompt and sampling files as v4, byte for byte. The Budget-Fit control removes `get_code_subgraph` from W. E. Henao's files. Run 21 reached 19 of the 34 tasks; the model-size comparison uses those 19 tasks in all four v4 runs. Models: `gemma-4-31b-it-qat-w4a16-ct` and `gemma-4-12b-it-qat-w4a16-ct`, version 2 on Kaggle Models.

## 0 · Four sizes on the competition stack

The competition allows four base models: Gemma 4 31B, 12B, E4B and E2B (Model Selection, Budget, and Harness Rules). It also offers a $10,000 bonus prize for the highest-ranking submission that uses E2B or E4B (Prizes), tracked in R. Holbrook's [Small Model Leaderboard notebook](https://www.kaggle.com/code/ryanholbrook/gemma-4-developer-agent-small-model-leaderboard).

![M05 · Four Gemma 4 sizes on the competition stack](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/full_reports/Model/kaggle/plain/m05_four_sizes_one_stack.png)

**M05 · Four Gemma 4 sizes on the competition stack.** Notebook gemma4-deva-s2-playground-check (CPU, internet off): three agent bundles each build against all four sizes in the hosts' wheelhouse; 12B alone needs an architecture override in vLLM 0.19.1. On a toy one-line fix, E2B, E4B and 12B each returned a valid tool call.

*Data: notebook [gemma4-deva-s2-playground-check](https://www.kaggle.com/code/habanwer/gemma4-deva-s2-playground-check) (CPU, internet off) · CC BY 4.0*

| Measure | 31B | 12B | E4B | E2B |
|---|---|---|---|---|
| weights on disk | 23.3 GB | 10.3 GB | 11.5 GB | 8.3 GB |
| extra vLLM server argument | no | yes | no | no |
| bundles built, of 3 | 3 bundles | 3 bundles | 3 bundles | 3 bundles |
| CPU: memory after load | not run | 7.75 GB | 6.49 GB | 3.16 GB |
| CPU: time to one 17-token reply | not run | 3,636 s | 1,277 s | 582 s |
| CPU: valid tool call on the toy task | not run | yes | yes | yes |

The three bundles are the hosts' sample (Original Harness), Budget-Fit and 4DEVA (v4). The extra argument for 12B is `--hf-overrides` with architecture `Gemma4ForCausalLM`; vLLM 0.19.1 does not list 12B's own architecture, `Gemma4UnifiedForConditionalGeneration`. Source: notebook [`gemma4-deva-s2-playground-check`](https://www.kaggle.com/code/habanwer/gemma4-deva-s2-playground-check) (CPU, internet off). Only 31B and 12B ran on competition tasks.

## 1 · The model size moved the outcome

![M01 · Same agent design, two model sizes](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/full_reports/Model/kaggle/plain/m01_same_design_two_sizes.png)

**M01 · Same agent design, two model sizes.** Bundle v4, task set S34, temperature 0.2, output limit 6,144, budget 28 calls / 8 min; the 19 tasks run 21 reached before it stopped. 12B solved 6, each 31B run 15-16. 12B generated about twice the tokens per wall-clock second (62 against 32), yet its tasks took longer: it wrote 2.6x the tokens per request.

*Data: our run records (tables not published) · runs 20, 30, 32 ([gemma4-deva-l3-s34-v4](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4)) and 21 ([gemma4-deva-l3-s34-v4-12b](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4-12b)) · CC BY 4.0*

| Measure (19 tasks) | 31B run 20 | 31B run 30 | 31B run 32 | 12B run 21 |
|---|---|---|---|---|
| tasks solved | 15 tasks | 15 tasks | 16 tasks | 6 tasks |
| tasks ended at the time cap | 1 task | 1 task | 0 tasks | 6 tasks |
| tasks ended at the tool-call cap | 0 tasks | 0 tasks | 0 tasks | 6 tasks |
| median agent time per task | 198.5 s | 184.9 s | 206.0 s | 302.5 s |

| Measure (whole run) | 31B run 20 | 31B run 30 | 31B run 32 | 12B run 21 |
|---|---|---|---|---|
| tokens generated per request | 305 tokens | 286 tokens | 307 tokens | 798 tokens |
| generated tokens per wall-clock second | 32.2 tokens/s | 32.0 tokens/s | 32.1 tokens/s | 62.1 tokens/s |
| requests in flight, maximum | 1 request | 1 request | 1 request | 1 request |
| model calls over 4,096 generated tokens | 0 calls | 0 calls | 0 calls | 13 calls |
| most tokens generated in one call | 3,105 tokens | 2,204 tokens | 2,385 tokens | 6,144 tokens |

| Pair (19 tasks) | Solved only by 12B | Solved only by 31B | Exact sign test p |
|---|---|---|---|
| run 21 against run 20 | 1 task | 10 tasks | 0.0117 |
| run 21 against run 30 | 0 tasks | 9 tasks | 0.0039 |
| run 21 against run 32 | 1 task | 11 tasks | 0.0063 |

With one request in flight, like 31B, 12B generated about twice the tokens per wall-clock second and 2.6 times the tokens per request. Its median task took longer, and 12 of its 19 tasks ended at a cap. With the same 2,048-token thinking budget, 12B made 13 calls over 4,096 generated tokens and reached the 6,144-token output limit; 31B made none over 4,096.

## 2 · The agent design moved 31B within its rerun spread

![M02 · What moved the outcome: the model, more than our four edits](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/full_reports/Model/kaggle/plain/m02_size_against_design.png)

**M02 · What moved the outcome: the model, more than our four edits.** Left to right: 31B with the public Budget-Fit bundle, 31B with v4 (Budget-Fit plus two prompt edits, output limit 8,192 to 6,144, thinking budget 4,096 to 2,048), three runs each, same 34 tasks; then 12B with v4 (19 tasks). Dots: runs; line: mean. Edits moved 31B within its rerun spread. Tool calls failed: budget stops not counted.

*Data: our run records (tables not published) · runs 19, 29, 31 ([gemma4-deva-l3-s34-bfng](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-bfng)), 20, 30, 32 ([gemma4-deva-l3-s34-v4](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4)) and 21 ([gemma4-deva-l3-s34-v4-12b](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4-12b)) · CC BY 4.0*

| Run | Bundle | Model | Solved | Tool calls failed, budget stops not counted | Replies with markers, loop, cut or raw call text | Calls over 4,096 tokens |
|---|---|---|---|---|---|---|
| 19 | Budget-Fit | 31B | 23 of 34 | 101.2 per 1,000 | 0.0 per 1,000 | 8 calls |
| 29 | Budget-Fit | 31B | 22 of 34 | 85.3 per 1,000 | 2.4 per 1,000 | 6 calls |
| 31 | Budget-Fit | 31B | 20 of 34 | 159.3 per 1,000 | 0.0 per 1,000 | 10 calls |
| 20 | v4 | 31B | 24 of 34 | 79.8 per 1,000 | 1.3 per 1,000 | 0 calls |
| 30 | v4 | 31B | 22 of 34 | 110.5 per 1,000 | 0.0 per 1,000 | 0 calls |
| 32 | v4 | 31B | 24 of 34 | 115.5 per 1,000 | 1.3 per 1,000 | 0 calls |
| 21 | v4 | 12B | 6 of 19 | 124.2 per 1,000 | 86.0 per 1,000 | 13 calls |

Over tasks, Budget-Fit and v4 do not differ (sign test p = 0.79, [Part 1](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/full_reports/Core/WRITEUP.md)). The design changed the time spent: tasks ended at the 8-minute cap were 6, 2 and 5 of 34 with Budget-Fit and 2, 2 and 2 of 34 with v4 (Part 1, H2). One task shows the mechanism (notebook [`gemma4-deva-s2-runway`](https://www.kaggle.com/code/habanwer/gemma4-deva-s2-runway)): on `rich_3067`, Budget-Fit's longest call in run 31 was 4,213 tokens and the task ended at the time cap, unsolved; with v4 in run 32 the longest call was 2,101 tokens and the task was solved.

## 3 · Two sizes, two ways to fail at the tool call

![M04 · Two sizes, two ways to fail at the tool call](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/full_reports/Model/kaggle/plain/m04_two_ways_to_fail.png)

**M04 · Two sizes, two ways to fail at the tool call.** Left: replies recorded across our runs that vLLM's gemma4 parser did not turn into a call; all format slips are 31B's, and a one-character fix recovers most. Right: calls that reached the harness; 31B's arguments get rejected, 12B's edits miss their text and its commands fail.

*Data: our run records (tables not published) · left: runs 7–33; right: runs 20, 30, 32 ([gemma4-deva-l3-s34-v4](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4)) and 21 ([gemma4-deva-l3-s34-v4-12b](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4-12b)) · CC BY 4.0*

| Tool calls the harness ran or refused | 31B (v4, runs 20, 30, 32) | 12B (v4, run 21) |
|---|---|---|
| tool calls | 2,277 calls | 443 calls |
| arguments rejected | 32.1 per 1,000 | 0.0 per 1,000 |
| edit text not found | 2.6 per 1,000 | 27.1 per 1,000 |
| command failed | 55.8 per 1,000 | 94.8 per 1,000 |

| Recorded replies the server did not parse (runs 7-33 searched; the slips are in runs 18-33) | 31B | 12B |
|---|---|---|
| space instead of `:` after `call` | 36 replies | 0 replies |
| comma instead of `:` after `call` | 11 replies | 0 replies |
| tool name inside the braces | 3 replies | 0 replies |
| cut off before `<tool_call\|>` | 6 replies | 3 replies |
| `call:` and `<tool_call\|>` present, not parsed | 1 reply | 0 replies |
| parsed after setting the slipped character to `:` | 47 replies | 0 replies |

vLLM's gemma4 parser requires the literal `call:`. All four model sizes share one tokenizer, and their chat templates write past calls as `call:name{…}`. When the server returns no call, google-adk 1.36.1 treats the reply as the final answer and the turn ends. The competition harness then sends a continuation message, up to three in a row; for an unclosed `<|tool_call>` it says the reply reached the token limit, even when only the character after `call` was wrong. The per-call profile of the same four runs, with the spread of the three 31B runs as the band:

![K09 · 12B against 31B, everything else equal](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/full_reports/Model/kaggle/plain/k09_12b_against_31b.png)

**K09 · 12B against 31B, everything else equal.** Bundle v4, task set S34, temperature 0.2, output limit 6,144, tool budget 28. Band: spread of the three 31B runs (rerun noise). 12B reached 19 of 34 tasks (443 tool calls, 465 replies); each 31B run reached 34.

*Data: our run records (tables not published) · runs 20, 30, 32 ([gemma4-deva-l3-s34-v4](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4)) and 21 ([gemma4-deva-l3-s34-v4-12b](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4-12b)) · CC BY 4.0*

On `fastapi_14458`, one 12B call in run 21 repeated the empty thought channel `<|channel>thought\n<channel|>` until the 6,144-token limit; 12B still solved the task. 31B with v4 on the same task, in run 32, had a longest call of 2,262 tokens, no leaked markers, and solved it (notebook [`gemma4-deva-s2-runway`](https://www.kaggle.com/code/habanwer/gemma4-deva-s2-runway)).

## 4 · What a parser or a setting repairs

![M03 · Can the parser or the settings fix 12B?](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/full_reports/Model/kaggle/plain/m03_fix_attempts.png)

**M03 · Can the parser or the settings fix 12B?.** A: every recorded reply without a call, re-parsed by vLLM's gemma4 parser after three repairs: none became a call. B: recorded requests re-sent, 3 repeats: model-card sampling removed 12B's runaway replies with no fewer valid calls; 31B unchanged.

*Data: our run records (tables not published) · notebooks gemma4-deva-s2-replay-a, gemma4-deva-s2-replay-b and gemma4-deva-s2-replay-b-31b (private) · CC BY 4.0*

**Replay A** re-parsed every recorded reply of runs 21 and 32 (1,260 replies) after three parser repairs.

| Replay A: replies without a call | 12B run 21 | 31B run 32 |
|---|---|---|
| replies | 22 replies | 33 replies |
| at the output limit | 11 replies | 0 replies |
| recovered as recorded | 0 replies | 0 replies |
| recovered, markers removed | 0 replies | 0 replies |
| recovered, separator fixed | 0 replies | 0 replies |
| recovered, both repairs | 0 replies | 0 replies |

**Probe** (notebook `gemma4-deva-s2-probe-12b`, version 5) re-sent 27 of run 21's requests to 12B, 3 repeats each.

| Probe, 12B | P0 as run | P1 no thinking budget | P2 model-card sampling | P3 thinking off |
|---|---|---|---|---|
| first calls: replies with leaked markers | 36 of 57 | 39 of 57 | 35 of 57 | 0 of 57 |
| first calls: valid tool calls | 57 of 57 | 56 of 57 | 55 of 57 | 57 of 57 |
| failing calls: valid tool calls | 9 of 12 | 6 of 12 | 12 of 12 | 3 of 12 |
| failing calls: at the output limit | 3 of 12 | 6 of 12 | 0 of 12 | 9 of 12 |
| beats P0 by the rule fixed before the run | — | no | yes | no |

Thinking off removed the leaked markers on first calls and left 9 of 12 failing calls at the output limit.

**Replay B** re-sent the requests before the first compaction to both models, 3 repeats each.

| Replay B, 12B | S0 as run | S1 model-card sampling | S2 loop stop | S3 S1 and S2 |
|---|---|---|---|---|
| replies | 81 replies | 81 replies | 81 replies | 81 replies |
| loop or at the output limit | 2 replies | 0 replies | 0 replies | 0 replies |
| valid tool calls | 79 calls | 79 calls | 78 calls | 79 calls |
| replies with thought markers | 44 replies | 29 replies | 41 replies | 34 replies |
| beats S0 by the rule fixed before the run | — | yes | no | yes |

| Replay B, 31B | S0 as run | S1 model-card sampling | S2 loop stop | S3 S1 and S2 |
|---|---|---|---|---|
| replies | 57 replies | 57 replies | 57 replies | 57 replies |
| loop or at the output limit | 0 replies | 0 replies | 0 replies | 0 replies |
| valid tool calls | 57 calls | 57 calls | 57 calls | 57 calls |
| replies with thought markers | 0 replies | 0 replies | 0 replies | 0 replies |

| The 19 first calls (same input for both models), S0 | 12B | 31B |
|---|---|---|
| first calls with thought markers | 16 of 19 | 0 of 19 |
| first calls with markers in all 3 repeats | 11 of 19 | 0 of 19 |
| valid tool calls | 57 of 57 | 57 of 57 |

Model-card sampling is temperature 1.0, top_p 0.95, top_k 64. It is P2 in the probe and S1 in replay B.

## 5 · What reached the leaderboard

| Submission | Bundle | Model | Public score | Private score |
|---|---|---|---|---|
| 57087615 | v4 | 31B | 0.17 | 0.13 |
| 57182692 | v4 | 31B | 0.18 | 0.20 |

Both are the same zip (SHA-256 `c5cc6599…`). Submission 57182692 is the team's private-leaderboard row: 11th of 7,142, gold medal ([leaderboard](https://www.kaggle.com/competitions/gemma-4-developer-agent/leaderboard)). No submission ran 12B.

Other teams reported the same direction for 12B: under half the 31B's tasks solved and about three times the text per task (discussion [750974](https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/750974)); a best 12B score of 0.06 (discussion [764419](https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/764419)).

## Answer, from these runs

- **What moved the outcome?** The model size: 6 against 15-16 of 19 tasks with the same bundle. The bundle edits moved 31B between 20 and 24 of 34 tasks, inside the spread of its reruns.
- **Where does 31B lose tool calls?** At the format: rejected arguments and one-character slips after `call`, which a parser change recovers.
- **Where does 12B lose tool calls?** In generation: replies that run to the output limit or loop, edits that miss their text, failed commands. No parser change recovered one.
- **What repaired 12B in replay?** Model-card sampling: no runaway replies in the replayable set and no fewer valid calls. Thinking off did not: it moved the failing calls to the output limit.

## Links across 4DEVA

- [Part 1 · Core](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/full_reports/Core/WRITEUP.md): runs 19, 20 and 29-32 are the Budget-Fit and v4 arms of section 2; the v4 bundle is the submission of section 5.
- [Part 3 · RACE](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/full_reports/RACE/WRITEUP.md) (Rapid Agentic Coding Engine): three 31B engineers share one server. Two routes to more tokens per wall-clock second are measured: a smaller model (12B, one request in flight: 62.1 tokens/s, 6 of 19 tasks) and concurrent 31B requests (race runs 22, 25, 28 and 33: 70.2-73.4 tokens/s, 20-27 of 34 tasks) ([Part 3](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/full_reports/RACE/WRITEUP.md)).




## Limits

- One 12B run and no 12B rerun: 12B's own rerun spread is unknown.
- Run 21 reached 19 of 34 tasks: the size contrast covers 19 tasks.
- 10 of run 21's 11 replies at the output limit came after a compaction, whose summary the harness does not log; replay B could not re-send them.
- The probe and replay B re-sent first calls and calls before compaction only; their results hold for those requests.
- No full-task run with model-card sampling: its effect on tasks solved is not measured.
- E4B and E2B were checked on one toy task, on CPU only.

## Citations, licences and disclaimer

### How to cite

Anwer S. *4DEVA & Models · Part 2: For a developer agent, what matters more: the model size or the tool call?* Data-Evaluative Artifacts (4DEVA), The Adimension; 2026.

### References

Competition and models

1. Markowitz E, Perozzi B, Rózemberczki B, et al. *Google - The Gemma 4 Developer Agent Competition*. Kaggle; 2026. Host: Google DeepMind; sponsor: Google LLC. <https://www.kaggle.com/competitions/gemma-4-developer-agent>
2. Competition Overview: *Model Selection, Budget, and Harness Rules*. <https://www.kaggle.com/competitions/gemma-4-developer-agent/overview/model-selection-budget-and-harness-rules> (saved 2026-12-06)
3. Competition Overview: *Prizes*. <https://www.kaggle.com/competitions/gemma-4-developer-agent/overview/prizes> (saved 2026-12-06)
4. Official Competition Rules. <https://www.kaggle.com/competitions/gemma-4-developer-agent/rules> (saved 2026-12-06)
5. Kaggle. Competition leaderboard. <https://www.kaggle.com/competitions/gemma-4-developer-agent/leaderboard> (read 2026-12-05)
6. Google. *Gemma 4*, `gemma-4-31b-it-qat-w4a16-ct`, version 2. Kaggle Models; Apache 2.0. <https://www.kaggle.com/models/google/gemma-4/other/gemma-4-31b-it-qat-w4a16-ct/2>
7. Google. *Gemma 4*, `gemma-4-12b-it-qat-w4a16-ct`, version 2. Kaggle Models; Apache 2.0. <https://www.kaggle.com/models/google/gemma-4/other/gemma-4-12b-it-qat-w4a16-ct/2>
8. Google. *Gemma 4*, `gemma-4-e4b-it-qat-w4a16-ct` and `gemma-4-e2b-it-qat-w4a16-ct`, version 2. Kaggle Models; Apache 2.0. <https://www.kaggle.com/models/google/gemma-4>
9. Google. *Gemma 4 license* (Apache License, Version 2.0). <https://ai.google.dev/gemma/docs/gemma_4_license>
10. Kaggle (`metric`). *Gemma 4 Developer Agent Wheelhouse*. Kaggle Dataset; licence shown: Unknown. <https://www.kaggle.com/datasets/metric/gemma-4-developer-agent-wheelhouse>

Notebooks and code by others

11. Henao WE. *Gemma 4 Agent: Budget-Fit Single Agent*. Kaggle Notebook; 2026; Apache 2.0. Parent of v4; runs 19, 29 and 31. <https://www.kaggle.com/code/verracodeguacas/gemma-4-agent-budget-fit-single-agent>
12. Holbrook R. *Getting Started - Gemma 4 Developer Agent*. Kaggle Notebook; 2026; Apache 2.0. Our install cell follows its steps. <https://www.kaggle.com/code/ryanholbrook/getting-started-gemma-4-developer-agent>
13. Holbrook R. Small Model Leaderboard notebook. Kaggle Notebook; 2026. <https://www.kaggle.com/code/ryanholbrook/gemma-4-developer-agent-small-model-leaderboard>

Software (versions as run; licences from PyPI on 2026-12-09)

14. vLLM 0.19.1; Apache-2.0. <https://pypi.org/project/vllm/0.19.1/>
15. google-adk 1.36.1; Apache Software License. <https://pypi.org/project/google-adk/1.36.1/>
16. LiteLLM 1.82.4; MIT. <https://pypi.org/project/litellm/1.82.4/>
17. Transformers 5.13.1 (parse-trace notebook); Apache 2.0. <https://pypi.org/project/transformers/>
18. swegemma 0.2.11 and adk-submission 0.2.13: the hosts' harness, from the wheelhouse (reference 10); not on PyPI.
19. Figures: matplotlib (PSF-based licence), NumPy (BSD-3-Clause). Sign tests: exact binomial, computed in `analysis/models_figures.py`.

Community reports cited

20. dmitriigluzdov. Discussion 750974. <https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/750974>
21. yusuketogashi. Discussion 764419. <https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/764419>

Licences

22. Apache Software Foundation. *Apache License, Version 2.0*. <https://www.apache.org/licenses/LICENSE-2.0>
23. Creative Commons. *Attribution 4.0 International (CC BY 4.0)*. <https://creativecommons.org/licenses/by/4.0/>

### Our notebooks on Kaggle

Visibility as returned by `kaggle kernels pull -m` on 2026-12-09.

| Notebook | Version | Role | Hardware | Visibility |
|---|---|---|---|---|
| [gemma4-deva-l3-s34-bfng](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-bfng) | 1 | run 19 | 4x L4 | public |
| gemma4-deva-l3-s34-bfng | 2 | run 29 | 4x L4 | public |
| gemma4-deva-l3-s34-bfng | 3 | run 31 | 4x L4 | public |
| [gemma4-deva-l3-s34-v4](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4) | 1 | run 20 | 4x L4 | public |
| gemma4-deva-l3-s34-v4 | 2 | run 30 | 4x L4 | public |
| gemma4-deva-l3-s34-v4 | 3 | run 32 | 4x L4 | public |
| [gemma4-deva-l3-s34-v4-12b](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4-12b) | 1 | run 21 | 4x L4 | public |
| [gemma4-deva-s2-playground-check](https://www.kaggle.com/code/habanwer/gemma4-deva-s2-playground-check) | latest on 2026-12-08 | four sizes | CPU | public |
| [gemma4-deva-s2-runway](https://www.kaggle.com/code/habanwer/gemma4-deva-s2-runway) | latest on 2026-12-08 | task examples | CPU | public |
| gemma4-deva-s2-probe-12b | 5 | probe | 4x L4 | private |
| gemma4-deva-s2-parse-trace | 2 | parse trace | CPU | private |
| gemma4-deva-s2-replay-a | 1 | replay A | CPU | private |
| gemma4-deva-s2-replay-b | 1 | replay B 12B | 4x L4 | private |
| gemma4-deva-s2-replay-b-31b | 1 | replay B 31B | 4x L4 | private |

The probe, parse-trace and replay notebooks are private on Kaggle.

### Licences of this part

| Material | Licence |
|---|---|
| text, figures and tables | CC BY 4.0 |
| code (`analysis/models_figures.py`) | Apache 2.0 |
| Gemma 4 weights (not included) | Apache 2.0 |
| Budget-Fit files inside v4 | Apache 2.0 (W. E. Henao) |
| competition data (not included) | competition rules (reference 4) |

Copyright 2026 Shehab Anwer, The Adimension, for everything not listed as third-party material.

Licence texts and notices: [LICENSE](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/LICENSE) (Apache 2.0), [LICENSE-CC-BY-4.0.txt](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/LICENSE-CC-BY-4.0.txt), [NOTICE](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/NOTICE) and [BUDGET-FIT-NOTICE](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/BUDGET-FIT-NOTICE.md). The `kaggle/` folder of this part carries copies.

Linked notebooks are public. The private notebooks are named but not linked.

### Disclaimer

- 4DEVA is an independent entry to a Kaggle competition hosted by Google DeepMind and sponsored by Google LLC. It is not a Google, Google DeepMind or Kaggle publication.
- Task statements, repository code, test names and model replies are not in this repository. The public Kaggle notebooks hold the run outputs, in each notebook's version history.
- The tables hold run and task IDs, codes, counts, token counts, characters, times and server measures. `calls_check.py` checks that no cell holds free text.
- `prompt_tokens`, `context_fill`, `headroom_tokens` and `observation_chars` are lengths of content that includes competition text.
- Results are measured on task set S34 (34 tasks) and, for 12B, on 19 of them, in one 12B run.
- Tasks solved are the scorer's results in our notebook runs, not leaderboard scores. Leaderboard scores are in section 5 of the writeup.
- Code and data work was done with Claude Code (Anthropic) under the author's direction.

### Acknowledgements and full references

[ACKNOWLEDGEMENTS](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/ACKNOWLEDGEMENTS.md) · [REFERENCES](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/REFERENCES.md)
