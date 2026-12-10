# Notice: Budget-Fit and the changes made to it

The v4 agent and its control are modified versions of:

> Henao WE. *Gemma 4 Agent: Budget-Fit Single Agent*. Kaggle Notebook, 2026. <https://www.kaggle.com/code/verracodeguacas/gemma-4-agent-budget-fit-single-agent>

That notebook is released under the Apache License, Version 2.0, as shown on its page (checked 2026-12-07). A copy of the licence is in [`LICENSE-Apache-2.0.txt`](LICENSE-Apache-2.0.txt). The Budget-Fit prompt is itself built on the competition hosts' sample submission ([competition data](https://www.kaggle.com/competitions/gemma-4-developer-agent/data), Apache 2.0 shown on the data page).

The bundles are embedded in the public notebooks [gemma4-deva-l3-s34-bfng](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-bfng) (control) and [gemma4-deva-l3-s34-v4](https://www.kaggle.com/code/habanwer/gemma4-deva-l3-s34-v4) (v4, Kaggle submissions 57087615 and 57182692).

## Changed files

| Bundle | File | Item | Henao's version | This version |
|---|---|---|---|---|
| control | `agent.yaml` | tool `get_code_subgraph` | listed | not listed |
| control | `configs/sampling.yaml` | any change | — | none |
| control | `eval_config.yaml` | any change | — | none |
| control | `prompts/system.md` | any change | — | none |
| v4 | `agent.yaml` | tool `get_code_subgraph` | listed | not listed |
| v4 | `configs/sampling.yaml` | `thinking_budget` | 4096 tokens | 2048 tokens |
| v4 | `configs/sampling.yaml` | `max_output_tokens` | 8192 tokens | 6144 tokens |
| v4 | `configs/sampling.yaml` | comment lines at the top | 0 lines | 5 lines |
| v4 | `eval_config.yaml` | comment lines at the top | 0 lines | 4 lines |
| v4 | `eval_config.yaml` | settings | — | unchanged |
| v4 | `prompts/system.md` | rule on documentation examples | original | reworded |
| v4 | `prompts/system.md` | rule for garbled edit calls | absent | added |

Prompt texts: Henao's rule reads "For documentation code tasks (e.g. FastAPI), edit executable code under `docs_src/`."; v4's reads "If the issue is about runnable documentation examples, those example files are source code: edit them." v4's added rule tells the agent to make a rejected edit with `run_command` and a short Python script passed through a here-document.
