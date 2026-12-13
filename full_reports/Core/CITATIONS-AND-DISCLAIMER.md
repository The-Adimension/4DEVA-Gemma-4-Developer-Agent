# 4DEVA & Core · Part 1: citations, licences and disclaimer

For Data-Evaluative Artifacts (4DEVA) @ Google DeepMind · The Gemma 4 Developer Agent Competition on Kaggle

## How to cite

Anwer S. *4DEVA & Core · Part 1: Into the logs: erratic paths towards harness experimentation with Gemma and open models.* Data-Evaluative Artifacts (4DEVA), The Adimension; 2026. <https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent>

## References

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

## Our notebooks on Kaggle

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

## Licences of this part

| Material | Licence |
|---|---|
| text, figures and tables | CC BY 4.0 |
| code (`analysis/*.py`) | Apache 2.0 |
| Gemma 4 weights (not included) | Apache 2.0 |
| Budget-Fit files inside the control and v4 | Apache 2.0 (W. E. Henao) |
| competition data (not included) | competition rules (reference 4) |

Copyright 2026 Shehab Anwer, The Adimension, for everything not listed as third-party material.

Licence texts and notices: [LICENSE](../../LICENSE) (Apache 2.0), [LICENSE-CC-BY-4.0.txt](../../LICENSE-CC-BY-4.0.txt), [NOTICE](../../NOTICE) and [BUDGET-FIT-NOTICE](../../BUDGET-FIT-NOTICE.md). The `kaggle/` folder of this part carries copies.

## Disclaimer

- 4DEVA is an independent entry to a Kaggle competition hosted by Google DeepMind and sponsored by Google LLC. It is not a Google, Google DeepMind or Kaggle publication.
- Task statements, repository code, test names and model replies are not in this repository. The public Kaggle notebooks hold the run outputs, in each notebook's version history.
- Results are measured on 34 tasks from two repositories, in the notebook sandbox. Tasks solved are the scorer's results in our notebook runs, not leaderboard scores.
- The concept, research questions, experiment design and agent designs are the author's, and the author directed and approved every run and submission. Claude Code (Anthropic) was used under the author's direction to write and change code for the runs and agents, and to extract, structure and check the data behind the reported analysis.

## Acknowledgements and full references

[ACKNOWLEDGEMENTS](../../ACKNOWLEDGEMENTS.md) · [REFERENCES](../../REFERENCES.md)
