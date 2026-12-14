# The runs behind the solution writeup

Every run of the 4DEVA work on the Gemma 4 Developer Agent Competition, 27 September to 8 December 2026: 33 runs in 27 public Kaggle notebooks. Companion to the Kaggle solution writeup *From Budget-Fit to v4: four edits and the logs behind them*.

Task checks (runs 01, 02, 04, 05, 15 and 16) ran the test suite on an empty patch and on the reference patch, with no agent. "Tasks solved" is the scorer's result in my notebook run.

| Run | Started (UTC) | Agent | What changed | Tasks run | Tasks solved | Notebook |
|---|---|---|---|---|---|---|
| 01 | 27 Sep | no agent | task check: empty patch | 8 tasks | 1 task | [gemma4-deva-diag-l0](https://www.kaggle.com/code/habanwer/gemma4-deva-diag-l0) |
| 02 | 27 Sep | no agent | task check: reference patch | 8 tasks | 5 tasks | [gemma4-deva-diag-l0g](https://www.kaggle.com/code/habanwer/gemma4-deva-diag-l0g) |
| 03 | 27 Sep | v1 | first GPU run | 2 tasks | 1 task | [gemma4-deva-diag-l1](https://www.kaggle.com/code/habanwer/gemma4-deva-diag-l1) |
| 04 | 28 Sep | no agent | task check: empty patch | 14 tasks | 0 tasks | [gemma4-deva-l2cand-base](https://www.kaggle.com/code/habanwer/gemma4-deva-l2cand-base) |
| 05 | 28 Sep | no agent | task check: reference patch | 14 tasks | 9 tasks | [gemma4-deva-l2cand-gold](https://www.kaggle.com/code/habanwer/gemma4-deva-l2cand-gold) |
| 06 | 28 Sep | v1 | baseline | 10 tasks | 2 tasks | [gemma4-deva-l2a](https://www.kaggle.com/code/habanwer/gemma4-deva-l2a) |
| 07 | 28 Sep | v2 | coder and read-only analyser, new prompts, no skills | 10 tasks | 2 tasks | [gemma4-deva-l2c](https://www.kaggle.com/code/habanwer/gemma4-deva-l2c) |
| 08 | 28 Sep | v1 | temperature 1.0 | 10 tasks | 1 task | [gemma4-deva-l2b](https://www.kaggle.com/code/habanwer/gemma4-deva-l2b) |
| 09 | 7 Oct | v2 | edit-recovery rule | 10 tasks | 3 tasks | [gemma4-deva-l2d](https://www.kaggle.com/code/habanwer/gemma4-deva-l2d) |
| 10 | 7 Oct | v2 | small-edits rule | 10 tasks | 4 tasks | [gemma4-deva-l2e](https://www.kaggle.com/code/habanwer/gemma4-deva-l2e) |
| 11 | 7 Oct | v2 | analyser call cap | 10 tasks | 3 tasks | [gemma4-deva-l2f](https://www.kaggle.com/code/habanwer/gemma4-deva-l2f) |
| 12 | 7 Oct | v2 | rerun on a rebuilt harness | 10 tasks | 3 tasks | [gemma4-deva-l2c2](https://www.kaggle.com/code/habanwer/gemma4-deva-l2c2) |
| 13 | 7 Oct | v2.1 | get_code_subgraph removed | 10 tasks | 4 tasks | [gemma4-deva-l2g](https://www.kaggle.com/code/habanwer/gemma4-deva-l2g) |
| 14 | 7 Oct | v2.1 | thinking on, 2,048 tokens; output 8,192 | 10 tasks | 3 tasks | [gemma4-deva-l2t](https://www.kaggle.com/code/habanwer/gemma4-deva-l2t) |
| 15 | 10 Oct | no agent | task check: empty patch | 60 tasks | 0 tasks | [gemma4-deva-l0-baseline-s40h20](https://www.kaggle.com/code/habanwer/gemma4-deva-l0-baseline-s40h20) |
| 16 | 10 Oct | no agent | task check: reference patch | 60 tasks | 51 tasks | [gemma4-deva-l0-gold-s40h20](https://www.kaggle.com/code/habanwer/gemma4-deva-l0-gold-s40h20) |
| 17 | 10 Oct | v3 | new prompt, thinking on, no skills | 5 tasks | 4 tasks | [gemma4-deva-l1-smoke-v3](https://www.kaggle.com/code/habanwer/gemma4-deva-l1-smoke-v3) |
| 18 | 10 Oct | v3 | new prompt, thinking on, no skills | 34 tasks | 21 tasks | [gemma4-deva-l3-s34-v3](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v3) |
| 19 | 10 Oct | Budget-Fit | public bundle without get_code_subgraph | 34 tasks | 23 tasks | [gemma4-deva-l3-s34-bfng](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-bfng) |
| 20 | 11 Oct | v4 | thinking 2,048, output 6,144, two prompt edits | 34 tasks | 24 tasks | [gemma4-deva-l3-s34-v4](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4) |
| 21 | 14 Oct | v4 | Gemma 4 12B | 19 tasks | 6 tasks | [gemma4-deva-l3-s34-v4-12b](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4-12b) |
| 22 | 17 Oct | race v5.0 | 3 engineers, new prompts, temperatures 0.2/0.6/1.0 | 34 tasks | 26 tasks | [gemma4-deva-l3-s34-race](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-race) |
| 23 | 17 Oct | v4 | GPU memory share 0.9, compaction interval 15 | 34 tasks | 23 tasks | [gemma4-deva-l3-s34-v4ctl](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4ctl) |
| 24 | 17 Oct | race v5.1 | new prompts, 200 calls, 300 turns | 17 tasks | 0 tasks | [gemma4-deva-l3-h17-race](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-h17-race) |
| 25 | 20 Oct | race v5.2 | new prompts, time limit 6.5 min | 34 tasks | 26 tasks | [gemma4-deva-l3-s34-race52](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-race52) |
| 26 | 5 Dec | race v5.2 | new prompts, time limit 6.5 min | 17 tasks | 0 tasks | [gemma4-deva-l3-h17-race52](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-h17-race52) |
| 27 | 6 Dec | v4 | unchanged rerun of run 23 | 34 tasks | 23 tasks | [gemma4-deva-l3-s34-v4ctl](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4ctl) |
| 28 | 6 Dec | race v5.2 | unchanged rerun of run 25 | 34 tasks | 20 tasks | [gemma4-deva-l3-s34-race52](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-race52) |
| 29 | 7 Dec | Budget-Fit | unchanged rerun of run 19 | 34 tasks | 22 tasks | [gemma4-deva-l3-s34-bfng](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-bfng) |
| 30 | 7 Dec | v4 | unchanged rerun of run 20 | 34 tasks | 22 tasks | [gemma4-deva-l3-s34-v4](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4) |
| 31 | 8 Dec | Budget-Fit | unchanged rerun of run 19 | 34 tasks | 20 tasks | [gemma4-deva-l3-s34-bfng](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-bfng) |
| 32 | 8 Dec | v4 | unchanged rerun of run 20 | 34 tasks | 24 tasks | [gemma4-deva-l3-s34-v4](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4) |
| 33 | 8 Dec | race v5.3 | engineer output 4,096, DONE-only claims, worktree commands | 34 tasks | 27 tasks | [4deva-race-s34-v53](https://www.kaggle.com/code/habanwer/4deva-race-s34-v53) |

Data: our run records (tables not published) · CC BY 4.0
