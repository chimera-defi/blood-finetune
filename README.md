# Teaching small open models to write Blood

[Blood](https://github.com/anomalyco/blood) is a new programming language, so AI models hardly know it. We trained two small open models on it and tested them on 129 tasks they had never seen.

**Preview, 26 December 2026. A trained Inkling 2 Small solves 100 of 129 tasks on the first try, up from 9 before training. The best general model we tested solves 85, and needs a 47,000-character [language guide](GUIDE.md) in every prompt to do it.**

| Model | Guide in prompt | Solved, one try |
|---|---|---|
| **Inkling 2 Small, trained** | no | **100 of 129 (78%)** |
| **GLM 5.3 Flash, trained** | no | **88 (68%)** |
| Inkling 2 Small, untrained | yes | 85 (66%) |
| DeepSeek V4.1 Flash, untrained | yes | 73 (57%) |
| GLM 5.3, untrained | yes | 42 (33%) |
| All four, untrained | no | 4 to 12 (3 to 9%), depending on the setup |

The 9 is Inkling answering at once, the way the trained models are tested. Every score, with intervals and the answers behind it, is in [SCORES.md](SCORES.md).

## How
- **Data:** 302 small tasks with answers that compile and pass tests, 96 examples of fixing a failed answer, and 300 functions from public Blood code.
- **Training:** LoRA adapters on two open models, in two rounds.
- **What seems to matter:** more checked tasks. Round 1 had 18 and Inkling peaked at 68 solved; round 2 had 302 and reached 100 after one pass. Round 2 also added the fixes, new functions and more training, so the tasks don't get all the credit. A third pass over the small round 1 set helped neither model.

## What this does not show yet
- The training and test tasks came from the same generator. Topics were kept apart, but outside tasks may be harder. One of the 600 public training functions, `lower_bound`, shares its name with a test task, which could affect one result.
- The tasks are single functions, not whole programs.
- We have not tested the largest commercial models.
- GLM's 88 against 85 is a tie at this sample size. Inkling's 100 against 85 is not: it won 26 tasks and lost 11.

## What more training should bring
| Step | Expected result | Basis |
|---|---|---|
| Double the checked tasks to about 600 | Inkling around 80 to 84%, GLM around 70 to 73% | Extrapolated from one step: going from 18 to 302 tasks, about four doublings, Inkling gained 25 points and GLM 16 over their best round 1 scores. That is about 6 and 4 points per doubling. Gains usually shrink near the top, and later rounds also had other changes |
| Reinforcement learning on compiler and test results | Unknown here; most help on harder problems | For Ballerina, another rare language, it took hard problems from 10% to 25% and cost 6 points on easy ones ([paper](https://arxiv.org/abs/2607.07748)) |
| Whole small tools, built with compiler feedback | First scores coming | DeepSeek V4.1 Flash finished our first tool in 2 of 5 attempts in Blood and 5 of 5 in Python |

These are estimates, not results. [EVAL.md](EVAL.md) says how we will judge them.

## Tell us if you want this
Open an issue if you would use a Blood model, and say what for. Real Blood tasks that models get wrong are the most useful thing you can send. Interest decides how far we take this: more rounds, model weights, or the same recipe for another language.

## What is here
| Path | Holds |
|---|---|
| [SCORES.md](SCORES.md), results/ | every score and every answer |
| heldout.jsonl | the 129 tasks and their tests. Please do not train on them |
| [METHOD.md](METHOD.md), [DATA.md](DATA.md) | how it was done and where the data came from |
| [PAPER.md](PAPER.md) | outline of the write-up |
| code/ | the scripts. `python3 code/rescore.py results/FILE.jsonl` checks any score again. It needs Linux, bubblewrap and Blood 0.0.22 in `~/.blood/bin`, or its path in `BLOOD_BIN` |
| GUIDE.md | the guide used in the prompts, taken from Blood 0.0.22. © 2026 Anomaly, MIT, licence in GUIDE-LICENSE |

The model weights are not here yet. Code is under the MIT licence; tasks and results are under CC BY 4.0.
