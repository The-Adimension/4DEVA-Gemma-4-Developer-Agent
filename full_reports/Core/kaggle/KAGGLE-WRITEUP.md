# 4DEVA & Core · Part 1: Into the logs: erratic paths towards harness experimentation with Gemma and open models

For Data-Evaluative Artifacts (4DEVA) @ Google DeepMind · The Gemma 4 Developer Agent Competition on Kaggle

*Same score, different behaviour: what our Gemma 4 agent's changes actually did.*

![Overview: concept, implementation and outcome of the Core report](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/full_reports/Core/kaggle/00_overview.png)

## In short

- **Our final submission** (v4, 11th of 7,142 on the [private leaderboard](https://www.kaggle.com/competitions/gemma-4-developer-agent/leaderboard), score 0.20) is the public [Budget-Fit](https://www.kaggle.com/code/verracodeguacas/gemma-4-agent-budget-fit-single-agent) agent by W. E. Henao with a smaller thinking budget, a smaller output limit and two prompt rules changed. It also drops the unused `get_code_subgraph` tool, as our control does, so against the public notebook it has five changes. We reran both, unchanged, three times each under identical, version-pinned conditions.
- **The score does not differ.** Budget-Fit solved 23, 22 and 20 of 34 tasks; v4 solved 24, 22 and 24 (sign test over tasks, p = 0.79).
- **The changes leave clear marks.** v4 made no model call over 4,096 generated tokens in any run; Budget-Fit made 6-10 per run. In Budget-Fit, every task run that hit the time cap had a call over 3,000 generated tokens (13 of 13), against 10 of the 89 that finished.
- **The fallback rule fired on its trigger, but resends went on.** v4's here-document scripts edited a file 17 times, 16 of them after a rejected edit of that file. 41 of v4's 73 rejected edit and write calls were still sent again unchanged.
- **Identical reruns differ on 4 to 10 of 34 tasks.** A score gap of that size between single runs is run-to-run variation.

## 1 · The two agents

| Setting | Budget-Fit (control) | v4 (submissions 3 and 4) |
|---|---|---|
| thinking budget | 4,096 tokens | 2,048 tokens |
| output limit | 8,192 tokens | 6,144 tokens |
| rule on documentation examples | original | reworded |
| fallback rule for rejected edit calls | no | yes |
| time per task | 8 min | 8 min |
| tool calls per task | 28 calls | 28 calls |
| turns per task | 80 turns | 80 turns |
| `get_code_subgraph` available | no | no |

The control is Henao's Budget-Fit files with `get_code_subgraph` removed from the tool list; its prompt and other settings are unchanged ([notice](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/BUDGET-FIT-NOTICE.md)).

The two rules:
- Budget-Fit: "For documentation code tasks (e.g. FastAPI), edit executable code under `docs_src/`." v4: "If the issue is about runnable documentation examples, those example files are source code: edit them."
- v4 only: if `edit_file` or `write_file` is rejected because its arguments were garbled, make the change with `run_command` and a short Python script passed through a here-document.

v4's prompt is 89% Budget-Fit's text, and Budget-Fit's prompt is itself built on the hosts' sample submission (in the [competition data](https://www.kaggle.com/competitions/gemma-4-developer-agent/data)). Both agents stay within the competition's [model, budget and harness rules](https://www.kaggle.com/competitions/gemma-4-developer-agent/overview/model-selection-budget-and-harness-rules).

**What Budget-Fit changed in the hosts' sample.** It raised the per-task budget from 1 minute, 10 tool calls and 50 turns to 8 minutes, 28 calls and 80 turns; halved the output limit to 8,192; removed the analyzer sub-agent; told the agent to search with `git grep` instead of the graph tools, which it says "usually return nothing"; and added a budget section, including "by your 12th tool call you must have edited a source file". In our three Budget-Fit runs the agent made 0 graph-tool calls and 117 `git grep` calls, and followed the call-12 rule in 15, 19 and 14 of 34 tasks.

## 2 · Why this study

The same v4 file was scored twice on Kaggle: 0.13 and 0.20 on the private board. Locally, v4 solved one task more than Budget-Fit in a single run each, while identical reruns of one notebook differ on 4 to 10 of 34 tasks across all eight rerun pairs we have:

![C02 · Identical reruns of one notebook differ on 4 to 10 of 34 tasks](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/full_reports/Core/kaggle/plain/c02_rerun_noise.png)

**C02 · Identical reruns of one notebook differ on 4 to 10 of 34 tasks.** Each row: two runs of one byte-identical notebook on the same 34 tasks; exact two-sided sign test per pair. Largest: Budget-Fit, runs 29 and 31. October runs used Linux kernel 6.18.48, December runs 6.18.55 (run manifests).

*Data: our run records (tables not published) · Kaggle notebooks [gemma4-deva-l3-s34-bfng](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-bfng), [gemma4-deva-l3-s34-v4](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4), [gemma4-deva-l3-s34-v4ctl](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4ctl) and [gemma4-deva-l3-s34-race52](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-race52) · CC BY 4.0*

Single-run scores of coding agents are known to vary this much ([Bjarnason et al., 2026](https://arxiv.org/abs/2602.07150); for this competition, [discussion 765079](https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/765079)). But the first pair of runs showed clear differences exactly where v4's changes act: 8 calls over 4,096 tokens against 0, 6 tasks at the 8-minute cap against 2, and 36 python here-document scripts against 0. Each change answered an earlier observation: with thinking on, 8 of 10 tasks hit our 5-minute cap in run 14 ([`gemma4-deva-l2t`](https://www.kaggle.com/code/habanwer/gemma4-deva-l2t)); and Gemma 4 sends edit calls whose arguments the harness rejects ([discussion 756051](https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/756051)).

**The runs behind v4's changes.** Our v3 (run 18, thinking budget 2,048) and Budget-Fit (run 19, 4,096) ran side by side on 2026-10-10, on the same 34 tasks:

![C10 · The two runs whose differences shaped v4's edits](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/full_reports/Core/kaggle/plain/c10_runs_behind_v4.png)

**C10 · The two runs whose differences shaped v4's edits.** Run 18 (our v3, thinking 2,048, 5-minute cap) and run 19 (Budget-Fit, thinking 4,096, 8-minute cap) ran side by side on 2026-10-10. One run each, different prompts and limits: descriptive only, which is why 4DEVA-Core reran both agents three times.

*Data: our run records (tables not published) · Kaggle notebooks [gemma4-deva-l3-s34-v3](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v3) and [gemma4-deva-l3-s34-bfng](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-bfng), version 1 · CC BY 4.0*

| Measure | Run 18 (v3) | Run 19 (Budget-Fit) |
|---|---|---|
| thinking budget | 2,048 tokens | 4,096 tokens |
| output limit | 4,096 tokens | 8,192 tokens |
| time per task | 5 min | 8 min |
| tool calls per task | 40 calls | 28 calls |
| turns per task | 60 turns | 80 turns |
| model calls over 3,000 generated tokens | 1 call | 15 calls |
| model calls over 4,096 generated tokens | 0 calls | 8 calls |
| stopped at the time cap | 14 of 34 tasks | 6 of 34 tasks |
| calls rejected for invalid arguments | 38 calls | 17 calls |
| failed edit calls | 55 calls | 27 calls |

The thinking budget and the fallback rule rest on these measurements and on rejected edit calls in earlier runs. The output limit follows from the thinking budget and the 32,768-token context, not from a measured failure. The reworded documentation rule has no measured basis in our runs: no task in this set touches documentation files. Because runs 18 and 19 also differ in prompt, time cap, output limit and call limits, they could not separate the changes; the reruns below do.

## 3 · Design

- Two public notebooks, rerun byte for byte unchanged as versions 2 and 3: [`gemma4-deva-l3-s34-bfng`](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-bfng) (Budget-Fit) and [`gemma4-deva-l3-s34-v4`](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4) (v4). Three runs each.
- Fixed in every run: the same 34 tasks (fastapi and rich) from the competition data, [`gemma-4-31b-it-qat-w4a16-ct` version 2](https://www.kaggle.com/models/google/gemma-4/other/gemma-4-31b-it-qat-w4a16-ct/2), 4x L4, the same Docker image, the same harness packages from the [competition wheelhouse](https://www.kaggle.com/datasets/metric/gemma-4-developer-agent-wheelhouse) (swegemma 0.2.11, adk-submission 0.2.13, vLLM 0.19.1), server settings and temperature 0.2.
- Version 1 of the two notebooks ran on 10 and 11 October 2026. Versions 2 ran side by side on 7-8 December 2026; versions 3 started after versions 2 had finished and been downloaded. The host's Linux kernel, outside the Docker image, was 6.18.48 in version 1 and 6.18.55 in versions 2 and 3.
- Six hypotheses and five exploratory questions were written down before the new results were seen. Tests are exact two-sided sign tests over tasks, because the three runs of one task are not independent.

## 4 · Results

Predictions, fixed before the new runs:
- **H1:** v4 never generates over 4,096 tokens in a call; Budget-Fit does in every run.
- **H2:** fewer time-outs with v4, task by task.
- **H3:** in Budget-Fit, runs that time out have a call over 3,000 tokens more often than finished runs of the same task.
- **H4:** v4 uses the fallback in every run; Budget-Fit never does.
- **H5:** no score difference beyond ±2 tasks.
- **H6:** v4's task-level wins and losses in the first pair repeat in both new pairs.

| Hypothesis | Measure | Agent | Version 1 | Version 2 | Version 3 |
|---|---|---|---|---|---|
| H1 | calls over 4,096 tokens | Budget-Fit | 8 calls | 6 calls | 10 calls |
| H1 | calls over 4,096 tokens | v4 | 0 calls | 0 calls | 0 calls |
| H2 | stopped at the 8-minute cap | Budget-Fit | 6 of 34 tasks | 2 of 34 tasks | 5 of 34 tasks |
| H2 | stopped at the 8-minute cap | v4 | 2 of 34 tasks | 2 of 34 tasks | 2 of 34 tasks |
| H4 | python here-document scripts | Budget-Fit | 0 scripts | 0 scripts | 0 scripts |
| H4 | python here-document scripts | v4 | 36 scripts | 66 scripts | 56 scripts |
| H5 | solved | Budget-Fit | 23 of 34 tasks | 22 of 34 tasks | 20 of 34 tasks |
| H5 | solved | v4 | 24 of 34 tasks | 22 of 34 tasks | 24 of 34 tasks |

| Hypothesis | Sign test p | Verdict |
|---|---|---|
| H1 | — | holds |
| H2 | 0.070 | not significant |
| H3 | 0.031 | holds |
| H4 | — | holds |
| H5 | 0.79 | no difference |
| H6 | — | did not hold |

**H5 · the score.** Over tasks, v4 solved more often on 8 tasks and Budget-Fit on 6; 20 tasks were equal.

![C01 · The score does not differ between Budget-Fit and v4](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/full_reports/Core/kaggle/plain/c01_score_task_matrix.png)

**C01 · The score does not differ between Budget-Fit and v4.** 34 tasks × 3 unchanged runs per agent. Tasks with more solved runs: v4 8, Budget-Fit 6, equal 20. Exact two-sided sign test over tasks: p = 0.79 (H5, pre-registered).

*Data: our run records (tables not published) · Kaggle notebooks [gemma4-deva-l3-s34-bfng](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-bfng) and [gemma4-deva-l3-s34-v4](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4), versions 1–3 · CC BY 4.0*

**H1 · long calls.** Halving the thinking budget removed every call over 4,096 tokens, in all three v4 runs.

![C03 · Halving the thinking budget removed every call over 4,096 tokens (H1)](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/full_reports/Core/kaggle/plain/c03_tokens_per_call.png)

**C03 · Halving the thinking budget removed every call over 4,096 tokens (H1).** Thinking budget 4,096 (Budget-Fit) vs 2,048 (v4); output limit 8,192 vs 6,144. Every model call of six runs. Prediction fixed before the reruns: 0 calls over 4,096 in every v4 run, at least 1 in every Budget-Fit run. Held in all 6.

*Data: our run records (tables not published) · Kaggle notebooks [gemma4-deva-l3-s34-bfng](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-bfng) and [gemma4-deva-l3-s34-v4](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4), versions 1–3 · CC BY 4.0*

**H2 · time caps.** Capped task runs: 13 of 102 with Budget-Fit, 6 of 102 with v4. Only 8 tasks differ between the agents; the difference is not significant.

![C04 · Fewer tasks ran out of time with v4, but not significantly (H2)](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/full_reports/Core/kaggle/plain/c04_time_caps_by_task.png)

**C04 · Fewer tasks ran out of time with v4, but not significantly (H2).** Only the 8 tasks whose number of capped runs differs between the agents. More capped runs: Budget-Fit 7 tasks, v4 1. Exact two-sided sign test over tasks: p = 0.070 (pre-registered; not significant at 0.05).

*Data: our run records (tables not published) · Kaggle notebooks [gemma4-deva-l3-s34-bfng](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-bfng) and [gemma4-deva-l3-s34-v4](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4), versions 1–3 · CC BY 4.0*

**H3 · long calls and time-outs.** All 13 Budget-Fit task runs that hit the cap had a call over 3,000 tokens, against 10 of the 89 that finished.

![C05 · In Budget-Fit, runs that hit the time cap carry the long calls (H3)](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/full_reports/Core/kaggle/plain/c05_long_calls_and_time_caps.png)

**C05 · In Budget-Fit, runs that hit the time cap carry the long calls (H3).** Within each task, the share of runs with a call over 3,000 tokens: higher in capped runs for 6 tasks, lower for 0, equal for 4. Exact two-sided sign test over tasks: p = 0.031 (pre-registered). Right: the first such task in alphabetical order.

*Data: our run records (tables not published) · Budget-Fit runs 19, 29 and 31 ([gemma4-deva-l3-s34-bfng](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-bfng)) · CC BY 4.0*

**H4 · the fallback rule.** H4 counted python here-documents sent through `run_command`, and it holds: v4 sent them in every run, Budget-Fit never. The count shows the command's form, not the rule at work. Only 17 of the 158 scripts changed a file; the other 141 ran or tested code. 16 of the 17 came after a rejected edit of the same file, so the rule fired on its trigger. Five of the 17 edited a test file, which the prompt forbids.

The rule also says not to resend a rejected call unchanged. 41 of v4's 73 rejected edit and write calls were sent again unchanged as the very next call. Budget-Fit, which has no such rule, resent 54 of 83.

The breakage itself was public before our analysis. Pilkwang Kim [described it on 23 October](https://pilkwangkim.github.io/posts/Gemma-4-Developer-Agent-Part-2-Measuring-an-Agent-While-Its-Evaluator-Moved/): an `edit_file` call fails when a backtick closes `new_string`, and `old_string` is absorbed into it. joe_qrq [reported on 5 November](https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/756051) that `old_string` is swallowed into `new_string` after a stray backtick and that the same call repeats. [vLLM issue 71392](https://github.com/vllm-project/vllm/issues/71392) (2 December) reports a backtick closer swallowing the next argument with the same model on vLLM 0.19.1. Kai (hank0123) [traced it on 3 December](https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/764648) to backticks around argument values and the server's tool-call parser, and tested a one-line prompt rule. Jason Krijgsman (jasonkrijgsman) [reported the same day](https://www.kaggle.com/competitions/gemma-4-developer-agent/writeups/26000-graded-attempts-how-gemma-4-fails-and-a-l) that Gemma closes `new_string` with a backtick or a plain quote. What is ours here is the test of a different rule and the counts from our runs.

![C06 · v4's fallback fired on its trigger, but did not stop identical resends](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/full_reports/Core/kaggle/plain/c06_what_the_fallback_did.png)

**C06 · v4's fallback fired on its trigger, but did not stop identical resends.** 158 here-document scripts in v4's three runs; 17 edited a file, 16 of them after a rejected edit of that file. Descriptive counts, not a test. The rule tells the model not to resend a rejected call unchanged.

*Data: [`fallback_numbers.csv`](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/full_reports/Core/analysis/fallback_numbers.csv) (from the Flagship [`edit_calls.py`](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/full_reports/Flagship/analysis/edit_calls.py)) · Kaggle notebooks [gemma4-deva-l3-s34-bfng](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-bfng) and [gemma4-deva-l3-s34-v4](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4), versions 1–3 · CC BY 4.0*

| Measure | v4 run 20 | v4 run 30 | v4 run 32 |
|---|---|---|---|
| python here-document scripts | 36 scripts | 66 scripts | 56 scripts |
| scripts that wrote no file | 33 scripts | 61 scripts | 47 scripts |
| scripts that edited a file after a rejected edit of it | 2 scripts | 5 scripts | 9 scripts |
| scripts that edited a file with no rejected edit before | 1 script | 0 scripts | 0 scripts |
| edit or write calls rejected | 8 calls | 31 calls | 34 calls |
| rejected calls resent unchanged | 3 calls | 21 calls | 17 calls |

Counts: [`analysis/fallback_numbers.csv`](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/full_reports/Core/analysis/fallback_numbers.csv). How an edit call is rejected, and what goes with it, is in the [flagship, section 3](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/full_reports/Flagship/WRITEUP.md#3--an-edit-aimed-at-a-measured-failure).

**H6 · task-level wins.** Five tasks were picked before the new runs: those where Budget-Fit's run 19 disagreed with at least two of the three v4-bundle runs then available (run 20, and runs 23 and 27, which used other server settings). None kept its direction in both new pairs.

![C08 · The task-level wins seen in the first pair did not repeat (H6)](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/full_reports/Core/kaggle/plain/c08_task_wins.png)

**C08 · The task-level wins seen in the first pair did not repeat (H6).** Five tasks picked before the new runs, where run 19 disagreed with at least two of runs 20, 23 and 27. Prediction fixed in advance: each keeps its direction in both new pairs. Result: none of the 5 did.

*Data: our run records (tables not published) · Kaggle notebooks [gemma4-deva-l3-s34-bfng](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-bfng) and [gemma4-deva-l3-s34-v4](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4), versions 1–3 · CC BY 4.0*

Exploratory results:
- **Hard core (E1):** 4 tasks fail in all six runs, each on the same tests in every run that has a test result (one run of `rich_4075` hit the time cap with no patch and was not tested).
- **Early edit (E2):** task runs with a source edit by tool call 12 were solved 44 of 48 (Budget-Fit) and 40 of 45 (v4), against 21 of 54 and 30 of 57 without one. This is observational: an early edit may mark an easier task rather than cause the solve.
- **Kinds of failure (E3):** Budget-Fit's failed task runs include more time-outs (13 against 6) and more patches with no test passing (6 against 1); v4's include more empty patches (11 against 7).
- **Off-target (E5):** tool calls per task barely change (median difference per pair −1, 0 and 0 calls), and v4's first edit of any file comes 8, 7 and 2 seconds earlier at the median; only the first pair's difference is significant (p = 0.043).

![C09 · Task runs with a source edit by call 12 were solved more often (E2)](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/full_reports/Core/kaggle/plain/c09_early_edit.png)

**C09 · Task runs with a source edit by call 12 were solved more often (E2).** Both prompts ask for a source edit by the 12th tool call. Left: when the first edit came. Right: solved share with and without it. Exploratory and observational: an early edit may mark an easier task rather than cause the solve.

*Data: our run records (tables not published) · Kaggle notebooks [gemma4-deva-l3-s34-bfng](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-bfng) and [gemma4-deva-l3-s34-v4](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4), versions 1–3 · CC BY 4.0*

## 5 · What is new, and what is not

Known before: long reasoning hurts coding agents ([Cuadron et al., 2025](https://arxiv.org/abs/2502.08235)), and single runs are noisy (above). What this adds, for Gemma 4 31B on this competition's harness:
1. Under a fixed time limit, its long model calls (over 3,000 generated tokens) go with the time-outs, and v4's lower thinking budget and output limit remove the calls over 4,096 tokens.
2. A conditional prompt rule ("if an edit call is rejected, use `run_command`") fired on its trigger: 16 of the 17 file edits it produced followed a rejected edit of the same file. The same rule's "do not resend" did not hold: 41 of 73 rejected calls were resent unchanged.
3. An account of our own scored submission: its changes did what they target, and its score did not move beyond noise.

## Links across 4DEVA

- [Part 2 · Model](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/full_reports/Model/WRITEUP.md): the same v4 bundle on Gemma 4 12B, and how each model size fails at the tool call.
- [Part 3 · RACE](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/full_reports/RACE/WRITEUP.md) (Rapid Agentic Coding Engine): three 31B engineers on one server, built from v4, and the scored submissions behind the gold medal.
- Notebooks of the two agents: [Budget-Fit runs 19, 29, 31](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-bfng) · [v4 runs 20, 30, 32](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4).

## Limits

- 34 tasks from two repositories, run in the notebook sandbox, not on Kaggle's scorer.
- Three runs per agent show whether a difference repeats; identical reruns of one notebook differ on 4 to 10 of 34 tasks.
- The thinking budget and the output limit changed together, so H1-H3 test them together.

## Notebooks

All public on Kaggle. Each page shows the latest version; earlier versions are in its version history, and `kaggle kernels output habanwer/<notebook>/<version>` downloads a version's output (Kaggle CLI 2.2.5 or later; older versions return the latest output).

- [gemma4-deva-l3-s34-bfng](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-bfng): Budget-Fit, versions 1, 2 and 3 = runs 19, 29 and 31.
- [gemma4-deva-l3-s34-v4](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4): v4, versions 1, 2 and 3 = runs 20, 30 and 32.
- [gemma4-deva-l3-s34-v3](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v3): v3, version 1 = run 18.
- [gemma4-deva-l2t](https://www.kaggle.com/code/habanwer/gemma4-deva-l2t): v2.1 with thinking on, version 1 = run 14.
- [gemma4-deva-l3-s34-v4ctl](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4ctl): v4 with GPU memory share 0.9 and compaction every 15 turns, versions 1 and 2 = runs 23 and 27 (rerun pair in C02).
- [gemma4-deva-l3-s34-race52](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-race52): race v5.2, versions 1 and 2 = runs 25 and 28 (rerun pair in C02).

## Citations, licences and disclaimer

### How to cite

Anwer S. *4DEVA & Core · Part 1: Into the logs: erratic paths towards harness experimentation with Gemma and open models.* Data-Evaluative Artifacts (4DEVA), The Adimension; 2026. <https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent>

### References

Competition and model

1. Markowitz E, Perozzi B, Rózemberczki B, et al. *Google - The Gemma 4 Developer Agent Competition*. Kaggle; 2026. Host: Google DeepMind; sponsor: Google LLC. <https://www.kaggle.com/competitions/gemma-4-developer-agent>
2. Competition data (task repositories, hosts' sample submission). <https://www.kaggle.com/competitions/gemma-4-developer-agent/data>
3. Competition Overview: *Model Selection, Budget, and Harness Rules*. <https://www.kaggle.com/competitions/gemma-4-developer-agent/overview/model-selection-budget-and-harness-rules>
4. Official Competition Rules. <https://www.kaggle.com/competitions/gemma-4-developer-agent/rules>
5. Kaggle. Competition leaderboard. <https://www.kaggle.com/competitions/gemma-4-developer-agent/leaderboard> (read 2026-12-05)
6. Google. *Gemma 4*, `gemma-4-31b-it-qat-w4a16-ct`, version 2. Kaggle Models; Apache 2.0. <https://www.kaggle.com/models/google/gemma-4/other/gemma-4-31b-it-qat-w4a16-ct/2>
7. Kaggle (`metric`). *Gemma 4 Developer Agent Wheelhouse*. Kaggle Dataset; licence shown: Unknown. <https://www.kaggle.com/datasets/metric/gemma-4-developer-agent-wheelhouse>

Notebooks and code by others

8. Henao WE. *Gemma 4 Agent: Budget-Fit Single Agent*. Kaggle Notebook; 2026; Apache 2.0. The control, and the parent of v4. <https://www.kaggle.com/code/verracodeguacas/gemma-4-agent-budget-fit-single-agent>
9. Holbrook R. *Getting Started - Gemma 4 Developer Agent*. Kaggle Notebook; 2026; Apache 2.0. Our install cell follows its steps. <https://www.kaggle.com/code/ryanholbrook/getting-started-gemma-4-developer-agent>

Papers

10. Bjarnason BH, Silva A, Monperrus M. *On Randomness in Agentic Evals*. arXiv:2602.07150; 2026. <https://arxiv.org/abs/2602.07150>
11. Cuadron A, Li D, Ma W, et al. *The Danger of Overthinking: Examining the Reasoning-Action Dilemma in Agentic Tasks*. arXiv:2502.08235; 2025. <https://arxiv.org/abs/2502.08235>

Community reports cited

12. Discussion 765079 (run-to-run variation of one bundle). <https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/765079>
13. Earlier reports of `edit_file` losing `old_string`: Pilkwang Kim, blog post, 23 October 2026, <https://pilkwangkim.github.io/posts/Gemma-4-Developer-Agent-Part-2-Measuring-an-Agent-While-Its-Evaluator-Moved/>; joe_qrq, Kaggle discussion 756051, <https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/756051>; vLLM issue 71392, 2 December 2026, <https://github.com/vllm-project/vllm/issues/71392>; Kai (hank0123), Kaggle discussion 764648, <https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/764648>; Jason Krijgsman (jasonkrijgsman), Kaggle writeup, 3 December 2026, <https://www.kaggle.com/competitions/gemma-4-developer-agent/writeups/26000-graded-attempts-how-gemma-4-fails-and-a-l>.

Software (versions as run)

14. vLLM 0.19.1; Apache-2.0. <https://pypi.org/project/vllm/0.19.1/>
15. google-adk 1.36.1; Apache Software License. <https://pypi.org/project/google-adk/1.36.1/>
16. swegemma 0.2.11 and adk-submission 0.2.13: the hosts' harness, from the wheelhouse (reference 7).
17. Figures: matplotlib, NumPy, SciPy (Clopper-Pearson intervals). Sign tests: exact binomial, computed in `analysis/core_figures.py`.

Licences

18. Apache Software Foundation. *Apache License, Version 2.0*. <https://www.apache.org/licenses/LICENSE-2.0>
19. Creative Commons. *Attribution 4.0 International (CC BY 4.0)*. <https://creativecommons.org/licenses/by/4.0/>

### Our notebooks on Kaggle

All public (checked with `kaggle kernels pull -m` on 2026-12-09).

| Notebook | Version | Run | Agent | Hardware |
|---|---|---|---|---|
| [gemma4-deva-l3-s34-bfng](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-bfng) | 1 | run 19 | Budget-Fit | 4x L4 |
| [gemma4-deva-l3-s34-bfng](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-bfng) | 2 | run 29 | Budget-Fit | 4x L4 |
| [gemma4-deva-l3-s34-bfng](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-bfng) | 3 | run 31 | Budget-Fit | 4x L4 |
| [gemma4-deva-l3-s34-v4](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4) | 1 | run 20 | v4 | 4x L4 |
| [gemma4-deva-l3-s34-v4](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4) | 2 | run 30 | v4 | 4x L4 |
| [gemma4-deva-l3-s34-v4](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4) | 3 | run 32 | v4 | 4x L4 |
| [gemma4-deva-l3-s34-v3](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v3) | 1 | run 18 | v3 | 4x L4 |
| [gemma4-deva-l2t](https://www.kaggle.com/code/habanwer/gemma4-deva-l2t) | 1 | run 14 | v2.1 | 4x L4 |
| [gemma4-deva-l3-s34-v4ctl](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4ctl) | 1 | run 23 | v4 | 4x L4 |
| [gemma4-deva-l3-s34-v4ctl](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4ctl) | 2 | run 27 | v4 | 4x L4 |
| [gemma4-deva-l3-s34-race52](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-race52) | 1 | run 25 | race v5.2 | 4x L4 |
| [gemma4-deva-l3-s34-race52](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-race52) | 2 | run 28 | race v5.2 | 4x L4 |

Each run's notebook and outputs are in the version history of the notebooks above.

### Licences of this part

| Material | Licence |
|---|---|
| text, figures and tables | CC BY 4.0 |
| code (`analysis/*.py`) | Apache 2.0 |
| Gemma 4 weights (not included) | Apache 2.0 |
| Budget-Fit files inside the control and v4 | Apache 2.0 (W. E. Henao) |
| competition data (not included) | competition rules (reference 4) |

Copyright 2026 Shehab Anwer, The Adimension, for everything not listed as third-party material.

Licence texts and notices: [LICENSE](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/LICENSE) (Apache 2.0), [LICENSE-CC-BY-4.0.txt](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/LICENSE-CC-BY-4.0.txt), [NOTICE](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/NOTICE) and [BUDGET-FIT-NOTICE](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/BUDGET-FIT-NOTICE.md). The `kaggle/` folder of this part carries copies.

### Disclaimer

- 4DEVA is an independent entry to a Kaggle competition hosted by Google DeepMind and sponsored by Google LLC. It is not a Google, Google DeepMind or Kaggle publication.
- Task statements, repository code, test names and model replies are not in this repository. The public Kaggle notebooks hold the run outputs, in each notebook's version history.
- Results are measured on 34 tasks from two repositories, in the notebook sandbox. Tasks solved are the scorer's results in our notebook runs, not leaderboard scores.
- The concept, research questions, experiment design and agent designs are the author's, and the author directed and approved every run and submission. Claude Code (Anthropic) was used under the author's direction to write and change code for the runs and agents, and to extract, structure and check the data behind the reported analysis.

### Acknowledgements and full references

[ACKNOWLEDGEMENTS](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/ACKNOWLEDGEMENTS.md) · [REFERENCES](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/REFERENCES.md)
