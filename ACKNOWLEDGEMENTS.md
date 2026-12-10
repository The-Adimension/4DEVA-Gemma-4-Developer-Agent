# Acknowledgements

This work stands on what others built and shared. Numbered sources are in [REFERENCES](REFERENCES.md).

## The competition

- **Google DeepMind and Kaggle**, hosts of [Google - The Gemma 4 Developer Agent Competition](https://www.kaggle.com/competitions/gemma-4-developer-agent), for the competition, its data and rules, the sample submission, the harness and the GPU allowance that made the runs possible.
- **The competition organisers** as cited by the hosts: Elan Markowitz, Bryan Perozzi, Benedek Rózemberczki, Glenn Cameron, Hadi Hemmati, Yuchen Li, Michael Galkin, Majid Farhadi, Ryan Holbrook and Ashley Oldacre.

## The base of our agent

- **Wilmer E. Henao**, for [Gemma 4 Agent: Budget-Fit Single Agent](https://www.kaggle.com/code/verracodeguacas/gemma-4-agent-budget-fit-single-agent). The submitted agent (v4) is Budget-Fit with a few changes: 89% of its prompt text is his, and it keeps his time, call and turn limits. Through Budget-Fit, 69% of v4's prompt text is the hosts' sample prompt.

## Notebooks, datasets and findings of other participants

- **Ryan Holbrook**, for the Getting Started notebook, whose install steps our notebooks follow, and the Small Model Leaderboard notebook.
- **Dmitrii Gluzdov, Purnima Pathak, Zbigniew Kirchner and Akmal Xodarev**, for published task-soundness lists, audits and evaluation resources used to check our task sets.
- **joe_qrq**, for [the first description we found](https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/756051) of `edit_file` losing `old_string`, and **Kai (hank0123)**, for [tracing its cause and testing a fix](https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/764648). Both came before our analysis of it.
- **The forum and writeup authors** whose measurements and bug reports we compared against our own. Their pages are listed in [REFERENCES](REFERENCES.md). The contributions shared in the competition were role models for how to explore.

## Models, software and data

- **The Gemma team at Google**, for Gemma 4, and the MedGemma team.
- **Open-source projects:** Google ADK, google-genai, vLLM, compressed-tensors, LiteLLM, PyTorch, Transformers, PEFT, matplotlib, NumPy and SciPy.
- **The task repositories** fastapi, rich, requests and httpx, whose code the agents worked on. None of their code is in this repository.
- **The authors of the CAMUS dataset**, used in the echocardiography runs.

## Tools

- **Anthropic Claude Code** was used under the author's direction to write and change code, to extract, structure and check the data, and to help draft the writeups. The concept, research questions, experiment design and agent designs are the author's, who directed and approved every run and submission.
