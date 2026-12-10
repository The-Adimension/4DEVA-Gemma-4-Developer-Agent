# 4DEVA · Beyond the score: reading the logs behind a Gemma 4 gold medal

For Data-Evaluative Artifacts (4DEVA) @ Google DeepMind · The Gemma 4 Developer Agent Competition on Kaggle

*A small, persistent signal is worth following.*

## In short

- **The result:** 11th of 7,142 on the [private leaderboard](https://www.kaggle.com/competitions/gemma-4-developer-agent/leaderboard), score 0.20, gold medal. The agent is W. E. Henao's public [Budget-Fit](https://www.kaggle.com/code/verracodeguacas/gemma-4-agent-budget-fit-single-agent) with four small edits of mine (v4).
- **The edits show in the logs.** v4 made no model call over 4,096 generated tokens in any of three runs; Budget-Fit made 6 to 10 per run.
- **The score does not show them.** Budget-Fit solved 23, 22 and 20 of 34 tasks; v4 solved 24, 22 and 24 (sign test over tasks, p = 0.79).
- **A rule I wrote for one failure became a habit.** The edit fallback was used 158 times, 132 of them with no failed edit before it.
- **The next question is bigger than the competition:** how Gemma 4 calls tools matters for what is built on it, including MedGemma 2.

![G01 · One gold medal, read through its logs](figures/g01_at_a_glance.png)

## 1 · Why read the logs

Gemma keeps scaling: from Gemma 3 to Gemma 4, and from MedGemma 1.5 to MedGemma 2, which [Google built on Gemma 4](https://research.google/blog/introducing-medgemma-2-our-most-capable-open-model-for-health-ai-developers/). What often limits a model is its surroundings: libraries, harnesses, servers and clocks.

I had met this before. In [ATRIA-EchoTrace](https://github.com/The-Adimension/ATRIA-EchoTrace/blob/main/docs/architecture.md), my echocardiography tracing project, a transformers 5.x change moved Gemma 3's vision encoder, and 324 of the adapter's 802 tensors no longer found their place. The model still loaded and drew plausible contours. The server now repairs the keys at load, and a test fails if any go missing again. The lesson I took into this competition: count what actually loaded, and read the warnings.

Open weights, open licences and this competition boosted my skills. I learned far more than a score shows, and the exceptional contributions shared in the competition were role models for how to explore. Waits for GPU time and harness updates slowed the work. The notebooks and their outputs remain on Kaggle as my experiments and findings.

## 2 · A public base and four edits

![G02 · From logs to edits to a test](figures/g02_study_flow.png)

Budget-Fit gave my agent a stable base. 89% of v4's prompt text is Henao's, and Budget-Fit is itself built on the hosts' sample submission. Signals measured across my runs then suggested the edits.

| Setting | Budget-Fit | v4 | Basis in earlier runs |
|---|---|---|---|
| thinking budget | 4,096 tokens | 2,048 tokens | measured |
| output limit | 8,192 tokens | 6,144 tokens | arithmetic |
| rule on documentation examples | original | reworded | none |
| fallback rule for garbled edit calls | absent | present | measured |

The output limit follows from the thinking budget and the 32,768-token context, not from a measured failure. The reworded documentation rule has no measured basis, and no task in my test set touches documentation files.

To test what the edits did, I reran both agents unchanged, three times each, on the same 34 tasks (fastapi and rich), with the same model (`gemma-4-31b-it-qat-w4a16-ct`), hardware (4x L4) and harness. The predictions were written down before the new results were seen. The control is Budget-Fit with one tool, `get_code_subgraph`, removed.

## 3 · An edit aimed at a measured failure

Gemma 4 sometimes sends tool arguments that are missing or garbled, so the call never runs. Other teams reported it too ([discussion 756051](https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/756051)). The failure is concentrated in one place.

![K06 · Which tools fail, and how](figures/k06_failures_by_tool_and_model.png)

On 31B, across all coded runs, about 3 in 10 edit calls had their arguments rejected. Shell commands had none. Counted over the runs up to v4's first run (runs 03 to 19):

| Tool | Calls | Arguments rejected |
|---|---|---|
| `edit_file`, all runs | 421 calls | 204 calls |
| `edit_file`, without run 8 | 360 calls | 144 calls |
| `run_command` | 2,316 calls | 0 calls |

Run 8 is shown apart because it ran at temperature 1.0 and 60 of its 61 edit calls were rejected. These counts come from a coding of every tool call that I made after the competition; the October decision rested on the same run records.

The fallback rule follows directly: if an edit call is rejected, make the change through `run_command` with a short Python script.

Notebooks for these runs: [run 8](https://www.kaggle.com/code/habanwer/gemma4-deva-l2b) · [run 18](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v3) · [Budget-Fit runs 19, 29, 31](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-bfng) · [v4 runs 20, 30, 32](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4).

## 4 · A smaller thinking budget

Thinking costs time. In an early run with a 2,048-token thinking budget, 8 of 10 tasks hit my 5-minute cap; the run before it, with thinking off, had 1 of 10. In October, Budget-Fit at 4,096 tokens made 8 calls over 4,096 generated tokens, and my 2,048-token agent made none. So v4 halved Budget-Fit's thinking budget and lowered the output limit with it.

![C03 · Tokens generated per model call](../1-Core/figures/c03_tokens_per_call.png)

| Measure | Budget-Fit run 19 | Budget-Fit run 29 | Budget-Fit run 31 | v4 run 20 | v4 run 30 | v4 run 32 |
|---|---|---|---|---|---|---|
| calls over 4,096 tokens | 8 calls | 6 calls | 10 calls | 0 calls | 0 calls | 0 calls |
| stopped at the 8-minute cap | 6 tasks | 2 tasks | 5 tasks | 2 tasks | 2 tasks | 2 tasks |
| fallback uses | 0 uses | 0 uses | 0 uses | 36 uses | 66 uses | 56 uses |
| tasks solved, of 34 | 23 tasks | 22 tasks | 20 tasks | 24 tasks | 22 tasks | 24 tasks |

The long calls are gone in every v4 run. Time-outs went down from 13 to 6 task runs of 102, which is not significant over tasks (p = 0.070).

**The same server, two agents.** The run logs show the GPU server doing alike work for both: 31.8 to 32.2 generated tokens per second and about one request in flight in all six runs. The agents used it differently. v4 generated 210 to 231 thousand tokens per run against Budget-Fit's 247 to 256 thousand, and spent 116 to 127 agent minutes against 135 to 144. These two totals were not among my predictions and are not tested. Calls with rejected arguments did not fall.

![G05 · Same GPU server, two agents: the run logs](figures/g05_gpu_runs.png)

Notebooks: [run 13, thinking off](https://www.kaggle.com/code/habanwer/gemma4-deva-l2g) · [run 14, thinking on](https://www.kaggle.com/code/habanwer/gemma4-deva-l2t) · [Budget-Fit runs 19, 29, 31](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-bfng) · [v4 runs 20, 30, 32](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4).

## 5 · Long calls and the clock

Why do long calls matter? Each task has a fixed time limit.

![C05 · Long calls and time caps in Budget-Fit](../1-Core/figures/c05_long_calls_and_time_caps.png)

In Budget-Fit, all 13 task runs that hit the cap had a call over 3,000 generated tokens, against 10 of the 89 that finished. Comparing runs of the same task, the capped runs carry the long calls more often (p = 0.031). Long reasoning is [known to hurt coding agents](https://arxiv.org/abs/2502.08235); this shows how it looks for Gemma 4 31B under this competition's clock. The thinking budget and the output limit changed together, so these runs test them together.

Notebook: [Budget-Fit runs 19, 29, 31](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-bfng).

## 6 · The rule that became a habit

The fallback was written for one trigger, a rejected edit call. The model used it far more widely.

![C06 · The fallback rule became a habit](../1-Core/figures/c06_fallback_habit.png)

| Measure | v4 run 20 | v4 run 30 | v4 run 32 |
|---|---|---|---|
| fallback uses | 36 uses | 66 uses | 56 uses |
| uses with no failed edit before them | 33 uses | 60 uses | 39 uses |
| uses that ran without error | 34 uses | 60 uses | 51 uses |

The scripts mostly ran: 145 of 158 uses succeeded. But a conditional instruction became a general way of editing. On the 20 tasks where v4 used the fallback, v4 solved 35 of 60 task runs and Budget-Fit, which has no such rule, 34 of 60. For anyone writing agent prompts: check how often a conditional rule fires without its condition.

Taken together, edit by edit:

![G03 · Results, edit by edit](figures/g03_edit_by_edit.png)

Notebooks: [Budget-Fit runs 19, 29, 31](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-bfng) · [v4 runs 20, 30, 32](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4).

## 7 · What the score could not show

The same v4 file was submitted twice. Its private scores were 0.13 and 0.20, and the second is my row on the leaderboard. My own reruns show the same spread.

![C02 · Identical reruns of one notebook](../1-Core/figures/c02_rerun_noise.png)

Identical reruns of one notebook differ on 4 to 10 of 34 tasks. A gap of that size between single runs is run-to-run variation ([Bjarnason et al.](https://arxiv.org/abs/2602.07150); for this competition, [discussion 765079](https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/765079)). I therefore claim what the logs show and not a better score: the edits changed the behaviour they targeted.

Rerun pairs: [Budget-Fit runs 19, 29, 31](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-bfng) · [v4 runs 20, 30, 32](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4) · [v4 on race settings](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4ctl) · [race v5.2](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-race52).

## 8 · Two more questions

**Model size** ([Part 2](../2-Model/WRITEUP.md)). The same v4 bundle on the same 19 tasks solved 6 with Gemma 4 12B and 15, 15 and 16 with 31B. The two sizes also fail differently: 31B slips on the format of a call, while 12B runs long, loops and misses its edits. There is one 12B run.

**A race** ([Part 3](../3-RACE/WRITEUP.md)). RACE, the Rapid Agentic Coding Engine, runs three 31B engineers on one server and submits the first claimed fix. In every race run the server worked harder: 70 to 73 generated tokens per second against 31 to 32 for one agent. Each request was slower and tasks were not shorter. The race solved 7 of 28 attempts on tasks no single-agent run had solved, and lost 5 of 68 on tasks every single-agent run solved. Its score is not settled.

![G04 · RACE: three engineers, one server, first claim wins](figures/g04_race_design.png)

Notebooks: [12B](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4-12b) · [race v5.0](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-race) · [race v5.2](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-race52) · [race v5.3](https://www.kaggle.com/code/habanwer/4deva-race-s34-v53).

## 9 · What comes next: tool calls, Gemma 4 and MedGemma 2

Rejected calls are not spread evenly. They come later in a task, with more context, and they are longer.

![K05 · What failing calls have in common](figures/k05_failure_metadata.png)

| Median per call | Successful call | Arguments rejected |
|---|---|---|
| context | 7,918 tokens | 10,653 tokens |
| argument size | 72 characters | 272 characters |
| point in the task | 51% | 68% |

These are associations, not causes: edits are longer than reads and happen later by nature. They do say where to look next.

[MedGemma 2](https://research.google/blog/introducing-medgemma-2-our-most-capable-open-model-for-health-ai-developers/) is built on Gemma 4, adds medical tool calling, and comes in a 26B mixture-of-experts size and an E4B size. My tool-call measurements are on Gemma 4 31B and 12B coding tasks; whether they carry over is untested.

I had been practising for Gemma 4 before this competition. I fine-tuned MedGemma 1, MedGemma 1.5 and Gemma 3 to trace the left ventricle on echo frames, then moved the same task to Gemma 4 E4B and used its selectable image resolution. At 280 image tokens, training on 1,600 frames took 66 minutes, a third of the time at 1,120 tokens. On 200 test frames, 132 outputs formed a geometric contour, with a mean Dice of 0.71 on those. These are geometric results, not clinical ones. That holds for my MedGemma models too, until training is fully expanded.

What limits the next step is compute: GPU time, queues and the delays that come with them. The data to start from is already extracted: 21,874 coded tool calls and 22,353 coded replies from 27 runs, with no competition text in them.

## Limits

- 34 tasks from two repositories, run in my notebook sandbox, not on Kaggle's scorer.
- Three runs per agent show whether a difference repeats; they cannot measure a small score gain.
- The echo runs test image tracing, not tool calling. Their records are not part of this repository.

## Read further

- [Part 1 · Core](../1-Core/WRITEUP.md): hypotheses, tests and all ten figures.
- [Part 2 · Model](../2-Model/WRITEUP.md): 12B against 31B at the tool call.
- [Part 3 · RACE](../3-RACE/WRITEUP.md): the race design, versions and results.

- Notebooks: [Budget-Fit runs 19, 29, 31](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-bfng) · [v4 runs 20, 30, 32](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4).

Acknowledgements: [ACKNOWLEDGEMENTS](../ACKNOWLEDGEMENTS.md). All references: [REFERENCES](../REFERENCES.md).

Sources, links and terms of use: [CITATIONS-AND-DISCLAIMER](CITATIONS-AND-DISCLAIMER.md).
