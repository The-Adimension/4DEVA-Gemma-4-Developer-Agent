# 4DEVA & RACE · Part 3: Beyond scores: The Competition leads the RACE and my first gold medal

For Data-Evaluative Artifacts (4DEVA) @ Google DeepMind · The Gemma 4 Developer Agent Competition on Kaggle

*RACE: Rapid Agentic Coding Engine. Three Gemma 4 31B engineers on one server; the first claimed fix is submitted.*

![Overview: concept, implementation and outcome of the RACE report](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/full_reports/RACE/kaggle/00_overview.png)

## In short

- **The gold medal came from one zip drawn twice.** v4 scored 0.13 and 0.20 on the private board with identical bytes. The 0.20 placed the team 11th of 7,142; gold went to the top 24.
- **Single runs could not tell v4 from Budget-Fit** (24 against 23 of 34 tasks), so on 17 October the next step changed how the agent uses the server: three engineers racing on one Gemma 4 31B server. Part 1's reruns in December confirmed the tie (p = 0.79).
- **The race changes the server, every run.** 2.6-2.8 requests in flight and 70-73 generated tokens per wall-clock second, against 1 and 31-32 for the single agent; each request decodes about 18% slower.
- **It reaches tasks the single agent misses, at a cost.** On 7 tasks no single-agent run solved, the race solved 7 of 28 attempts; on 17 tasks every single-agent run solved, it lost 5 of 68.
- **Each version answered the run before it.** v5.3's three changes moved the markers they were written for, and v5.3 solved 27 of 34 tasks. The score is not settled: two identical v5.2 runs differ by 6 tasks.

## 1 · Beyond scores: where the gold medal leads the race after the competition

The race's engineer is v4, the agent behind the gold medal (section 3). The race was planned on 17 October and first run on 17-20 October (runs 22, 24 and 25). After the 2 December deadline it ran again (runs 26, 28 and 33, 5-8 December), and v5.2 was scored twice as a late submission.

![Final private leaderboard row: rank 11, Shehab Anwer, score 0.20, gold medal, 11th of 7142 teams](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/full_reports/RACE/kaggle/kaggle_leaderboard_row.png)

**Final private leaderboard row.** Rank 11 of 7,142 teams, score 0.20, gold medal.

