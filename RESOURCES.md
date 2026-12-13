# Annex B · Resources and credits

[Back to the writeup](README.md)

## Whose work this rests on

Each line says what that person did, and the dated page that shows it.

- **Google DeepMind, competition hosts**: the competition, harness, tasks and sample agent. [Competition page](https://www.kaggle.com/competitions/gemma-4-developer-agent)
- **Wilmer E. Henao**: Budget-Fit, the agent v4 is built on. [Notebook](https://www.kaggle.com/code/verracodeguacas/gemma-4-agent-budget-fit-single-agent)
- **Ryan Holbrook**: the getting-started steps my notebooks install with. [Notebook](https://www.kaggle.com/code/ryanholbrook/getting-started-gemma-4-developer-agent)
- **Ayush Thakur (ayuraj)**, 6 October: local study of thinking, sampling, time limits and tools. [Thread](https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/746250)
- **Pilkwang Kim**, 23 October: an `edit_file` call fails when a backtick closes `new_string`, and `old_string` is absorbed into it. [Blog post](https://pilkwangkim.github.io/posts/Gemma-4-Developer-Agent-Part-2-Measuring-an-Agent-While-Its-Evaluator-Moved/)
- **joe_qrq**, 5 November: first description I found of `old_string` being swallowed, and the repeat loop. [Thread](https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/756051)
- **Kai (hank0123)**, 6 November and 3 December: cause traced to backticks and the parser, a prompt fix, and its limits. [Offer to team up](https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/756607) · [Write-up](https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/764648)
- **vLLM issue 71392**, 2 December: the same model on vLLM 0.19.1, a backtick closer swallowing the next argument. [Issue](https://github.com/vllm-project/vllm/issues/71392)
- **Jason Krijgsman (jasonkrijgsman)**, 3 December: replay of refused edit calls and an adapter that removed the slips without a Kaggle gain. [Writeup](https://www.kaggle.com/competitions/gemma-4-developer-agent/writeups/26000-graded-attempts-how-gemma-4-fails-and-a-l)
- **papajams**, 4 December: repeated draws of identical agents. [Thread](https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/765079)
- **Dmitrii Gluzdov, Purnima Pathak, Zbigniew Kirchner, Akmal Xodarev**: published task checks I compared my task sets with (datasets listed below).
- **Claude Code (Anthropic)**: used under my direction to write code, process data and help draft the text.

The threads and the two notebooks by Henao and Holbrook were opened on 10 December; the blog post, the vLLM issue and Krijgsman's writeup were added on 13 December. The rest of the list below comes from my repository's reference file and was not reopened. I did not search every thread for earlier reports.

## My material

- [Reports and figures on GitHub](https://github.com/The-Adimension/4DEVA-Gemma-4-Developer-Agent)
- [Every notebook, and why](NOTEBOOKS.md)
- [Kaggle profile](https://www.kaggle.com/habanwer)

## Licences

- My text and figures: CC BY 4.0
- My code and agent bundles: Apache 2.0
- Budget-Fit text inside v4: Apache 2.0, W. E. Henao
- Competition data: competition rules, not included

# Full reference list

## Competition

- Markowitz E, Perozzi B, Rózemberczki B, Cameron G, Hemmati H, Li Y, Galkin M, Farhadi M, Holbrook R, Oldacre A. *Google - The Gemma 4 Developer Agent Competition*. Kaggle; 2026. Competition host: Google DeepMind; sponsor: Google LLC. <https://www.kaggle.com/competitions/gemma-4-developer-agent>
- Competition Overview: *Evaluation*. <https://www.kaggle.com/competitions/gemma-4-developer-agent/overview/evaluation>
- Competition Overview: *Timeline*. <https://www.kaggle.com/competitions/gemma-4-developer-agent/overview/timeline>
- Competition Overview: *Prizes*. <https://www.kaggle.com/competitions/gemma-4-developer-agent/overview/prizes>
- Competition Overview: *Model Selection, Budget, and Harness Rules*. <https://www.kaggle.com/competitions/gemma-4-developer-agent/overview/model-selection-budget-and-harness-rules>
- Competition Overview: *Upgraded Accelerators*. <https://www.kaggle.com/competitions/gemma-4-developer-agent/overview/upgraded-accelerators>
- Competition *Data* page: dataset description and licence (shown: Apache 2.0). <https://www.kaggle.com/competitions/gemma-4-developer-agent/data>
- Official Competition Rules, Section 1 and 2: Competition-Specific Terms and Rules (winner licence, data access and use, data security, submission limits, external data, winner's obligations). <https://www.kaggle.com/competitions/gemma-4-developer-agent/rules>
- Official Competition Rules, Section 3: General Competition Rules (private and public code sharing, use of open source, definitions). <https://www.kaggle.com/competitions/gemma-4-developer-agent/rules>
- Google - The Gemma 4 Developer Agent Competition: *Paper track*. <https://www.kaggle.com/competitions/gemma-4-developer-agent-paper>

## Kaggle records

- Kaggle. Competition leaderboard, public and private. <https://www.kaggle.com/competitions/gemma-4-developer-agent/leaderboard>
- Kaggle. *Meta Kaggle*, `Competitions.csv`. Kaggle Datasets (licence: Apache 2.0). <https://www.kaggle.com/datasets/kaggle/meta-kaggle>
- Kaggle. *Progression System: Competitions* (medal thresholds). <https://www.kaggle.com/progression/competitions>

## Hosts' material and models

- Holbrook R. *Getting Started - Gemma 4 Developer Agent*. Kaggle Notebook; 2026 (licence shown: Apache 2.0). <https://www.kaggle.com/code/ryanholbrook/getting-started-gemma-4-developer-agent>
- Holbrook R. *Gemma 4 Developer Agent: Small Model Leaderboard*. Kaggle Notebook; 2026. <https://www.kaggle.com/code/ryanholbrook/gemma-4-developer-agent-small-model-leaderboard>
- Kaggle (`metric`). *Gemma 4 Developer Agent Wheelhouse*. Kaggle Dataset (licence shown: Unknown). <https://www.kaggle.com/datasets/metric/gemma-4-developer-agent-wheelhouse>
- Google. *Gemma 4*, instance `gemma-4-31b-it-qat-w4a16-ct`, version 2. Kaggle Models (licence: Apache 2.0). <https://www.kaggle.com/models/google/gemma-4/other/gemma-4-31b-it-qat-w4a16-ct/2>
- Google. *Gemma 4*, instance `gemma-4-12b-it-qat-w4a16-ct`, version 2. Kaggle Models (licence: Apache 2.0). <https://www.kaggle.com/models/google/gemma-4/other/gemma-4-12b-it-qat-w4a16-ct/2>
- Google. *Gemma 4 license* (the page is the Apache License, Version 2.0). <https://ai.google.dev/gemma/docs/gemma_4_license>

## Other participants

- Henao WE. *Gemma 4 Agent: Budget-Fit Single Agent*. Kaggle Notebook; 2026 (licence shown: Apache 2.0). <https://www.kaggle.com/code/verracodeguacas/gemma-4-agent-budget-fit-single-agent>
- Gluzdov D. *Gemma 4 task soundness and local results*. Kaggle Dataset (licence: CC BY 4.0). <https://www.kaggle.com/datasets/dmitriigluzdov/gemma-4-task-soundness-and-local-results>
- Pathak P. *Gemma4 agent selftest: scorable tasks and traces*. Kaggle Dataset (licence: CC BY 4.0). <https://www.kaggle.com/datasets/purnimapathak15/gemma4-agent-selftest-scorable-tasks-and-traces>
- Kirchner Z. *Gemma 4 agent local eval wheels*. Kaggle Dataset (licence: other). <https://www.kaggle.com/datasets/zbigniewkirchner/gemma-4-agent-local-eval-wheels>
- Xodarev A (`busyaprime`). *Gemma 4 Developer Agent grader audit*. Kaggle Dataset (licence: CC BY-SA 4.0). <https://www.kaggle.com/datasets/busyaprime/gemma-4-developer-agent-grader-audit>

## Licences

- Apache Software Foundation. *Apache License, Version 2.0*. January 2004. <https://www.apache.org/licenses/LICENSE-2.0>
- Open Source Initiative. *OSI-approved licenses* (named in [R8] and [R9]). <https://opensource.org/licenses>

## Task repositories and software

- `fastapi/fastapi` (task repository). GitHub repository, `LICENSE` (licence: MIT). <https://github.com/fastapi/fastapi>
- `Textualize/rich` (task repository). GitHub repository, `LICENSE` (licence: MIT). <https://github.com/Textualize/rich>
- `psf/requests` (task repository). GitHub repository, `LICENSE` (licence: Apache-2.0). <https://github.com/psf/requests>
- `encode/httpx` (task repository). GitHub repository, `LICENSE.md` (licence: BSD-3-Clause). <https://github.com/encode/httpx>
- `google/adk-python` (agent framework (Google ADK)). GitHub repository, `LICENSE` (licence: Apache-2.0). <https://github.com/google/adk-python>
- `googleapis/python-genai` (google-genai). GitHub repository, `LICENSE` (licence: Apache-2.0). <https://github.com/googleapis/python-genai>
- `vllm-project/vllm` (model server). GitHub repository, `LICENSE` (licence: Apache-2.0). <https://github.com/vllm-project/vllm>
- `vllm-project/compressed-tensors` (quantized weights loader). GitHub repository, `LICENSE` (licence: Apache-2.0). <https://github.com/vllm-project/compressed-tensors>
- `BerriAI/litellm` (LiteLLM). GitHub repository, `LICENSE` (licence: MIT, except `litellm/enterprise/` (own licence)). <https://github.com/BerriAI/litellm>
- `pytorch/pytorch` (PyTorch). GitHub repository, `LICENSE` (licence: BSD-style, 3 conditions). <https://github.com/pytorch/pytorch>
- `huggingface/transformers` (Transformers). GitHub repository, `LICENSE` (licence: Apache-2.0). <https://github.com/huggingface/transformers>

## Papers and further sources

- Anwer S. The Adimension: bridging human ingenuity and machine intelligence through the DEITY principles framework. *Eur Heart J Imaging Methods Pract.* 2026;4(1):qyaf038. <https://doi.org/10.1093/ehjimp/qyaf038>
- Bjarnason BH, Silva A, Monperrus M. *On Randomness in Agentic Evals*. arXiv:2602.07150; 2026. <https://arxiv.org/abs/2602.07150>
- Cuadron A, Li D, Ma W, et al. *The Danger of Overthinking: Examining the Reasoning-Action Dilemma in Agentic Tasks*. arXiv:2502.08235; 2025. <https://arxiv.org/abs/2502.08235>
- Leclerc S, Smistad E, Pedrosa J, et al. Deep learning for segmentation using an open large-scale dataset in 2D echocardiography (CAMUS). *IEEE Trans Med Imaging*. 2019;38(9):2198-2210. <https://doi.org/10.1109/TMI.2019.2900516>
- Mahvar F, Traverse M. *Introducing MedGemma 2*. Google Research; 3 December 2026. <https://research.google/blog/introducing-medgemma-2-our-most-capable-open-model-for-health-ai-developers/>
- The Adimension. *ATRIA-EchoTrace*, architecture notes. <https://github.com/The-Adimension/ATRIA-EchoTrace/blob/main/docs/architecture.md>

## Community notebooks, discussions and writeups consulted

- <https://www.kaggle.com/code/ayush04barai/version-1-added-adaptor>
- <https://www.kaggle.com/code/bliverrigpdoge/lb-0-22-3-tweaks-40-tool-calls-no-training>
- <https://www.kaggle.com/code/coltondowning/the-0-24-config-is-below-median>
- <https://www.kaggle.com/code/denpugovkin/gemma-4-repair-lab-compare-before-you-submit>
- <https://www.kaggle.com/code/dmitriigluzdov/gemma-4-public-agent-ideas-and-evidence>
- <https://www.kaggle.com/code/dmitriigluzdov/gemma-4-task-soundness-serving-and-evaluation>
- <https://www.kaggle.com/code/evgendvorkin/gemma-4-3-agents-33-experiments>
- <https://www.kaggle.com/code/flexonafft/gemma-4-budget-aware-coding-agent-v2>
- <https://www.kaggle.com/code/flexonafft/gemma-4-budget-aware-short-prompt>
- <https://www.kaggle.com/code/hitarthjain0/gemma-4-agent-what-took-lb-0-12-0-24>
- <https://www.kaggle.com/code/leoprovorov/single-agent-anytime-patch>
- <https://www.kaggle.com/code/lucifer19/black-cat-swe-agent-pack-instinct>
- <https://www.kaggle.com/code/lucifer19/same-bytes-two-scores-gemma-4-agent-lab>
- <https://www.kaggle.com/code/prvsiyan/gemma-and-the-shape-of-doubt>
- <https://www.kaggle.com/code/purnimapathak15/score-gemma4-agent-on-72-scorable-tasks>
- <https://www.kaggle.com/code/zbigniewkirchner/gemma-4-agent-do-gold-patches-pass-locally>
- <https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/743063>
- <https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/743964>
- <https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/743973>
- <https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/744354>
- <https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/745138>
- <https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/745774>
- <https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/746250>
- <https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/746336>
- <https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/747248>
- <https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/748287>
- <https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/748323>
- <https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/750521>
- <https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/750974>
- <https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/751487>
- <https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/755291>
- <https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/756051>
- <https://pilkwangkim.github.io/posts/Gemma-4-Developer-Agent-Part-2-Measuring-an-Agent-While-Its-Evaluator-Moved/>
- <https://github.com/vllm-project/vllm/issues/71392>
- <https://www.kaggle.com/competitions/gemma-4-developer-agent/writeups/26000-graded-attempts-how-gemma-4-fails-and-a-l>
- <https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/757588>
- <https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/760830>
- <https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/761004>
- <https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/764404>
- <https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/764419>
- <https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/764453>
- <https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/764490>
- <https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/764509>
- <https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/764594>
- <https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/764821>
- <https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/765079>
- <https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/765118>
- <https://www.kaggle.com/competitions/gemma-4-developer-agent/writeups/965th-solution>
- <https://www.kaggle.com/competitions/gemma-4-developer-agent/writeups/975th-four-identical-submissions-and-why-our-0-2>
- <https://www.kaggle.com/competitions/gemma-4-developer-agent/writeups/by-yurnero-alehandreus-conor>
- <https://www.kaggle.com/competitions/gemma-4-developer-agent/writeups/public-62-to-private-3346-29-identical-zip-rep>
