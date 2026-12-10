# Annex A · Every notebook, and why

[Back to the writeup](README.md)

38 Kaggle notebooks for this competition: 29 public, 9 private. Each line says what the notebook asked, usually because of what the one before showed. Private notebooks cannot be opened by readers; several hold competition data.

## Can the tests be trusted?

- **27 Sep** · [`gemma4-deva-diag-l0`](https://www.kaggle.com/code/habanwer/gemma4-deva-diag-l0): Run the test tasks with no change at all. A usable task must fail.
- **27 Sep** · [`gemma4-deva-diag-l0g`](https://www.kaggle.com/code/habanwer/gemma4-deva-diag-l0g): Run them with the correct fix. A usable task must pass.
- **27 Sep** · [`gemma4-deva-diag-l1`](https://www.kaggle.com/code/habanwer/gemma4-deva-diag-l1): First GPU run of my first agent, v1.
- **28 Sep** · [`gemma4-deva-l2cand-base`](https://www.kaggle.com/code/habanwer/gemma4-deva-l2cand-base): Only half the first tasks were usable, so check 14 more with no change.
- **28 Sep** · [`gemma4-deva-l2cand-gold`](https://www.kaggle.com/code/habanwer/gemma4-deva-l2cand-gold): The same 14 with the correct fix.

## One change at a time

- **28 Sep** · [`gemma4-deva-l2a`](https://www.kaggle.com/code/habanwer/gemma4-deva-l2a): Baseline for v1 on 10 usable tasks: many repeated calls, no test runs.
- **28 Sep** · [`gemma4-deva-l2c`](https://www.kaggle.com/code/habanwer/gemma4-deva-l2c): So try a new design, v2: a coder plus a read-only analyzer.
- **28 Sep** · [`gemma4-deva-l2b`](https://www.kaggle.com/code/habanwer/gemma4-deva-l2b): Does a higher temperature stop the repeating? It made edits fail far more often.
- **7 Oct** · [`gemma4-deva-l2d`](https://www.kaggle.com/code/habanwer/gemma4-deva-l2d): v2 plus one rule for recovering from failed edits.
- **7 Oct** · [`gemma4-deva-l2e`](https://www.kaggle.com/code/habanwer/gemma4-deva-l2e): v2 plus one rule to keep edits small.
- **7 Oct** · [`gemma4-deva-l2f`](https://www.kaggle.com/code/habanwer/gemma4-deva-l2f): v2 with a limit on the analyzer.
- **7 Oct** · [`gemma4-deva-l2c2`](https://www.kaggle.com/code/habanwer/gemma4-deva-l2c2): The harness had changed, so rerun v2 unchanged to separate that from the rules.
- **7 Oct** · [`gemma4-deva-l2g`](https://www.kaggle.com/code/habanwer/gemma4-deva-l2g): Remove one unused graph tool. This became v2.1, my second submission.
- **7 Oct** · [`gemma4-deva-l2t`](https://www.kaggle.com/code/habanwer/gemma4-deva-l2t): Turn thinking on: far fewer repeats, but 8 of 10 tasks ran out of time.

## Against a public agent

- **10 Oct** · [`gemma4-deva-l0-baseline-s40h20`](https://www.kaggle.com/code/habanwer/gemma4-deva-l0-baseline-s40h20): Ten tasks are too few. Check a larger set with no change.
- **10 Oct** · [`gemma4-deva-l0-gold-s40h20`](https://www.kaggle.com/code/habanwer/gemma4-deva-l0-gold-s40h20): And with the correct fix. 51 tasks were usable.
- **10 Oct** · [`gemma4-deva-l1-smoke-v3`](https://www.kaggle.com/code/habanwer/gemma4-deva-l1-smoke-v3): Short trial of v3, with a new prompt and thinking on.
- **10 Oct** · [`gemma4-deva-l3-s34-v3`](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v3): v3 on 34 tasks.
- **10 Oct, 7 and 8 Dec** · [`gemma4-deva-l3-s34-bfng`](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-bfng): The public Budget-Fit on the same tasks. It did better than v3, so I built on it. The later versions are unchanged reruns.
- **11 Oct, 7 and 8 Dec** · [`gemma4-deva-l3-s34-v4`](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4): Budget-Fit with my changes: v4, the gold submission. The later versions are unchanged reruns.

## Beyond the submission

- **14 Oct** · [`gemma4-deva-l3-s34-v4-12b`](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4-12b): Would the smaller 12B model do?
- **17 Oct** · [`gemma4-deva-l3-s34-race`](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-race): Can three agents sharing one server do better? RACE v5.0.
- **17 Oct, 6 Dec** · [`gemma4-deva-l3-s34-v4ctl`](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4ctl): v4 on the same server settings, so the race has a fair comparison.
- **17 Oct** · [`gemma4-deva-l3-h17-race`](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-h17-race): The race on 17 held-back tasks, v5.1: none solved and too slow.
- **20 Oct, 6 Dec** · [`gemma4-deva-l3-s34-race52`](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-race52): New prompts and a shorter time limit, v5.2. Rerun later to see if it repeats.
- **5 Dec** · [`gemma4-deva-l3-h17-race52`](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-h17-race52): v5.2 on the held-back tasks again.
- **8 Dec** · [`4deva-race-s34-v53`](https://www.kaggle.com/code/habanwer/4deva-race-s34-v53): Three changes based on the v5.2 records.

## Looking inside the failures

- **8 Dec** · `gemma4-deva-s2-probe-12b` (private): Replay recorded requests to the 12B model to study its failures.
- **8 Dec** · [`gemma4-deva-s2-runway`](https://www.kaggle.com/code/habanwer/gemma4-deva-s2-runway): Rebuild the earlier findings from the notebooks they came from, with file checks.
- **8 Dec** · [`gemma4-deva-s2-playground-check`](https://www.kaggle.com/code/habanwer/gemma4-deva-s2-playground-check): Can four Gemma 4 sizes be run side by side?
- **9 Dec** · `gemma4-deva-s2-replay-a` (private): Re-read recorded 12B and 31B replies with the server's own parser.
- **9 Dec** · `gemma4-deva-s2-replay-b` (private): Do other sampling settings or a loop stop help 12B?
- **9 Dec** · `gemma4-deva-s2-replay-b-31b` (private): The same question for 31B.
- **9 Dec** · `gemma4-deva-s2-parse-trace` (private): Follow a tool call through tokenizer, template and parser.
- **10 Dec** · `gemma4-deva-s2-search-kraig` (private): Can code search or a code graph find the file that needs fixing?
- **10 Dec** · `gemma4-deva-s2-embed-search` (private): Would EmbeddingGemma 2 give the search tool the encoder it lacks?
- **10 Dec** · `gemma4-deva-s2-kraig-v2` (private): An improved code graph, measured on all public tasks.

## Housekeeping

- **9 Dec** · `gemma4-deva-version-test` (private): Which version of a notebook does Kaggle attach as input?
