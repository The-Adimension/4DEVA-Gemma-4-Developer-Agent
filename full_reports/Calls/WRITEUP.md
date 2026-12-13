# Calls · what the tool-call traces show

[Back to the front page](../../README.md)

![Overview: concept, implementation and outcome of the call-trace analysis](figures/00_overview.png)

## Concept

Every tool call and model reply from my runs, turned into labels, codes, counts and times. Task statements, repository code, test names, command text and model text are left out, so behaviour can be studied without republishing anyone's content.

## Implementation

- 27 Kaggle runs: 21,874 tool calls and 22,353 model replies.
- [Code book](CODEBOOK.md): what every code means.
- [`analysis/`](analysis/): the code rules, extraction, check and figure scripts, and four tables of rates.
- The check script compares counts per task with the run records and rejects free text.

The event tables themselves are not published here. The scripts read them and the run outputs, so they show the method and do not run on their own.

### How the data was made

![From Kaggle runs to raw records, coded tables, checks, analysis and what is public](figures/00_data_lineage.png)

Text is dropped on the way, but run IDs and task IDs are kept, so every row can be traced to its notebook.

## Four things worth knowing

**The swallowed argument also hits `read_file`.** In 113 of 231 failed reads, the other arguments were fused into the file path. Such a call passes the argument check, so counting rejected calls misses it.

**Count loops by task, not only by call.** Counted call by call, rejected arguments look unusually hard to recover from. But the 45 rejected calls with no successful call afterwards came from just 3 task runs. Counted by task run, 3 of 77 with a rejected call ended that way, so these runs do not show that rejections are harder to escape than other failures (single-agent Gemma 4 31B at temperature 0.2).

**The server had room to spare.** Median cache use was 4% with one agent and 10% with three, with about 92% of prompt tokens reused from the prefix cache.

**A wrong character is reported as a cut-off.** When the model writes a space or brace after `call`, the server finds no call. The harness then tells the model its reply reached the token limit, which it had not. In my three single-agent cases the agent carried on.

Why an argument is swallowed, a missing closing `<|"|>` token, is traced call by call in [Token-Retrieval-Agent](https://github.com/The-Adimension/Token-Retrieval-Agent); the public Kaggle notebook [gemma4-deva-token-replay](https://www.kaggle.com/code/habanwer/gemma4-deva-token-replay) reruns that replay on these runs' outputs.

I searched only part of the competition threads for earlier reports of these points, so I do not claim they are new. The swallowed `old_string` in edit calls was described earlier by Pilkwang Kim ([blog post](https://pilkwangkim.github.io/posts/Gemma-4-Developer-Agent-Part-2-Measuring-an-Agent-While-Its-Evaluator-Moved/), 23 October), joe_qrq ([Kaggle discussion thread 756051](https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/756051)), [vLLM issue 71392](https://github.com/vllm-project/vllm/issues/71392) (2 December), Kai, hank0123 ([Kaggle discussion thread 764648](https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/764648)) and Jason Krijgsman, jasonkrijgsman ([Kaggle writeup](https://www.kaggle.com/competitions/gemma-4-developer-agent/writeups/26000-graded-attempts-how-gemma-4-fails-and-a-l), 3 December).

## Read with care

"Command failed" is broader than it sounds: 830 of 1,916 such cases are `git` or search commands that exited without any message, which usually means nothing was found.

## Figures

![K01 · Tool-call outcomes, run by run](kaggle/plain/k01_outcomes_by_run.png)

**K01 · Tool-call outcomes, run by run.** Share of each run's tool calls, in % (colour on a log scale). Rejected arguments: the call never ran because a required argument was missing or garbled. No result: the call was cancelled or returned nothing.

*Data: our run records (tables not published) · codes: [code book](CODEBOOK.md) · CC BY 4.0*

![K02 · How many tool calls a task takes, run by run](kaggle/plain/k02_calls_per_task.png)

**K02 · How many tool calls a task takes, run by run.** Box: middle half of the tasks; line: median; dots: single tasks. Race runs count the calls of all three engineers.

*Data: our run records (tables not published) · codes: [code book](CODEBOOK.md) · CC BY 4.0*

![K03 · When failures and leaks happen within a task](kaggle/plain/k03_event_timeline.png)

**K03 · When failures and leaks happen within a task.** Each mark is one event, placed at its position in the task's sequence of calls (0 = first, 1 = last).

*Data: our run records (tables not published) · codes: [code book](CODEBOOK.md) · CC BY 4.0*

![K04 · Failure and leak rates by setup and by point in the session](kaggle/plain/k04_rates_by_setup_and_session.png)

**K04 · Failure and leak rates by setup and by point in the session.** Session split in five equal parts (share of the task's calls). Groups: 31B single agent (runs 03-20, 23, 27, 29-32), 31B race engineers (22, 24-26, 28, 33), 12B single agent (21). Rates per 1,000 calls of that kind in that part of the session.

*Data: our run records (tables not published) · codes: [code book](CODEBOOK.md) · CC BY 4.0*

![K05 · What failing calls have in common](kaggle/plain/k05_failure_metadata.png)

**K05 · What failing calls have in common.** Left: median context, size of the call (argument characters for tool calls, completion tokens for replies), point in the session and gap to the neighbouring call. Right: failure and leak rate by context size, runs 03, 06-14, 17-33. Context window: 32,768 tokens in every run.

*Data: our run records (tables not published) · codes: [code book](CODEBOOK.md) · CC BY 4.0*

![K06 · Which tools fail, and how](kaggle/plain/k06_failures_by_tool_and_model.png)

**K06 · Which tools fail, and how.** Failures per 1,000 calls by tool and model, split by kind. 12B: run 21 only (edit: 26 calls, write: 5).

*Data: our run records (tables not published) · runs 03, 06–14 and 17–33 · codes: [code book](CODEBOOK.md) · CC BY 4.0*

![K07 · Temperature and context fill](kaggle/plain/k07_temperature_and_context_fill.png)

**K07 · Temperature and context fill.** Left: each race worker runs at its own temperature and with its own prompt; the two cannot be separated. Runs 22, 24-26, 28, 33. Right: bins with fewer than 50 calls are left out.

*Data: our run records (tables not published) · runs 03, 06–14 and 17–33 · codes: [code book](CODEBOOK.md) · CC BY 4.0*

![K08 · Server load and server rejections](kaggle/plain/k08_server_load_and_rejections.png)

**K08 · Server load and server rejections.** Left: KV cache stayed under 20% at 99.9% of calls; bins with fewer than 50 calls are left out. Right: in runs 22, 24-26, 28 and 33 the counts equal the context-window overflows found in the logs; run 21's one rejection was not traced to its cause.

*Data: our run records (tables not published) · runs 03, 06–14 and 17–33 · codes: [code book](CODEBOOK.md) · CC BY 4.0*

![K09 · 12B against 31B, everything else equal](kaggle/plain/k09_12b_against_31b.png)

**K09 · 12B against 31B, everything else equal.** Bundle v4, task set S34, temperature 0.2, output limit 6,144, tool budget 28. Band: spread of the three 31B runs (rerun noise). 12B reached 19 of 34 tasks (443 tool calls, 465 replies); each 31B run reached 34.

*Data: our run records (tables not published) · runs 20, 21, 30 and 32 · codes: [code book](CODEBOOK.md) · CC BY 4.0*

