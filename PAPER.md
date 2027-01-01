# Teaching open models a language they have barely seen: supervised and reinforcement learning on Blood

Working draft. Numbers come only from SCORES.md; a section marked **open** waits for a run.

**Claim to test.** For a new language with little training data, a few hundred compiler-checked examples plus reinforcement learning on tests gives an open model that beats general models given the language guide, at lower cost per working program.

1. **Introduction.** New languages start with no model support. What a guide in the prompt buys, what it costs, and why training is an alternative.
2. **Related work.** MultiPL-T (2308.09895), Agnostics (2508.04865), Selective Left-Shift (2607.07748). What each found, and what we took from it.
3. **Blood and its public code.** How much exists, how little compiles on the current version, and how pairs were filtered.
4. **Data.** Checked tasks, failed-answer fixes, functions from public code. Sizes at every filter step. Overlap checks.
5. **Training.** Two models, LoRA, rounds of supervised training, then reinforcement learning with an all-tests-pass reward (RL-D and RL-T, see SCORES.md). Exact settings. GLM stops at supervised training; reinforcement learning is for Inkling only.
6. **Evaluation.** Tools built end to end up to 10 tries an attempt; 129 held-out functions; Ag-LiveCodeBench-X in Blood. Which items were used for choosing and which were scored once.
7. **Results.** Held-out functions, no guide: 9 of 129 before supervised training, 105 after round 4. Whole programs, first 100 public problems: in Blood, answering at once, 10 after round 3 and 20 after round 4; with the guide, thinking first at effort 0.2, 45 before training and 65 after round 4. Dev tools, round 4: 0 of 12 attempts without the guide, 1 of 12 with it, against 8 of 12 for the untrained model on the hosted API (thinking set to none, long replies). After reinforcement learning (RL-D), public problems 101-400 at once without the guide: 47 of 300 before, 85 after, 52 gained and 14 lost. A control (round 4 with ordinary supervised training on RL-D's own passing answers) solves 110 of 300, RL-D did not beat that control. RL-T, with thinking, solves 139 at once (51 gained and 22 lost against the control, p = 0.0009) and 184 with thinking, against 85 for round 4 with thinking. A matching supervised control, CTRL-T (round 4 with ordinary supervised training on RL-T's own passing answers), solves 130 at once and 167 with thinking (104 gained and 22 lost against round 4 thinking, p < 0.00001). So plain training on RL-T's own answers gets most of RL-T's gain; RL-T is ahead in both modes, but neither difference is clear with one run each (35 gained and 26 lost at once, p = 0.31; 49 and 32 with thinking, p = 0.075), and they are not shown equal either. One run each. **Open:** a repeat.
8. **What helped.** Number of checked tasks, public code, repeated passes (the third pass hurt), guide in the prompt.
9. **What was forgotten.** Bloodling solves 63, 57 and 60 of 100 public problems in Python after rounds 2, 3 and 4. **Open:** Python before training, so nothing is yet shown forgotten.
10. **Cost.** Tokens, list price and repeats per solved item; what free training covered.
11. **Limits.** One language, two models, tasks written by a model, training and held-out functions from one generator, small number of tools.
12. **Reproduce.** Code, tasks, outputs, settings, repo list. **Open:** weights.

Figures: score by round for both models (GLM: supervised rounds only); cost per solved item against score; failures by type before and after.
