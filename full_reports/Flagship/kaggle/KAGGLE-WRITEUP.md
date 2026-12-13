Beyond the scores: Lessons from 4 Data-Evaluative Artifacts.

 The Gemma 4 Developer Agent Competition. Google DeepMind - Hosted on Kaggle.

Overview:
- **The result:** 11th of 7,142 on the [private leaderboard](https://www.kaggle.com/competitions/gemma-4-developer-agent/leaderboard), score 0.20, gold medal. The agent is W. E. Henao's public [Budget-Fit](https://www.kaggle.com/code/verracodeguacas/gemma-4-agent-budget-fit-single-agent) with four edits of mine: the thinking budget, the output limit, a rule on documentation examples and a fallback rule for rejected edit calls. When local metrics stalled and compute queues grew, I built RACE, the Rapid Agentic Coding Engine, in parallel; its two submissions were scored after the 2 December deadline. I then collected the logs and outputs to look for findings of value to the community and to developers of open-weight foundation models.

![Timeline, 23 September to 13 December: each stage of the work with its dates and runs, and the competition deadlines](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/kaggle/0_timeline.png)

**Timeline, 23 September to 13 December 2026.** Each stage of the work with its dates and runs, and the competition's deadlines.

*Run dates: each run's first and last trace timestamps (UTC) · Deadlines: [competition page](https://www.kaggle.com/competitions/gemma-4-developer-agent) · CC BY 4.0*

The Artifacts:
- **The edits show in the logs.** v4 made no model call over 4,096 generated tokens in any of three runs; Budget-Fit made 6 to 10 per run.
- **The score does not show them.** Budget-Fit solved 23, 22 and 20 of 34 tasks; v4 solved 24, 22 and 24 (sign test over tasks, p = 0.79).
- **The fallback rule fired on its trigger.** v4's here-document scripts edited a file 17 times, 16 of them after a rejected edit of that file. It did not stop the model from resending rejected calls unchanged: 41 of 73.
- **Gemma 4's edit calls break in one specific way.** The model closes each string argument with a special token. When that token is missing, most often with a backtick in its place, the next parameter's name is swallowed as text and the call is rejected: 190 of 194 rejected edit and write calls show this. Others reported the same failure before me (section 3), and the replay can be rerun on Kaggle: [gemma4-deva-token-replay](https://www.kaggle.com/code/habanwer/gemma4-deva-token-replay).

- **The next question:** how Gemma 4 calls tools matters for what is built on it, especially for agentic workflows or specialised applications as in MedGemma 2.

![G01 · One gold medal, read through its logs](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/full_reports/Flagship/kaggle/plain/g01_at_a_glance.png)

**G01 · One gold medal, read through its logs.** Gemma 4 31B developer agent: a public base, four tested edits, three unchanged reruns of each.

*Data: Kaggle [leaderboard](https://www.kaggle.com/competitions/gemma-4-developer-agent/leaderboard); our run records (tables not published); [`edit_call_numbers.csv`](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/full_reports/Flagship/analysis/edit_call_numbers.csv) · CC BY 4.0*

![Final private leaderboard row: rank 11, Shehab Anwer, score 0.20, gold medal, 11th of 7142 teams](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/full_reports/Flagship/kaggle/kaggle_leaderboard_row.png)

**Final private leaderboard row.** Rank 11 of 7,142 teams, score 0.20, gold medal.

*Source: Kaggle [leaderboard](https://www.kaggle.com/competitions/gemma-4-developer-agent/leaderboard), read 10 December 2026*

## 1 · Why read the logs

Gemma keeps scaling: from Gemma 3 to Gemma 4, and from MedGemma 1.5 to MedGemma 2, which [Google built on Gemma 4](https://research.google/blog/introducing-medgemma-2-our-most-capable-open-model-for-health-ai-developers/). 
What limits a model often lies in its surroundings: libraries, harnesses, servers and clocks.

I had met this before. In [ATRIA-EchoTrace](https://github.com/The-Adimension/ATRIA-EchoTrace/blob/main/docs/architecture.md), my echocardiography tracing project, confidence in software and its certification can keep us from looking at the delays that build up across a workflow, at several levels.

For machine learning and AI, a change in transformers 5.x moved Gemma 3's vision encoder, and 324 of the adapter's 802 tensors no longer found their place. The model still loaded and drew plausible contours. The server now repairs the keys at load, and a test fails if any go missing again. The lesson I took into this competition: count what actually loaded, and read the warnings.

Open weights, open licences and this competition boosted my skills. I learned far more than a score shows, and the exceptional contributions shared in the competition were role models for how to explore. Waits for GPU time and harness updates slowed the work. The notebooks and their outputs remain on Kaggle as my experiments and findings.

## 2 · A public base and four edits

![G02 · From logs to edits to a test](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/full_reports/Flagship/kaggle/plain/g02_study_flow.png)

**G02 · From logs to edits to a test.** How the agent was changed, and how the changes were checked afterwards.

*Data: our run records (tables not published); [`edit_calls.csv`](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/full_reports/Flagship/analysis/edit_calls.csv) · CC BY 4.0*

Budget-Fit gave my agent a stable base. 89% of v4's prompt text is Henao's, and Budget-Fit is itself built on the hosts' sample submission.

On 10 October I ran my own agent, v3, and Budget-Fit side by side on the same 34 tasks (runs 18 and 19). v3 solved 21 tasks and Budget-Fit 23.
Budget-Fit made 8 model calls over 4,096 generated tokens - and stopped at its 8-minute cap on 6 tasks; v3, with a 2,048-token thinking budget, made none. 

The two agents differed in prompt, limits and time cap at once, so the pair could not say which setting mattered. 
I therefore kept Budget-Fit whole and changed four things.

| Setting | Budget-Fit | v4 | Basis in earlier runs |
|---|---|---|---|
| thinking budget | 4,096 tokens | 2,048 tokens | measured |
| output limit | 8,192 tokens | 6,144 tokens | arithmetic |
| rule on documentation examples | original | reworded | none |
| fallback rule for rejected edit calls | absent | present | measured |

The output limit follows from the thinking budget and the 32,768-token context, not from a measured failure. The reworded documentation rule has no measured basis, and no task in my test set touches documentation files.

To test what the edits did, I reran both agents unchanged, three times each, on the same 34 tasks (fastapi and rich), with the same model (`gemma-4-31b-it-qat-w4a16-ct`), hardware (4x L4) and harness. The predictions were written down before the new results were seen. The control is Budget-Fit with one tool, `get_code_subgraph`, removed.

## 3 · A measured failure and a drained resource

Gemma 4 sometimes sends an edit call the harness cannot run, because a required argument never arrives. The harness answers "mandatory input parameters are not present", nothing is edited, and the call's time is spent.

Others reported the same failure before me: @joe_qrq ([Kaggle discussion thread 756051](https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/756051)), @hank0123 ([Kaggle discussion thread 764648](https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/764648)), @jasonkrijgsman ([Kaggle writeup](https://www.kaggle.com/competitions/gemma-4-developer-agent/writeups/26000-graded-attempts-how-gemma-4-fails-and-a-l)), Pilkwang Kim ([blog post](https://pilkwangkim.github.io/posts/Gemma-4-Developer-Agent-Part-2-Measuring-an-Agent-While-Its-Evaluator-Moved/)) and [vLLM issue 71392](https://github.com/vllm-project/vllm/issues/71392). Across all my coded 31B runs, 539 of 1,759 `edit_file` calls were rejected this way.

Shell commands were not: 0 of 2,316 `run_command` calls up to v4's first run (runs 03 to 19).

| Agent, October pair | Run | `edit_file` calls | Rejected |
|---|---|---|---|
| v3 | run 18 | 78 calls | 30 calls |
| Budget-Fit | run 19 | 69 calls | 7 calls |

Run 8, at temperature 1.0, had 60 of its 61 edit calls rejected.

**When the model repeats itself.** Across the nine single-agent 31B runs on these tasks (runs 18-20, 23, 27, 29-32), the model sent a rejected call again unchanged 127 times, and the harness rejected all 127 again. In Budget-Fit run 31, `fastapi_5624` spent its whole 8 minutes this way: 31 of its 37 tool calls were rejected edits, 22 of them the same call in a row, and the harness counted only 6 calls, so the 28-call limit never stopped the loop.

**How a call breaks.** Gemma 4 writes a tool call as text in a fixed format: `call:edit_file{filepath:<|"|>…<|"|>,new_string:<|"|>…<|"|>,old_string:<|"|>…<|"|>}`. The parameters come in alphabetical order, and every string is opened and closed by one special token, `<|"|>`. In a rejected call, one string's closing token is missing. The string then runs on to the next `<|"|>`, which is meant to open the next parameter, and takes that parameter's name in as text. What follows is read outside any string. In 95 rejected calls it was cut into stray parameter names made of code, and the swallowed parameter never arrived. `new_string` comes just before `old_string`, so `old_string` is the parameter most often lost.

![K10 · How a Gemma 4 edit call is rejected](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/full_reports/Flagship/kaggle/plain/k10_how_an_edit_call_breaks.png)

**K10 · How a Gemma 4 edit call is rejected.** A string runs past its end because its closing token is missing; the next parameter's name becomes text, and that parameter never arrives. Code text is not shown: the boxes give its place. Descriptive counts, not a test.

*Data: [`edit_calls.csv`](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/full_reports/Flagship/analysis/edit_calls.csv), [`heredoc_scripts.csv`](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/full_reports/Flagship/analysis/heredoc_scripts.csv) · Kaggle notebooks [gemma4-deva-l3-s34-v3](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v3), [gemma4-deva-l3-s34-bfng](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-bfng) and [gemma4-deva-l3-s34-v4](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4) (runs 18–20, 29–32) · CC BY 4.0*

| Edit and write calls, runs 18-20 and 29-32 | Rejected | Accepted |
|---|---|---|
| calls | 194 calls | 687 calls |
| a parameter's name inside another parameter's text | 190 calls | 1 call |
| stray parameter names made of code | 95 calls | 0 calls |
| the `<\|"\|>` token itself inside a parameter name or text | 12 calls | 0 calls |

Accepted calls are those the tool ran without error. Another 68 edit and write calls reached the tool and returned other errors; they are in neither column.

| Rejected calls: character just before the swallowed name | Calls |
|---|---|
| backtick | 143 calls |
| double quote | 28 calls |
| other | 19 calls |
| no swallowed name found | 4 calls |

| Rejected calls: required parameter absent | Calls |
|---|---|
| `old_string` | 148 calls |
| `filepath` | 45 calls |
| `new_string` | 2 calls |

One call lacked two parameters. `write_file` takes `content` before `filepath`, and 43 of its 45 rejected calls lost `filepath` the same way.

**Which calls break.** The backtick that stands where the closing token belongs is counted only as that marker. Apart from it, code that holds backticks of its own was rejected far more often, in every agent, repository and context band I checked.

![K11 · A backtick in the code goes with rejection in every group checked](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/full_reports/Flagship/kaggle/plain/k11_what_goes_with_rejected_calls.png)

**K11 · A backtick in the code goes with rejection in every group checked.** Accepted and rejected edit and write calls, Gemma 4 31B, seven runs. Exploratory, not pre-registered; rows overlap. The backtick in the closing token's place is not counted as code. Argument size is left out: a rejected call loses part of its text.

*Data: [`edit_calls.csv`](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/full_reports/Flagship/analysis/edit_calls.csv), [`heredoc_scripts.csv`](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/full_reports/Flagship/analysis/heredoc_scripts.csv) · Kaggle notebooks [gemma4-deva-l3-s34-v3](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v3), [gemma4-deva-l3-s34-bfng](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-bfng) and [gemma4-deva-l3-s34-v4](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4) (runs 18–20, 29–32) · CC BY 4.0*

| Group | Code with a backtick: rejected | Code with a backtick: calls | Code without: rejected | Code without: calls |
|---|---|---|---|---|
| all | 61 calls | 89 calls | 133 calls | 792 calls |
| v3 | 6 calls | 9 calls | 32 calls | 71 calls |
| Budget-Fit | 29 calls | 40 calls | 54 calls | 384 calls |
| v4 | 26 calls | 40 calls | 47 calls | 337 calls |
| fastapi | 15 calls | 20 calls | 91 calls | 415 calls |
| rich | 46 calls | 69 calls | 42 calls | 377 calls |
| context under 8,750 tokens | 25 calls | 34 calls | 49 calls | 259 calls |
| context 8,750 to 11,631 tokens | 23 calls | 32 calls | 32 calls | 262 calls |
| context 11,632 tokens or more | 13 calls | 23 calls | 52 calls | 271 calls |

Within the 30 task-runs that held both kinds of call, 58 of 76 calls with a backtick and 44 of 122 without one were rejected. Context and the point in the task made little difference to edit calls: 74 of 293, 55 of 294 and 65 of 294 rejected by context band, 92 of 338 in the first half of a task and 102 of 543 in the second.

Two things these counts cannot separate:
- **Length of the code.** A rejected call loses part of its text, so its length is measured after the failure.
- **Sampling.** Budget-Fit's three identical reruns had 7 of 121, 17 of 133 and 59 of 170 calls rejected.

All of this is an association found after the runs, not a test.

**The rule.** v4 adds one rule to Budget-Fit's prompt, quoted in full:

> If `edit_file` or `write_file` is rejected because a parameter is missing, or a path suddenly contains code, the arguments were garbled by quotes, backslashes or backticks in the text. Do not resend the same call. Make that change with `run_command` instead: a short Python script passed through a here-document (`python3 - <<'EOF'` ... `EOF`) that reads the file, checks that the old text occurs exactly once, replaces it and writes the file back.

I wrote it from the October records, before I knew the mechanism above. A shell command carries its text in a single argument, and shell calls were never rejected.

**How the logs led here.**
- **27 September to 10 October (runs 03 to 19).** Edit calls were rejected with "mandatory input parameters are not present"; shell calls never were (0 of 2,316). Run 8, on 28 September, lost 60 of 61 edit calls.
- **10 October (runs 18 and 19).** Rejected calls showed code where a parameter belonged and quotes, backslashes or backticks where the text broke, and the model resent the same call next: 21 of 38 in run 18, 10 of 17 in run 19. Each clause of the rule comes from one of these.
- **11 October (run 20).** v4's first run, with the rule.
- **7 and 8 December (runs 29 to 32), after the 2 December deadline.** Across v4's three runs, 16 of the 17 scripts that edited a file followed a rejected edit of it, yet 41 of 73 rejected calls were still resent unchanged. The cause lay below the prompt.
- **After the deadline.** The traces keep each call's arguments as the server parsed them, which showed the swallowed parameter name in 190 of 194. A replay through the competition's chat template, tokenizer and vLLM parser reproduced the break from one missing `<|"|>` (190 of 194) and showed the template writing it back into the history (184 of 194).
- **13 December.** The replay runs publicly on Kaggle with the same counts: [gemma4-deva-token-replay](https://www.kaggle.com/code/habanwer/gemma4-deva-token-replay).

Notebooks for these runs: [run 8](https://www.kaggle.com/code/habanwer/gemma4-deva-l2b) · [run 18](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v3) · [Budget-Fit runs 19, 29, 31](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-bfng) · [v4 runs 20, 30, 32](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4) · [token replay of all 33 runs](https://www.kaggle.com/code/habanwer/gemma4-deva-token-replay).

## 4 · A smaller thinking budget

Thinking costs time. In an early run with a 2,048-token thinking budget, 8 of 10 tasks hit my 5-minute cap; the run before it, with thinking off, had 1 of 10. In October, Budget-Fit at 4,096 tokens made 8 calls over 4,096 generated tokens, and my 2,048-token agent made none. Another team's local study pointed the same way ([discussion 746250](https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/746250)): with a 60-minute cap per task, it solved 50 of 129 tasks at a 2,048-token budget and 48 at 4,096. So v4 halved Budget-Fit's thinking budget and lowered the output limit with it. v4's own `configs/sampling.yaml` records these reasons: the October pair and that study.

![C03 · Halving the thinking budget removed every call over 4,096 tokens (H1)](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/full_reports/Core/kaggle/plain/c03_tokens_per_call.png)

**C03 · Halving the thinking budget removed every call over 4,096 tokens (H1).** Thinking budget 4,096 (Budget-Fit) vs 2,048 (v4); output limit 8,192 vs 6,144. Every model call of six runs. Prediction fixed before the reruns: 0 calls over 4,096 in every v4 run, at least 1 in every Budget-Fit run. Held in all 6.

*Data: our run records (tables not published) · Kaggle notebooks [gemma4-deva-l3-s34-bfng](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-bfng) and [gemma4-deva-l3-s34-v4](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4), versions 1–3 · CC BY 4.0*

| Measure | Budget-Fit run 19 | Budget-Fit run 29 | Budget-Fit run 31 | v4 run 20 | v4 run 30 | v4 run 32 |
|---|---|---|---|---|---|---|
| calls over 4,096 tokens | 8 calls | 6 calls | 10 calls | 0 calls | 0 calls | 0 calls |
| stopped at the 8-minute cap | 6 tasks | 2 tasks | 5 tasks | 2 tasks | 2 tasks | 2 tasks |
| edit or write calls rejected | 17 calls | 7 calls | 59 calls | 8 calls | 31 calls | 34 calls |
| rejected calls resent unchanged | 10 calls | 3 calls | 41 calls | 3 calls | 21 calls | 17 calls |
| tasks solved, of 34 | 23 tasks | 22 tasks | 20 tasks | 24 tasks | 22 tasks | 24 tasks |

The long calls are gone in every v4 run. Time-outs went down from 13 to 6 task runs of 102, which is not significant over tasks (p = 0.070).

**The same server, two agents.** The run logs show the GPU server doing similar work for both: 31.8 to 32.2 generated tokens per second and about one request in flight in all six runs. The agents used it differently. v4 generated 210 to 231 thousand tokens per run against Budget-Fit's 247 to 256 thousand, and spent 116 to 127 agent minutes against 135 to 144. These two totals were not among my predictions and are not tested. Calls with rejected arguments did not fall.

![G05 · Same GPU server, two agents: the run logs](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/full_reports/Flagship/kaggle/plain/g05_gpu_runs.png)

**G05 · Same GPU server, two agents: the run logs.** Budget-Fit and v4, three runs each: same 34 tasks, 4x L4, vLLM 0.19.1, and the same server settings.

*Data: our run records (tables not published); [`edit_call_numbers.csv`](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/full_reports/Flagship/analysis/edit_call_numbers.csv) · CC BY 4.0*

Notebooks: [run 13, thinking off](https://www.kaggle.com/code/habanwer/gemma4-deva-l2g) · [run 14, thinking on](https://www.kaggle.com/code/habanwer/gemma4-deva-l2t) · [Budget-Fit runs 19, 29, 31](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-bfng) · [v4 runs 20, 30, 32](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4).

## 5 · Long calls and the clock

Why do long calls matter? Each task has a fixed time limit.

![C05 · In Budget-Fit, runs that hit the time cap carry the long calls (H3)](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/full_reports/Core/kaggle/plain/c05_long_calls_and_time_caps.png)

**C05 · In Budget-Fit, runs that hit the time cap carry the long calls (H3).** Within each task, the share of runs with a call over 3,000 tokens: higher in capped runs for 6 tasks, lower for 0, equal for 4. Exact two-sided sign test over tasks: p = 0.031 (pre-registered). Right: the first such task in alphabetical order.

*Data: our run records (tables not published) · Budget-Fit runs 19, 29 and 31 ([gemma4-deva-l3-s34-bfng](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-bfng)) · CC BY 4.0*

In Budget-Fit, all 13 task runs that hit the cap had a call over 3,000 generated tokens, against 10 of the 89 that finished. Comparing runs of the same task, the capped runs carry the long calls more often (p = 0.031). Long reasoning is [known to hurt coding agents](https://arxiv.org/abs/2502.08235); this shows how it looks for Gemma 4 31B under this competition's clock. The thinking budget and the output limit changed together, so these runs test them together.

Notebook: [Budget-Fit runs 19, 29, 31](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-bfng).

## 6 · Where the rule fired, and where it didn't

The rule's action is a Python here-document run through the shell. A here-document is also the ordinary way to run a few lines of Python, and v4 used one 158 times. Counting them tells you how often that command form appeared. To know whether the rule fired, you have to look at what each script did.

![K12 · v4's fallback fired on its trigger, but did not stop identical resends](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/full_reports/Flagship/kaggle/plain/k12_what_the_fallback_did.png)

**K12 · v4's fallback fired on its trigger, but did not stop identical resends.** 158 here-document scripts in v4's three runs; 17 edited a file, 16 of them after a rejected edit of that file. Descriptive counts, not a test. The rule tells the model not to resend a rejected call unchanged.

*Data: [`edit_calls.csv`](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/full_reports/Flagship/analysis/edit_calls.csv), [`heredoc_scripts.csv`](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/full_reports/Flagship/analysis/heredoc_scripts.csv) · Kaggle notebooks [gemma4-deva-l3-s34-v3](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v3), [gemma4-deva-l3-s34-bfng](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-bfng) and [gemma4-deva-l3-s34-v4](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4) (runs 18–20, 29–32) · CC BY 4.0*

| Measure | v4 run 20 | v4 run 30 | v4 run 32 |
|---|---|---|---|
| python here-document scripts | 36 scripts | 66 scripts | 56 scripts |
| scripts that wrote no file | 33 scripts | 61 scripts | 47 scripts |
| scripts that edited a file after a rejected edit of it | 2 scripts | 5 scripts | 9 scripts |
| scripts that edited a file with no rejected edit before | 1 script | 0 scripts | 0 scripts |
| edit or write calls rejected | 8 calls | 31 calls | 34 calls |
| rejected calls resent unchanged | 3 calls | 21 calls | 17 calls |

141 of the 158 scripts ran or tested code and wrote no file. 17 edited a file: 12 a source file and 5 a test file, which the prompt forbids. 16 of the 17 came after a rejected edit of the same file, so the rule fired on its trigger.

It did not stop the other reaction. 41 of v4's 73 rejected calls were sent again unchanged as the very next call, against the rule's own words. Budget-Fit, without the rule, resent 54 of 83. Across the seven runs, all 116 unchanged resends met the same rejection again. For anyone writing agent prompts: measure what a rule's action did, not how often the command's form appears.

Taken together, edit by edit:

![G03 · Results, edit by edit](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/full_reports/Flagship/kaggle/plain/g03_edit_by_edit.png)

**G03 · Results, edit by edit.** What each of v4's four edits rested on, and what three v4 runs showed.

*Data: our run records (tables not published); [`edit_calls.csv`](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/full_reports/Flagship/analysis/edit_calls.csv), [`edit_call_numbers.csv`](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/full_reports/Flagship/analysis/edit_call_numbers.csv) · CC BY 4.0*

Notebooks: [Budget-Fit runs 19, 29, 31](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-bfng) · [v4 runs 20, 30, 32](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4).

## 7 · What the score could not show

The same v4 file was submitted twice. Its private scores were 0.13 and 0.20, and the second is my row on the leaderboard. My own reruns show the same spread.

![C02 · Identical reruns of one notebook differ on 4 to 10 of 34 tasks](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/full_reports/Core/kaggle/plain/c02_rerun_noise.png)

**C02 · Identical reruns of one notebook differ on 4 to 10 of 34 tasks.** Each row: two runs of one byte-identical notebook on the same 34 tasks; exact two-sided sign test per pair. Largest: Budget-Fit, runs 29 and 31. October runs used Linux kernel 6.18.48, December runs 6.18.55 (run manifests).

*Data: our run records (tables not published) · Kaggle notebooks [gemma4-deva-l3-s34-bfng](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-bfng), [gemma4-deva-l3-s34-v4](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4), [gemma4-deva-l3-s34-v4ctl](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4ctl) and [gemma4-deva-l3-s34-race52](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-race52) · CC BY 4.0*

Identical reruns of one notebook differ on 4 to 10 of 34 tasks. A gap of that size between single runs is run-to-run variation ([Bjarnason et al.](https://arxiv.org/abs/2602.07150); for this competition, [discussion 765079](https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/765079)). I therefore claim what the logs show and not a better score: the edits changed the behaviour they targeted.

Rerun pairs: [Budget-Fit runs 19, 29, 31](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-bfng) · [v4 runs 20, 30, 32](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4) · [v4 on race settings](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4ctl) · [race v5.2](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-race52).

## 8 · Two more questions

**Model size** ([Part 2](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/full_reports/Model/WRITEUP.md)). The same v4 bundle on the same 19 tasks solved 6 with Gemma 4 12B and 15, 15 and 16 with 31B. The two sizes fail at the tool call in different ways:
- **31B, rejected arguments.** It writes calls the server reads and the harness rejects, as in section 3.
- **31B, unreadable calls.** It sometimes writes a space or a comma after `call` where the format needs `:`. The server then finds no call at all, and the agent takes the reply as its final answer. Setting that one character to `:` made 47 such replies readable (runs 18 to 33).
- **12B.** None of its 26 edit calls was rejected. It runs long, loops and misses its edits.

There is one 12B run.

**A race** ([Part 3](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/full_reports/RACE/WRITEUP.md)). RACE, the Rapid Agentic Coding Engine, runs three 31B engineers on one server and submits the first claimed fix. In every race run the server worked harder: 70 to 73 generated tokens per second against 31 to 32 for one agent. Each request was slower and tasks were not shorter. The race solved 7 of 28 attempts on tasks no single-agent run had solved, and lost 5 of 68 on tasks every single-agent run solved. Its two submissions were scored after the 2 December deadline: 0.15 and 0.13 on the private leaderboard, within the range of v4's two identical draws (0.13 and 0.20).

![G04 · RACE: three engineers, one server, first claim wins](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/full_reports/Flagship/kaggle/plain/g04_race_design.png)

**G04 · RACE: three engineers, one server, first claim wins.** Rapid Agentic Coding Engine. Race runs against single-agent runs on the same 34 tasks.

*Data: our run records (tables not published); [RACE report](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/full_reports/RACE/WRITEUP.md) (design and task groups) · CC BY 4.0*

Notebooks: [12B](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4-12b) · [race v5.0](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-race) · [race v5.2](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-race52) · [race v5.3](https://www.kaggle.com/code/habanwer/4deva-race-s34-v53).

## 9 · What comes next: tool calls, Gemma 4 and MedGemma 2

Rejected calls are not spread evenly across tools.

![K06 · Which tools fail, and how](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/full_reports/Flagship/kaggle/plain/k06_failures_by_tool_and_model.png)

**K06 · Which tools fail, and how.** Failures per 1,000 calls by tool and model, split by kind. 12B: run 21 only (edit: 26 calls, write: 5).

*Data: our run records (tables not published) · runs 03, 06–14 and 17–33 · CC BY 4.0*

Across all tools, rejected calls come later in a task, with more context, and they are longer.

![K05 · What failing calls have in common](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/full_reports/Flagship/kaggle/plain/k05_failure_metadata.png)

**K05 · What failing calls have in common.** Left: median context, size of the call (argument characters for tool calls, completion tokens for replies), point in the session and gap to the neighbouring call. Right: failure and leak rate by context size, runs 03, 06-14, 17-33. Context window: 32,768 tokens in every run.

*Data: our run records (tables not published) · CC BY 4.0*

| Median per call | Successful call | Arguments rejected |
|---|---|---|
| context | 7,918 tokens | 10,653 tokens |
| argument size | 72 characters | 272 characters |
| point in the task | 51% | 68% |

These are associations, not causes: edits are longer than reads and happen later by nature. Among edit and write calls alone, rejected calls were not later or deeper into context (section 3). What does go with them there is the closing token missing, and backticks in the code. That is where to look next.

[MedGemma 2](https://research.google/blog/introducing-medgemma-2-our-most-capable-open-model-for-health-ai-developers/) is built on Gemma 4, adds medical tool calling, and comes in a 26B mixture-of-experts size and an E4B size. My tool-call measurements are on Gemma 4 31B and 12B coding tasks; whether they carry over is untested.

I had been practising for Gemma 4 before this competition. I fine-tuned MedGemma 1, MedGemma 1.5 and Gemma 3 to trace the left ventricle on echo frames, then moved the same task to Gemma 4 E4B and used its selectable image resolution. At 280 image tokens, training on 1,600 frames took 66 minutes, a third of the time at 1,120 tokens. On 200 test frames, 132 outputs formed a geometric contour, with a mean Dice of 0.71 on those. These are geometric results, not clinical ones. That holds for my MedGemma models too, until training is fully expanded.

What limits the next step is compute: GPU time, queues and the delays that come with them. The data to start from is already extracted: 21,874 coded tool calls and 22,353 coded replies from 27 runs, with no competition text in them ([what they show so far](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/full_reports/Calls/WRITEUP.md)).

## Limits

- 34 tasks from two repositories, run in my notebook sandbox, not on Kaggle's scorer.
- Three runs per agent show whether a difference repeats; they cannot measure a small score gain.
- The echo runs test image tracing, not tool calling. Their records are not part of this repository.

## Read further

- [Part 1 · Core](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/full_reports/Core/WRITEUP.md): hypotheses, tests and all ten figures.
- [Part 2 · Model](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/full_reports/Model/WRITEUP.md): 12B against 31B at the tool call.
- [Part 3 · RACE](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/full_reports/RACE/WRITEUP.md): the race design, versions and results.
- [Calls](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/full_reports/Calls/WRITEUP.md): the 21,874 coded tool calls and 22,353 coded replies.
- [Token-Retrieval-Agent](https://github.com/The-Adimension/Token-Retrieval-Agent): the edit-call mechanism, the recovery skill, the replay module and the counts.
- [gemma4-deva-token-replay](https://www.kaggle.com/code/habanwer/gemma4-deva-token-replay): the token replay, a public Kaggle notebook on CPU that reads the 33 run notebooks' outputs.

- Notebooks: [Budget-Fit runs 19, 29, 31](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-bfng) · [v4 runs 20, 30, 32](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4).

Acknowledgements: [ACKNOWLEDGEMENTS](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/ACKNOWLEDGEMENTS.md). All references: [REFERENCES](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/REFERENCES.md).

## Citations, licences and disclaimer

### How to cite

Anwer S. *4DEVA · Beyond the score: reading the logs behind a Gemma 4 gold medal.* Data-Evaluative Artifacts (4DEVA), The Adimension; 2026. <https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent>

### References

1. Markowitz E, Perozzi B, Rózemberczki B, et al. *Google - The Gemma 4 Developer Agent Competition*. Kaggle; 2026. Host: Google DeepMind; sponsor: Google LLC. <https://www.kaggle.com/competitions/gemma-4-developer-agent>
2. Kaggle. Competition leaderboard. <https://www.kaggle.com/competitions/gemma-4-developer-agent/leaderboard> (read 2026-12-10)
3. Henao WE. *Gemma 4 Agent: Budget-Fit Single Agent*. Kaggle Notebook; 2026; Apache 2.0. <https://www.kaggle.com/code/verracodeguacas/gemma-4-agent-budget-fit-single-agent>
4. Holbrook R. *Getting Started - Gemma 4 Developer Agent*. Kaggle Notebook; 2026; Apache 2.0. Our install cell follows its steps. <https://www.kaggle.com/code/ryanholbrook/getting-started-gemma-4-developer-agent>
5. Google. *Gemma 4*, `gemma-4-31b-it-qat-w4a16-ct` and `gemma-4-12b-it-qat-w4a16-ct`, version 2. Kaggle Models; Apache 2.0. <https://www.kaggle.com/models/google/gemma-4>
6. Mahvar F, Traverse M. *Introducing MedGemma 2: Our most capable open model for health AI developers*. Google Research; 3 December 2026. <https://research.google/blog/introducing-medgemma-2-our-most-capable-open-model-for-health-ai-developers/>
7. Bjarnason BH, Silva A, Monperrus M. *On Randomness in Agentic Evals*. arXiv:2602.07150; 2026. <https://arxiv.org/abs/2602.07150>
8. Cuadron A, Li D, Ma W, et al. *The Danger of Overthinking: Examining the Reasoning-Action Dilemma in Agentic Tasks*. arXiv:2502.08235; 2025. <https://arxiv.org/abs/2502.08235>
9. Leclerc S, Smistad E, Pedrosa J, et al. Deep learning for segmentation using an open large-scale dataset in 2D echocardiography. *IEEE Trans Med Imaging*. 2019;38(9):2198-2210. The CAMUS dataset, used in the echo runs. <https://doi.org/10.1109/TMI.2019.2900516>
10. The Adimension. *ATRIA-EchoTrace*, architecture notes. <https://github.com/The-Adimension/ATRIA-EchoTrace/blob/main/docs/architecture.md>
11. Kaggle discussions 756051 (garbled tool-call arguments, @joe_qrq) and 765079 (run-to-run variation). <https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/756051>, <https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/765079>
12. Kai (@hank0123). *Post-competition write-up: why edit_file loses old_string, and why fixing it didn't move the LB*. Kaggle discussion thread; 3 December 2026. <https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/764648>
13. Krijgsman J (@jasonkrijgsman). Kaggle writeup; 3 December 2026. <https://www.kaggle.com/competitions/gemma-4-developer-agent/writeups/26000-graded-attempts-how-gemma-4-fails-and-a-l>
14. Kim P. *Gemma 4 Developer Agent, Part 2*. Blog post; 23 October 2026. <https://pilkwangkim.github.io/posts/Gemma-4-Developer-Agent-Part-2-Measuring-an-Agent-While-Its-Evaluator-Moved/>
15. vLLM project. Issue 71392; 2 December 2026. <https://github.com/vllm-project/vllm/issues/71392>
16. Anwer S. *gemma4-deva-token-replay*. Kaggle Notebook, version 7; 2026. <https://www.kaggle.com/code/habanwer/gemma4-deva-token-replay>

### Our notebooks on Kaggle

| Notebook | Versions | Agent |
|---|---|---|
| [gemma4-deva-l3-s34-bfng](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-bfng) | 1, 2, 3 | Budget-Fit |
| [gemma4-deva-l3-s34-v4](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4) | 1, 2, 3 | v4 |

Parts 1 to 3 list every notebook behind their sections.

### Licences

| Material | Licence |
|---|---|
| text, figures and tables | CC BY 4.0 |
| code and agent bundles | Apache 2.0 |
| Gemma 4 weights (not included) | Apache 2.0 |
| Budget-Fit text inside v4 | Apache 2.0 (W. E. Henao) |
| competition data (not included) | competition rules |
| CAMUS data (not included) | its providers' terms |

Copyright 2026 Shehab Anwer, The Adimension, for everything not listed as third-party material.

### Disclaimer

- 4DEVA is an independent entry to a Kaggle competition hosted by Google DeepMind and sponsored by Google LLC. It is not a Google, Google DeepMind or Kaggle publication.
- Task statements, repository code, test names and model replies are not in this repository. The public Kaggle notebooks hold the run outputs, in each notebook's version history.
- Tasks solved are the scorer's results in our notebook runs. Leaderboard scores are Kaggle's.
- The echo contour results are research measurements of geometry. They are not for clinical use.
- The concept, research questions, experiment design and agent designs are the author's, and the author directed and approved every run and submission. Claude Code (Anthropic) was used under the author's direction to write and change code, to extract, structure and check the data, and to help draft this text.

### Acknowledgements and full references

[ACKNOWLEDGEMENTS](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/ACKNOWLEDGEMENTS.md) · [REFERENCES](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/REFERENCES.md)
