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

I searched only part of the competition threads for earlier reports of these points, so I do not claim they are new. The swallowed `old_string` in edit calls was described earlier by [joe_qrq](https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/756051) and [Kai](https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/764648).

## Read with care

"Command failed" is broader than it sounds: 830 of 1,874 such cases are `git` or search commands that exited without any message, which usually means nothing was found.

## Figures

![K01 · Tool-call outcomes per run](figures/k01_outcomes_by_run.png)
![K02 · Tool calls per task](figures/k02_calls_per_task.png)
![K03 · Where failures fall within a task](figures/k03_event_timeline.png)
![K04 · Rates by setup and part of the session](figures/k04_rates_by_setup_and_session.png)
![K05 · Failing calls against successful ones](figures/k05_failure_metadata.png)
![K06 · Which tools fail, and how](figures/k06_failures_by_tool_and_model.png)
![K07 · Temperature and context fill](figures/k07_temperature_and_context_fill.png)
![K08 · Server load and server rejections](figures/k08_server_load_and_rejections.png)
![K09 · 12B against 31B](figures/k09_12b_against_31b.png)
