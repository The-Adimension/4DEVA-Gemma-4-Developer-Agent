# Beyond the score: reading the logs behind a Gemma 4 gold medal

Shehab Anwer · The Adimension · 4DEVA

[GitHub](https://github.com/The-Adimension) · [Kaggle](https://www.kaggle.com/habanwer) · [Hugging Face](https://huggingface.co/ShehabAnwer) · [LinkedIn](https://www.linkedin.com/company/theadimension/) · [X](https://x.com/theadimension) · [Bluesky](https://bsky.app/profile/theadimension.bsky.social)

My agent finished 11th of 7,142 in [Google's Gemma 4 Developer Agent Competition](https://www.kaggle.com/competitions/gemma-4-developer-agent), with a private score of 0.20 and a gold medal. It is W. E. Henao's public [Budget-Fit](https://www.kaggle.com/code/verracodeguacas/gemma-4-agent-budget-fit-single-agent) agent with a few small changes of mine.

![Final private leaderboard row: rank 11, Shehab Anwer, score 0.20, gold medal, 11th of 7142 teams](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/kaggle/kaggle_leaderboard_row.png)

**Final private leaderboard row.** Rank 11 of 7,142 teams, score 0.20, gold medal.

*Source: Kaggle [leaderboard](https://www.kaggle.com/competitions/gemma-4-developer-agent/leaderboard), read 10 December 2026*

I submitted that same file twice. It scored 0.13 once and 0.20 once.

So the score could not tell me whether my changes did anything. The logs could.

I had learned to look there on an earlier project, [ATRIA-EchoTrace](https://github.com/The-Adimension/ATRIA-EchoTrace/blob/main/docs/architecture.md), where a library update left 324 of an adapter's 802 tensors unloaded and the model still drew plausible heart contours.

![Timeline from 23 September to 13 December: each stage of the work with its dates and runs, and the competition deadlines](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/kaggle/0_timeline.png)

**Timeline, 23 September to 13 December 2026.** Each stage of the work with its dates and runs, and the competition's deadlines.

*Run dates: each run's first and last trace timestamps (UTC) · Deadlines: [competition page](https://www.kaggle.com/competitions/gemma-4-developer-agent)*

**Read further**

- Annexes: [every notebook, and why](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/NOTEBOOKS.md) · [all resources](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/RESOURCES.md)
- Full reports: [Flagship](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/full_reports/Flagship/WRITEUP.md) · [Core](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/full_reports/Core/WRITEUP.md) · [Model](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/full_reports/Model/WRITEUP.md) · [RACE](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/full_reports/RACE/WRITEUP.md) · [Calls](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/full_reports/Calls/WRITEUP.md)

## How I worked

Every step went through the same loop.

![Five steps: calibrate, change, run, read, repeat, with the logs deciding the next change](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/kaggle/5_method.png)

## What I changed

![Where each agent came from: the hosts' sample, Budget-Fit, my own agents, v4 and RACE](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/kaggle/4_lineage.png)

| Setting | Budget-Fit | v4 (mine) |
|---|---|---|
| Thinking budget | 4,096 tokens | 2,048 tokens |
| Output limit | 8,192 tokens | 6,144 tokens |
| Fallback rule for rejected edits | no | yes |
| Rule on documentation examples | original | reworded |
| `get_code_subgraph` tool | available | removed |

The first and third came from things I had measured. The output limit follows from the thinking budget, and I have no evidence for the reworded rule. The prompt already forbids the removed tool, so my comparison agent drops it too.

For the thinking budget I also looked at [Ayush Thakur's local study](https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/746250) of 6 October: 50 of 129 tasks at 2,048 tokens and 48 at 4,096. That is a small difference, and Thakur kept 4,096. [Kai later reported](https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/764648) the opposite, that less thinking hurt.

To test the changes, I compared Budget-Fit and v4 over three runs each on the same 34 tasks from `fastapi` and `rich`, with Gemma 4 31B (`gemma-4-31b-it-qat-w4a16-ct`) on four L4 GPUs. The first run of each was in October, during the competition. The other two came after it closed, and I wrote down my predictions before looking at them.

## How an edit call breaks

![A tool call passes from model to server to harness to tool, and can fail at the server or at the harness](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/kaggle/6_call_path.png)

Gemma 4 writes a tool call as text, and opens and closes every string with a special token, `<|"|>`. Sometimes the closing token is missing, usually with a backtick sitting where it should be. The string then runs on, swallows the name of the next parameter, and the harness rejects the call because that parameter never arrived.

![Two edit calls side by side: one with every closing token, one where a backtick replaces it](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/kaggle/1_broken_call.png)

I saw this pattern in 190 of 194 rejected edit and write calls, and in 1 of 687 accepted ones.

I was not the first to see this. Pilkwang Kim [described it](https://pilkwangkim.github.io/posts/Gemma-4-Developer-Agent-Part-2-Measuring-an-Agent-While-Its-Evaluator-Moved/) in a blog post on 23 October. [joe_qrq described it](https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/756051) on 5 November, with the swallowed `old_string` and the repeating loop. [vLLM issue 71392](https://github.com/vllm-project/vllm/issues/71392) reported it on 2 December. [Kai (hank0123)](https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/764648) traced it on 3 December to backticks around argument values and the server's parser, and tried a one-line prompt fix; [Jason Krijgsman](https://www.kaggle.com/competitions/gemma-4-developer-agent/writeups/26000-graded-attempts-how-gemma-4-fails-and-a-l) wrote it up the same day. What I add is counts from my own runs, and a test of a different fix. The token-level replay is in [Token-Retrieval-Agent](https://github.com/The-Adimension/Token-Retrieval-Agent), and anyone can rerun it on Kaggle: [gemma4-deva-token-replay](https://www.kaggle.com/code/habanwer/gemma4-deva-token-replay).

Backticks in the code itself go with it too: 61 of 89 such calls were rejected, against 133 of 792 without them. Most rejected calls had none in their code, which fits Kai's finding that the model adds them around the value.

## What it costs

Often the model simply tries again with exactly the same call. Across nine runs it did this 127 times, and all 127 were rejected again.

The worst case was Budget-Fit on the task `fastapi_5624`. It sent the same broken call 22 times in a row until time ran out. v4 solved this task in all three of its runs.

![Timeline of 37 tool calls: six normal ones, then 31 rejected edits until the time limit](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/kaggle/2_repeat_loop.png)

**Budget-Fit run 31, `fastapi_5624`.** 37 tool calls: 6 ran normally, then 31 rejected edits, 22 of them the same call in a row, until the 8-minute cap.

*Data: the run's harness trace · Kaggle notebook [gemma4-deva-l3-s34-bfng](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-bfng), version 3*

The harness counted only 6 of these 37 calls, so the 28-call limit never stepped in. Kai reported this as well.

Most loops are shorter. Still, comparing runs of the same task, those with a rejected edit solved it less often on 9 tasks and more often on 1 (sign test p = 0.021, a test I chose after the runs).

## Did my fallback rule help?

The rule tells the model not to resend a rejected call, and to make the edit with a short Python script instead. This is what it did next after a rejected edit:

| Next step | Budget-Fit | v4 |
|---|---|---|
| Same call again | 54 times | 41 times |
| A changed edit call | 21 times | 14 times |
| A script | 0 times | 14 times |
| Something else, or nothing | 8 times | 4 times |

It helped in part. v4 did switch to a script, which Budget-Fit never did, and 16 of its 17 edits by script came after a rejected edit of that same file. But more than half the time it still resent the broken call, against the rule's own words.

## The thinking budget, and the score

![Six runs: v4 has no very long model calls and a steady two time-outs, while tasks solved overlap](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/kaggle/3_six_runs.png)

**Six runs, Budget-Fit against v4.** Model calls over 4,096 tokens, tasks stopped at the 8-minute cap, and tasks solved of 34, per run.

*Data: our run records (tables not published) · Kaggle notebooks [gemma4-deva-l3-s34-bfng](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-bfng) and [gemma4-deva-l3-s34-v4](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4), versions 1–3*

Halving the budget removed the very long model calls in every run. That matters under a clock: in Budget-Fit, all 13 task runs that timed out had a call over 3,000 tokens, against 10 of the 89 that finished. With v4, time-outs fell from 13 to 6 of 102 task runs, a drop that is not statistically significant (p = 0.070).

Tasks solved is another story. v4 comes out slightly ahead, but the difference is well within chance (sign test over tasks, p = 0.79). Even identical reruns of one notebook differ on 4 to 10 of the 34 tasks.

## Two side questions

**Does a smaller model do?** The same v4 agent on 19 tasks solved 6 with Gemma 4 12B, and 15, 15 and 16 with 31B. The two sizes also fail differently. 12B had none of its 26 edit calls rejected, but it loops and misses its edits. 31B sometimes writes a space or comma where the call format needs a colon, so the server finds no call at all; correcting that one character made 47 such replies readable. The harness then tells the agent its reply was cut off, which it was not. There is only one 12B run. [Full report](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/full_reports/Model/WRITEUP.md)

**Can three agents race?** I let three 31B agents share one server and submitted the first fix claimed. The server worked harder, and the race solved some tasks no single agent had, while losing others. The latest version solved 27 of 34 tasks in one run, but two identical runs of one version differ by 6 tasks, so its score is not settled. I planned it in October and submitted it only after the 2 December deadline: two late submissions scored 0.15 and 0.13 on the private leaderboard, within the range of v4's 0.13 and 0.20. [Full report](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/full_reports/RACE/WRITEUP.md)

## What I take from this

My changes altered the behaviour they were aimed at. I cannot show that they made the agent better at solving tasks.

If you write rules into an agent's prompt, check what the model actually did afterwards. And if you build on Gemma 4's tool calling, watch the closing token. [MedGemma 2](https://research.google/blog/introducing-medgemma-2-our-most-capable-open-model-for-health-ai-developers/) is built on Gemma 4 and adds medical tool calling. I have not tested whether any of this carries over, and that is what I would like to look at next. I already have 21,874 coded tool calls and 22,353 coded replies from 27 runs to start from: [what they show so far](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/full_reports/Calls/WRITEUP.md).

## Limits

These are 34 tasks from two repositories, run in my own notebooks and not on Kaggle's scorer. Three runs per agent can show that a behaviour repeats, but they cannot measure a small gain in score. The broken-token pattern was found after the runs, so it is a description and not a test.

## The certificate

![Kaggle certificate: Shehab Anwer, 11th of 7142 teams, gold medal, Gemma 4 Developer Agent Competition, 3 December 2026](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/kaggle/kaggle_gold_certificate.png)

**Kaggle certificate.** 11th of 7,142 teams, gold medal, Gemma 4 Developer Agent Competition, 3 December 2026.

## More

- Notebooks: [Budget-Fit runs](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-bfng) · [v4 runs](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4)
- The longer account: [the full flagship report](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/full_reports/Flagship/WRITEUP.md)
- All hypotheses and tests: [the Core report](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/full_reports/Core/WRITEUP.md)
- The call traces: [the Calls report](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/full_reports/Calls/WRITEUP.md)
- The edit-call mechanism and a recovery skill: [Token-Retrieval-Agent](https://github.com/The-Adimension/Token-Retrieval-Agent) · the token replay on Kaggle: [gemma4-deva-token-replay](https://www.kaggle.com/code/habanwer/gemma4-deva-token-replay)
- [Every notebook, and why](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/NOTEBOOKS.md) · [All resources and credits](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/RESOURCES.md)

Most of v4's prompt is Henao's, and Budget-Fit is itself built on the hosts' sample submission. The questions, experiments and agent designs are mine, and I approved every run and submission. I used Claude Code to write code, process the data and help draft this text. This is an independent competition entry, not a Google or Kaggle publication. Text and figures: CC BY 4.0.

---

**Shehab Anwer · The Adimension**
[GitHub](https://github.com/The-Adimension) · [Kaggle](https://www.kaggle.com/habanwer) · [Hugging Face](https://huggingface.co/ShehabAnwer) · [LinkedIn](https://www.linkedin.com/company/theadimension/) · [X](https://x.com/theadimension) · [Bluesky](https://bsky.app/profile/theadimension.bsky.social)

---

## Cite

```bibtex
@software{anwer_4deva_2026,
  author    = {Anwer, Shehab},
  title     = {4DEVA: Gemma 4 Developer Agent Competition. For Data-Evaluative Artifacts},
  year      = {2026},
  publisher = {The Adimension},
  url       = {https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent}
}
```

## What is not published

Task statements, repository code, test names and model replies are not published. The public Kaggle notebooks hold the run outputs, in each notebook's version history. The data tables, protocols and run records behind the numbers are not published. The scripts in each `analysis/` folder show how numbers and figures were made; they read those unpublished tables, so they do not all run on their own.

## Licences

Copyright 2026 Shehab Anwer - The Adimension. Code: Apache License 2.0 ([LICENSE](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/LICENSE)). Writeups and figures: CC BY 4.0 ([LICENSE-CC-BY-4.0.txt](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/LICENSE-CC-BY-4.0.txt)). Third-party material keeps its own licence: [NOTICE](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/NOTICE), [BUDGET-FIT-NOTICE](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/BUDGET-FIT-NOTICE.md).

This is an independent entry to a Kaggle competition. It is not a Google, Google DeepMind or Kaggle publication.