*Source: Kaggle [leaderboard](https://www.kaggle.com/competitions/gemma-4-developer-agent/leaderboard), read 10 December 2026*

![Kaggle certificate: Shehab Anwer, 11th of 7142 teams, gold medal, Gemma 4 Developer Agent Competition, 3 December 2026](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/full_reports/RACE/kaggle/kaggle_gold_certificate.png)

**Kaggle certificate.** 11th of 7,142 teams, gold medal, Gemma 4 Developer Agent Competition, 3 December 2026.

| Submission | Bundle | Model | Public score | Private score | After the deadline |
|---|---|---|---|---|---|
| 56586418 | v1 | 31B | 0.05 | 0.03 | no |
| 56911218 | v2.1 | 31B | 0.06 | 0.12 | no |
| 57087615 | v4 | 31B | 0.17 | 0.13 | no |
| 57182692 | v4 | 31B | 0.18 | 0.20 | no |
| 59409626 | race v5.2 | 31B | 0.15 | 0.15 | yes |
| 59448123 | race v5.2 | 31B | 0.12 | 0.13 | yes |

| Board | Rank | Score | Teams |
|---|---|---|---|
| public | 1,139 | 0.18 | 7,142 teams |
| private | 11 | 0.20 | 7,142 teams |

- Submissions 57087615 and 57182692 are the same zip (SHA-256 `c5cc6599…`). The second draw is the team's private-leaderboard row.
- Kaggle's medal rule for competitions with 1,000 or more teams: gold for the top 10 + 0.2% (rounded down), which is the top 24 of 7,142.
- Meta Kaggle records the final leaderboard as verified (`FinalLeaderboardHasBeenVerified` = True, read 2026-12-06).
- Other teams saw the same spread: one unchanged zip drawn 12 times scored 0.12-0.18 privately ([discussion 764404](https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/764404)); every displayed score fits a board of 58 tasks, so one task is about 0.017 ([writeup 765064](https://www.kaggle.com/competitions/gemma-4-developer-agent/writeups/public-62-to-private-3346-29-identical-zip-rep)).

The race was scored only after the deadline. On the private board its two scores, 0.15 and 0.13, lie within the range of v4's two identical draws (0.13 and 0.20); on the public board both, 0.15 and 0.12, are below v4's 0.17 and 0.18.

## 2 · Why a race after v4

What the plan of 2026-10-17 drew on:
- v4's two public draws solved 10 and 11 of the board's 58 tasks (0.17 and 0.18); one draw varies by about 3 tasks, so only a change in the true rate was worth chasing.
- Model requests filled the agent's time: 7,537 s of request time in 7,628 s of agent time in run 20, decoded as one stream at about 35 tokens per second.
- Three independent runs solve more together than any one: runs 18, 19 and 20 together solved 28 tasks; the best of them, 24.

What the later runs confirmed:
- v4's changes did not move the score: p = 0.79 over three runs each against Budget-Fit ([Part 1](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/full_reports/Core/WRITEUP.md)).
- Identical reruns of one notebook differ on 4 to 10 of 34 tasks (Part 1, C02).
- The single agent keeps 0.98-0.99 requests in flight in runs 20, 23, 27, 30 and 32.
- 7 of the 34 tasks were solved in none of these five single-agent runs.

The plan drew the design from the first three points: concurrent requests on the same server cost less than running them one after another, and several attempts per task reach tasks a single attempt misses. Replayed from runs 18, 19 and 20, with the first submission winning, it predicted:

| Slowdown from sharing the server | v4 alone | Budget-Fit alone | v3 alone | Race of the three | Union of the three |
|---|---|---|---|---|---|
| 1.0 | 24 tasks | 23 tasks | 20 tasks | 27 tasks | 28 tasks |
| 1.2 | 22 tasks | 23 tasks | 20 tasks | 26 tasks | 28 tasks |
| 1.35 | 21 tasks | 22 tasks | 20 tasks | 26 tasks | 28 tasks |

## 3 · The design

- **Root:** a google-adk `ParallelAgent` with three lanes.
- **Lanes a, b, c:** a thin agent (thinking off, temperature 0.0, 1,024 output tokens) that calls its engineer once, runs a claim command, then submits.
- **Engineers a, b, c:** v4's prompt and 2,048-token thinking budget, each an `AgentTool`, at temperatures 0.2, 0.6 and 1.0. Engineers b and c work in git worktrees (`/workspace/.b`, `/workspace/.c`).
- **Claim:** an atomic `mkdir /tmp/race_claim`. For b and c, `/workspace` is reset and the worktree diff applied. The first claimed lane submits.
- **No claim:** at the time cap the harness grades `/workspace`, which is lane a's tree.

What is new against v4 and the public bundles we read: several copies of one engineer decode at once on the scorer's single server; the engineers run as `AgentTool`s, the way around a crash of a tool-calling `ParallelAgent` under the harness's compaction in google-adk 1.36; isolation by git worktrees inside `/workspace`; selection by the first finished claim, with no judge.

![G04 · RACE: three engineers, one server, first claim wins](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/full_reports/Flagship/kaggle/plain/g04_race_design.png)

**G04 · RACE: three engineers, one server, first claim wins.** Rapid Agentic Coding Engine. Race runs against single-agent runs on the same 34 tasks.

*Data: our run records (tables not published); RACE report (design and task groups) · CC BY 4.0*

## 4 · How each version answered the run before it

- **v5.0** (run 22): the first race; 8 minutes, 100 tool calls, 240 turns per task.
- **v5.1** (run 24): tool calls 100 → 200; never submit without a claim; a lane calls its engineer a second time, once, with CONTINUE. It answered run 22: 4 tasks hit the 100-call cap, one lane submitted an empty patch after a refused claim, and 11 of 47 engineer sessions ended with no status line.
- **v5.2** (runs 25, 26, 28; the late submissions): time 8 → 6.5 minutes; no second engineer call; no claim retry. It answered run 24: a projected 12.31 h for 120 tasks against the 12 h limit; the second engineer calls won 0 of 9 tasks; a retry could leak the claim lock.
- **v5.3** (run 33): engineer output limit 5,120 → 4,096 tokens; claim only on a DONE report; engineers b and c run their commands in their own worktree. It answered run 25: 3 engineer context overflows (27,649 + 5,120 > 32,768 tokens), 7 of 13 non-DONE reports followed by a claim, 42% of b and c test runs outside their worktree.

Each version's bundle is embedded in its notebook, listed under Notebooks below.

## 5 · Results

### 5.1 Run by run

![R01 · Each race version against the single agent, run by run](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/full_reports/RACE/kaggle/plain/r01_runs_by_version.png)

**R01 · Each race version against the single agent, run by run.** S34, 34 tasks per run, in time order. Runs 20-25 in October, 27-33 in December. One value per run; the race runs at 2.6-2.8 requests in flight against 1.0 for the single agent, and its context-window overflows fell from 6 (v5.2, run 28) to 1 (v5.3, run 33).

*Data: our run records (tables not published) · S34, 34 tasks per run · single agent: [gemma4-deva-l3-s34-v4](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4) and [gemma4-deva-l3-s34-v4ctl](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4ctl); race: [gemma4-deva-l3-s34-race](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-race), [gemma4-deva-l3-s34-race52](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-race52) and [4deva-race-s34-v53](https://www.kaggle.com/code/habanwer/4deva-race-s34-v53) · CC BY 4.0*

| Run | Version | Solved | At the time cap | No lane claimed | Context-window overflows | Requests in flight |
|---|---|---|---|---|---|---|
| 20 | v4 | 24 tasks | 2 tasks | — | 0 overflows | 0.99 requests |
| 23 | v4 | 23 tasks | 1 task | — | 0 overflows | 0.99 requests |
| 27 | v4 | 23 tasks | 1 task | — | 0 overflows | 0.98 requests |
| 30 | v4 | 22 tasks | 2 tasks | — | 0 overflows | 0.98 requests |
| 32 | v4 | 24 tasks | 2 tasks | — | 0 overflows | 0.99 requests |
| 22 | v5.0 | 26 tasks | 3 tasks | 5 tasks | 2 overflows | 2.77 requests |
| 25 | v5.2 | 26 tasks | 5 tasks | 5 tasks | 3 overflows | 2.66 requests |
| 28 | v5.2 | 20 tasks | 9 tasks | 9 tasks | 6 overflows | 2.64 requests |
| 33 | v5.3 | 27 tasks | 5 tasks | 5 tasks | 1 overflow | 2.78 requests |

| Pair (34 tasks) | Solved only by the first | Solved only by the second | Exact sign test p |
|---|---|---|---|
| run 22 (v5.0) against run 23 (v4), same day | 6 tasks | 3 tasks | 0.51 |
| run 33 (v5.3) against run 28 (v5.2), fixed before the run | 7 tasks | 0 tasks | 0.016 |
| run 33 (v5.3) against run 25 (v5.2) | 4 tasks | 3 tasks | 1.00 |
| run 25 against run 28 (v5.2, identical notebook) | 6 tasks | 0 tasks | 0.031 |
| run 23 against run 27 (v4, identical notebook) | 2 tasks | 2 tasks | 1.00 |

Context-window overflows are requests the server refused because prompt and output limit exceeded the 32,768-token window (HTTP 400).

### 5.2 Two ways to more tokens per second

![R05 · Two ways to more tokens per second](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/full_reports/RACE/kaggle/plain/r05_server_use.png)

**R05 · Two ways to more tokens per second.** Same server, 4x L4, vLLM 0.19.1. A smaller model (12B, at most one request in flight) and three concurrent 31B engineers (2.6-2.8 in flight) both about double the tokens per wall-clock second. Each race request decodes slower than a single 31B request; 12B's requests decode faster.

*Data: our run records (tables not published) · S34 runs; run 21 (12B, [gemma4-deva-l3-s34-v4-12b](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4-12b)) reached 19 of 34 tasks · CC BY 4.0*

| Measure | 31B single agent (5 runs) | 12B single agent (run 21) | 31B race (4 runs) |
|---|---|---|---|
| requests in flight, mean | 0.98-0.99 requests | 0.90 requests | 2.64-2.78 requests |
| generated tokens per wall-clock second | 31.1-32.2 tokens/s | 62.1 tokens/s | 70.2-73.4 tokens/s |
| generated tokens per second of request time | 33.5-33.9 tokens/s | 70.2 tokens/s | 27.3-27.9 tokens/s |
| mean wall-clock time per task, S34 runs | 212.8-247.2 s | — | 248.6-262.0 s |
| tasks solved | 22-24 of 34 | 6 of 19 | 20-27 of 34 |

"Rapid" is the server's throughput: each race request decodes about 18% slower than a single-agent request, and tasks are not shorter.

### 5.3 Where the race adds (exploratory)

![R02 · The race solves more of the tasks the single agent rarely solves](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/full_reports/RACE/kaggle/plain/r02_where_the_race_adds.png)

**R02 · The race solves more of the tasks the single agent rarely solves.** Tasks grouped by how many of the 5 single-agent runs solved them. Per task, race share higher on 11 tasks, lower on 6; exact sign test p = 0.33. Exploratory: chosen after the runs; versions and dates differ between runs.

*Data: our run records (tables not published) · S34, 34 tasks per run · single agent: [gemma4-deva-l3-s34-v4](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4) and [gemma4-deva-l3-s34-v4ctl](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4ctl); race: [gemma4-deva-l3-s34-race](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-race), [gemma4-deva-l3-s34-race52](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-race52) and [4deva-race-s34-v53](https://www.kaggle.com/code/habanwer/4deva-race-s34-v53) · CC BY 4.0*

| Tasks grouped by single-agent runs that solved them | Tasks | Single-agent solves | Race solves |
|---|---|---|---|
| 0 of 5 | 7 tasks | 0 of 35 | 7 of 28 |
| 1 of 5 | 1 task | 1 of 5 | 2 of 4 |
| 2 of 5 | 2 tasks | 4 of 10 | 4 of 8 |
| 3 of 5 | 2 tasks | 6 of 10 | 8 of 8 |
| 4 of 5 | 5 tasks | 20 of 25 | 15 of 20 |
| 5 of 5 | 17 tasks | 85 of 85 | 63 of 68 |

Per task, the race's share is higher on 11 tasks and lower on 6 (p = 0.33); the grouping was chosen after the runs. Of the 7 tasks no single-agent run solved, the race solved `fastapi_14616` (1 of 4 runs), `rich_3521`, `rich_4075` and `rich_4079` (2 of 4 each). Three of those four failed in all six runs of Part 1.

### 5.4 v5.3's markers

![R03 · v5.3's three changes move the markers they were written for](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/full_reports/RACE/kaggle/plain/r03_v53_markers.png)

**R03 · v5.3's three changes move the markers they were written for.** Race runs on S34. v5.3: engineer output limit 4,096 (was 5,120), claim only on a DONE report, b and c commands in their worktree. Counts per run; one v5.3 run. Run 25 values match those recorded before v5.3 was built (7 of 13, 42%, 9 of 44).

*Data: our run records (tables not published) · S34, 34 tasks per run · [gemma4-deva-l3-s34-race](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-race), [gemma4-deva-l3-s34-race52](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-race52) and [4deva-race-s34-v53](https://www.kaggle.com/code/habanwer/4deva-race-s34-v53) · CC BY 4.0*

| Marker | Run 22 (v5.0) | Run 25 (v5.2) | Run 28 (v5.2) | Run 33 (v5.3) |
|---|---|---|---|---|
| claims after a non-DONE report | 6 of 10 lanes | 7 of 13 lanes | 13 of 19 lanes | 0 of 7 lanes |
| b and c test runs outside the worktree | 2 of 355 runs | 137 of 327 runs | 128 of 297 runs | 1 of 372 runs |
| engineer reports cut off as tool-call text | 7 of 47 reports | 9 of 44 reports | 11 of 46 reports | 7 of 44 reports |
| context-window overflows | 2 overflows | 3 overflows | 6 overflows | 1 overflow |

### 5.5 Which engineer wins

![R04 · All three engineers win tasks; the low-temperature engineer wins most](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/full_reports/RACE/kaggle/plain/r04_winners_by_lane.png)

**R04 · All three engineers win tasks; the low-temperature engineer wins most.** Winning lane per task (first CLAIMED). With no claim, the harness grades lane a's tree at the time cap.

*Data: our run records (tables not published) · S34, 34 tasks per run · [gemma4-deva-l3-s34-race](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-race), [gemma4-deva-l3-s34-race52](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-race52) and [4deva-race-s34-v53](https://www.kaggle.com/code/habanwer/4deva-race-s34-v53) · CC BY 4.0*

| Winning lane | Run 22 | Run 25 | Run 28 | Run 33 |
|---|---|---|---|---|
| lane a, temperature 0.2 | 17 tasks | 15 tasks | 15 tasks | 14 tasks |
| lane b, temperature 0.6 | 7 tasks | 10 tasks | 7 tasks | 8 tasks |
| lane c, temperature 1.0 | 5 tasks | 4 tasks | 3 tasks | 7 tasks |
| no lane claimed | 5 tasks | 5 tasks | 9 tasks | 5 tasks |

Each engineer has its own temperature and its own prompt, so the two cannot be separated; per-engineer failure rates:

![K07 · Temperature and context fill](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/full_reports/RACE/kaggle/plain/k07_temperature_and_context_fill.png)

**K07 · Temperature and context fill.** Left: each race worker runs at its own temperature and with its own prompt; the two cannot be separated. Runs 22, 24-26, 28, 33. Right: bins with fewer than 50 calls are left out.

*Data: our run records (tables not published) · runs 03, 06–14 and 17–33 · CC BY 4.0*

The requests the server refused, run by run, and the failure rate by server load:

![K08 · Server load and server rejections](https://raw.githubusercontent.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/main/full_reports/RACE/kaggle/plain/k08_server_load_and_rejections.png)

**K08 · Server load and server rejections.** Left: KV cache stayed under 20% at 99.9% of calls; bins with fewer than 50 calls are left out. Right: in runs 22, 24-26, 28 and 33 the counts equal the context-window overflows found in the logs; run 21's one rejection was not traced to its cause.

*Data: our run records (tables not published) · runs 03, 06–14 and 17–33 · CC BY 4.0*

### 5.6 Runtime on the hard tasks

| Measure | Run 24 (v5.1, 8 min) | Run 26 (v5.2, 6.5 min) |
|---|---|---|
| solved | 0 of 17 tasks | 0 of 17 tasks |
| at the time cap | 7 of 17 tasks | 6 of 17 tasks |
| projected time for 120 tasks, with 657 s startup | 12.31 h | 10.05 h |

H17 is 17 public tasks that no earlier configuration solved, used only to time a bundle. The gates set before the runs: at most 25% of tasks at the time cap (met in neither run) and at most 11 h for 120 tasks (met by run 26).

## 6 · What the race shows

1. **It changes how the server is used, every time.** 2.6-2.8 requests in flight and more than twice the generated tokens per wall-clock second in all four race runs, each request about 18% slower. This is the only effect that holds in every run.
2. **It reaches tasks one agent misses, at some cost on tasks one agent always solves.** The overall difference is not significant (p = 0.33).
3. **Its failures sit in the race machinery, and v5.3 moved them.** Overflows, claims after non-DONE reports and test runs outside the worktree all fall in run 33, each to 0-1. Cut-off engineer reports do not change; no v5.3 change targeted them.
4. **The score is not settled.** v5.3's 27 against run 28's 20 passes the test fixed before the run, but run 28 is itself 6 below its identical twin, and against run 25 v5.3 shows no difference.

## Links across 4DEVA

- [Part 1 · Core](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/full_reports/Core/WRITEUP.md): v4, the engineer of every lane, and the rerun noise measured there.
- [Part 2 · Model](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/full_reports/Model/WRITEUP.md): the 12B route to more tokens per second, and how 31B fails at the tool call.


## Limits

- One run of v5.3; two runs of v5.2 that differ by 6 tasks.
- Race and single agent also differ in time, call and turn limits and in server settings; effects are of the design as a whole, not of parallelism alone.
- 34 tasks from two repositories, in the notebook sandbox; the race's leaderboard scores come from submissions after the deadline.
- A protocol with three runs per arm was drafted and has not been run.

## Notebooks

All public on Kaggle (checked 2026-12-09).

- [gemma4-deva-l3-s34-race](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-race): race v5.0, version 1 = run 22.
- [gemma4-deva-l3-h17-race](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-h17-race): race v5.1 on H17, version 1 = run 24.
- [gemma4-deva-l3-s34-race52](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-race52): race v5.2, versions 1 and 2 = runs 25 and 28.
- [gemma4-deva-l3-h17-race52](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-h17-race52): race v5.2 on H17, version 1 = run 26.
- [4deva-race-s34-v53](https://www.kaggle.com/code/habanwer/4deva-race-s34-v53): race v5.3, version 1 = run 33.
- [gemma4-deva-l3-s34-v4ctl](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4ctl): v4 on the race's server settings, versions 1 and 2 = runs 23 and 27.
- [gemma4-deva-l3-s34-v4](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4): v4, versions 1, 2 and 3 = runs 20, 30 and 32.

## Citations, licences and disclaimer

### How to cite

Anwer S. *4DEVA & RACE · Part 3: Beyond scores: The Competition leads the RACE and my first gold medal.* Data-Evaluative Artifacts (4DEVA), The Adimension; 2026. <https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent>

### References

Competition, leaderboard and model

1. Markowitz E, Perozzi B, Rózemberczki B, et al. *Google - The Gemma 4 Developer Agent Competition*. Kaggle; 2026. Host: Google DeepMind; sponsor: Google LLC. <https://www.kaggle.com/competitions/gemma-4-developer-agent>
2. Official Competition Rules. <https://www.kaggle.com/competitions/gemma-4-developer-agent/rules>
3. Kaggle. Competition leaderboard, public and private. <https://www.kaggle.com/competitions/gemma-4-developer-agent/leaderboard> (read 2026-12-05)
4. Kaggle. *Meta Kaggle*, `Competitions.csv`; Apache 2.0. <https://www.kaggle.com/datasets/kaggle/meta-kaggle> (row read 2026-12-06)
5. Kaggle. *Progression System: Competitions* (medal thresholds). <https://www.kaggle.com/progression/competitions> (read 2026-12-07)
6. Google. *Gemma 4*, `gemma-4-31b-it-qat-w4a16-ct`, version 2. Kaggle Models; Apache 2.0. <https://www.kaggle.com/models/google/gemma-4/other/gemma-4-31b-it-qat-w4a16-ct/2>
7. Kaggle (`metric`). *Gemma 4 Developer Agent Wheelhouse*. Kaggle Dataset; licence shown: Unknown. <https://www.kaggle.com/datasets/metric/gemma-4-developer-agent-wheelhouse>

Notebooks and code by others

8. Henao WE. *Gemma 4 Agent: Budget-Fit Single Agent*. Kaggle Notebook; 2026; Apache 2.0. The parent of v4, the engineer of every lane. <https://www.kaggle.com/code/verracodeguacas/gemma-4-agent-budget-fit-single-agent>
9. Holbrook R. *Getting Started - Gemma 4 Developer Agent*. Kaggle Notebook; 2026; Apache 2.0. Our install cell follows its steps. <https://www.kaggle.com/code/ryanholbrook/getting-started-gemma-4-developer-agent>

Community reports cited

10. ghaisank. Discussion 764404 (one unchanged zip, 12 draws). <https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/764404>
11. f0909172434. Writeup 765064 (58 tasks per board). <https://www.kaggle.com/competitions/gemma-4-developer-agent/writeups/public-62-to-private-3346-29-identical-zip-rep>

Software (versions as run)

12. google-adk 1.36.1 (`ParallelAgent`, `AgentTool`); Apache Software License. <https://pypi.org/project/google-adk/1.36.1/>
13. vLLM 0.19.1; Apache-2.0. <https://pypi.org/project/vllm/0.19.1/>
14. swegemma 0.2.11 and adk-submission 0.2.13: the hosts' harness, from the wheelhouse (reference 7).
15. Figures: matplotlib. Sign tests: exact binomial.

Licences

16. Apache Software Foundation. *Apache License, Version 2.0*. <https://www.apache.org/licenses/LICENSE-2.0>
17. Creative Commons. *Attribution 4.0 International (CC BY 4.0)*. <https://creativecommons.org/licenses/by/4.0/>

### Our notebooks on Kaggle

All public (checked with `kaggle kernels pull -m` on 2026-12-09).

| Notebook | Version | Run | Agent | Task set |
|---|---|---|---|---|
| [gemma4-deva-l3-s34-race](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-race) | 1 | run 22 | race v5.0 | S34 |
| [gemma4-deva-l3-h17-race](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-h17-race) | 1 | run 24 | race v5.1 | H17 |
| [gemma4-deva-l3-s34-race52](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-race52) | 1 | run 25 | race v5.2 | S34 |
| [gemma4-deva-l3-h17-race52](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-h17-race52) | 1 | run 26 | race v5.2 | H17 |
| [gemma4-deva-l3-s34-race52](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-race52) | 2 | run 28 | race v5.2 | S34 |
| [4deva-race-s34-v53](https://www.kaggle.com/code/habanwer/4deva-race-s34-v53) | 1 | run 33 | race v5.3 | S34 |
| [gemma4-deva-l3-s34-v4ctl](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4ctl) | 1 | run 23 | v4 | S34 |
| [gemma4-deva-l3-s34-v4ctl](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4ctl) | 2 | run 27 | v4 | S34 |
| [gemma4-deva-l3-s34-v4](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4) | 1 | run 20 | v4 | S34 |
| [gemma4-deva-l3-s34-v4](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4) | 2 | run 30 | v4 | S34 |
| [gemma4-deva-l3-s34-v4](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4) | 3 | run 32 | v4 | S34 |
| [gemma4-deva-l3-s34-v4-12b](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4-12b) | 1 | run 21 | v4 on 12B | S34 |

Each run's notebook and outputs are in the version history of the notebooks above.

### Licences of this part

| Material | Licence |
|---|---|
| text, figures and tables | CC BY 4.0 |
| code (`analysis/*.py`) and race bundles | Apache 2.0 |
| Gemma 4 weights (not included) | Apache 2.0 |
| Budget-Fit text inside v4 and the engineers' prompt | Apache 2.0 (W. E. Henao) |
| competition data (not included) | competition rules (reference 2) |

Copyright 2026 Shehab Anwer, The Adimension, for everything not listed as third-party material.

Licence texts and notices: [LICENSE](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/LICENSE) (Apache 2.0), [LICENSE-CC-BY-4.0.txt](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/LICENSE-CC-BY-4.0.txt), [NOTICE](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/NOTICE) and [BUDGET-FIT-NOTICE](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/BUDGET-FIT-NOTICE.md). The `kaggle/` folder of this part carries copies.

### Disclaimer

- 4DEVA is an independent entry to a Kaggle competition hosted by Google DeepMind and sponsored by Google LLC. It is not a Google, Google DeepMind or Kaggle publication.
- Task statements, repository code, test names and model replies are not in this repository. The public Kaggle notebooks hold the run outputs, in each notebook's version history.
- Tasks solved are the scorer's results in our notebook runs. Leaderboard scores are Kaggle's; the race's two submissions were scored after the deadline of 2 December 2026.
- The concept, research questions, experiment design and agent designs are the author's, and the author directed and approved every run and submission. Claude Code (Anthropic) was used under the author's direction to write and change code for the runs and agents, and to extract, structure and check the data behind the reported analysis.

### Acknowledgements and full references

[ACKNOWLEDGEMENTS](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/ACKNOWLEDGEMENTS.md) · [REFERENCES](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent/blob/main/REFERENCES.md)
