# Teaching open models a language they have barely seen: supervised and reinforcement learning on Blood

Working draft. Numbers come only from SCORES.md; a section marked **open** waits for a run.

**Claim to test.** For a new language with little training data, a few hundred compiler-checked examples plus reinforcement learning on tests gives an open model that beats general models given the language guide, at lower cost per working program.

1. **Introduction.** New languages start with no model support. What a guide in the prompt buys, what it costs, and why training is an alternative.
2. **Related work.** MultiPL-T (2308.09895), Agnostics (2508.04865), Selective Left-Shift (2607.07748). What each found, and what we took from it.
3. **Blood and its public code.** How much exists, how little compiles on the current version, and how pairs were filtered.
4. **Data.** Checked tasks, failed-answer fixes, functions from public code. Sizes at every filter step. Overlap checks.
5. **Training.** Two models, LoRA, rounds of supervised training, then reinforcement learning with an all-tests-pass reward. Exact settings. GLM stops at supervised training; reinforcement learning is for Inkling only.
6. **Evaluation.** Tools built end to end up to 10 tries an attempt; 129 held-out functions; Ag-LiveCodeBench-X in Blood. Which items were used for choosing and which were scored once.
7. **Results.** Before and after supervised training on held-out functions. First results on whole programs, where the trained model (answers at once) is behind the untrained one, so the two differ in more than training: dev tools 0 of 12 against 8 of 12 attempts, both with the guide (untrained: hosted API, thinking set to none, long replies); public problems in Blood with the guide 4 of 100 against 46 of 100 (untrained: thinks first). **Open:** both models answering the same way, after reinforcement learning, final sets.
8. **What helped.** Number of checked tasks, public code, repeated passes (the third pass hurt), guide in the prompt.
9. **What was forgotten.** First result: Bloodling solves 63 of 100 public problems in Python. **Open:** Python before training, so nothing is yet shown forgotten.
10. **Cost.** Tokens, list price and repeats per solved item; what free training covered.
11. **Limits.** One language, two models, tasks written by a model, training and held-out functions from one generator, small number of tools.
12. **Reproduce.** Code, tasks, outputs, configs, repo list. **Open:** weights.

Figures: score by round for both models (GLM: supervised rounds only); cost per solved item against score; failures by type before and after.
