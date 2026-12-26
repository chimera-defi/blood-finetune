# Teaching small open models to write Blood

[Blood](https://github.com/anomalyco/blood) is a new programming language, so AI models hardly know it. We trained two small open models on it and tested them on 129 tasks they had never seen.

**Preview, 26 December 2026. A trained Inkling 2 Small solves 97 of 129 tasks on the first try, up from 9 before training. Untrained, it reaches 85 with a 47,000-character [language guide](GUIDE.md) in every prompt. The trained model needs no guide, so it uses about 97% fewer tokens per answer, prompt included.**

| Model | Guide in prompt | Solved, one try |
|---|---|---|
| **Inkling 2 Small, trained** | no | **97 of 129 (75%)** |
| **GLM 5.3 Flash, trained** | no | **91 (71%)** |
| Inkling 2 Small, untrained | yes | 85 (66%) |
| DeepSeek V4.1 Flash, untrained | yes | 75 (58%) |
| GLM 5.3, untrained | yes | 42 (33%) |
| GLM 5.3 Flash, untrained | yes | 28 (22%) |
| All four, untrained | no | 4 to 12 (3 to 9%), depending on the setup |

The trained scores are from the last training pass, not the best one: Inkling had 100 a pass earlier, which is within the noise. DeepSeek ran out of its 64,000 tokens on 8 tasks, so its score could be at most 83. The 9 is Inkling answering at once, the way the trained models are tested. Every score, with intervals and the answers behind it, is in [SCORES.md](SCORES.md).

## How
- **Data:** 302 small tasks with answers that compile and pass tests, 96 examples of fixing a failed answer, and 600 functions from public Blood code.
- **Training:** LoRA adapters on two open models, in two rounds.
- **What seems to matter:** more checked tasks. Round 1 had 18 and Inkling peaked at 68 solved; round 2 had 302 and reached 97 to 100. Round 2 also added the fixes, new functions and more training, so the tasks don't get all the credit. A third pass over the small round 1 set helped neither model.

## What this does not show yet
- The training and test tasks came from the same generator. Topics were kept apart, but outside tasks may be harder. One of the 600 public training functions, `lower_bound`, shares its name with a test task, which could affect one result.
- The tasks are single functions, not whole programs.
- We have not tested the largest commercial models.
- Against untrained Inkling with the guide, trained Inkling won 22 tasks and lost 10. That is borderline (sign test, p = 0.05). GLM's 91 against 85 is a tie.
- The whole gain over the guide is on the 92 general algorithm tasks (68 against 57). On the 37 tasks about Blood's own features the scores are level (29 against 28).
- DeepSeek V4.1 Flash wrote the tasks and the training answers, with the guide and several tries. The trained models learned from those answers.
- The untrained models that think first were stopped at 12,000 tokens, which cut off 10 of Inkling's 129 answers.

## Next
- **Whole small tools.** Not solved yet. In a first test, trained GLM 5.3 Flash had no working build after about 30 tries on each of two attempts. Our test also left out library details the tool needed, so we have fixed it and are running it again.
- **Round 3**, on Inkling only: whole programs, repair after compiler errors, existing Blood packages, and more checked tasks. Then reinforcement learning on whole programs.
- **Four goals:** right on the first try, fast programs, existing packages instead of rewritten code, and few tokens per working result. [EVAL.md](EVAL.md) says how we score them.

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
