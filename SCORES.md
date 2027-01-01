# Scores

129 held-out tasks, one try each. Solved means it compiled and passed every hidden test; the Blood column is the compiler version that judged the row. Made from the answers in results/. Intervals are 95% Wilson score intervals.

Round 4's 105 against round 3's 101 (both the last pass, no guide) is within run-to-run noise: 11 tasks gained, 7 lost. Against the untrained model with the guide (86), round 4 gained 30 tasks and lost 11 (sign test, p = 0.004).

Round 3's 101 against round 2's 97 (both the last pass, no guide) is within run-to-run noise: 14 tasks gained, 10 lost.

| Model | Stage | Guide in prompt | Solved | 95% interval | Compiled | Solved of 122 | Blood | Answers |
|---|---|---|---|---|---|---|---|---|
| Inkling 2 Small | trained, round 4, pass 1 | no | 107 (83%) | 76-88% | 114 | 100 | 0.0.24 | [inkling-2-small-r4-pass1](results/inkling-2-small-r4-pass1.jsonl) |
| Inkling 2 Small | trained, round 2, pass 2 | yes | 107 (83%) | 76-88% | 118 | 102 | 0.0.22 | [inkling-2-small-r2-pass2-guide](results/inkling-2-small-r2-pass2-guide.jsonl) |
| Inkling 2 Small | trained, round 4, pass 2 | no | 105 (81%) | 74-87% | 112 | 98 | 0.0.24 | [inkling-2-small-r4-pass2](results/inkling-2-small-r4-pass2.jsonl) |
| Inkling 2 Small | trained, round 3, pass 1 | no | 104 (81%) | 73-87% | 109 | 97 | 0.0.22 | [inkling-2-small-r3-pass1](results/inkling-2-small-r3-pass1.jsonl) |
| Inkling 2 Small | trained, round 3, pass 2 | no | 101 (78%) | 70-85% | 111 | 94 | 0.0.22 | [inkling-2-small-r3-pass2](results/inkling-2-small-r3-pass2.jsonl) |
| Inkling 2 Small | trained, round 2, pass 1 | no | 100 (78%) | 70-84% | 104 | 93 | 0.0.22 | [inkling-2-small-r2-pass1](results/inkling-2-small-r2-pass1.jsonl) |
| Inkling 2 Small | trained, round 2, pass 2 | no | 97 (75%) | 67-82% | 104 | 91 | 0.0.22 | [inkling-2-small-r2-pass2](results/inkling-2-small-r2-pass2.jsonl) |
| GLM 5.3 Flash | trained, round 2, pass 2 | no | 91 (71%) | 62-78% | 105 | 86 | 0.0.22 | [glm-5.3-flash-r2-pass2](results/glm-5.3-flash-r2-pass2.jsonl) |
| GLM 5.3 Flash | trained, round 2, pass 1 | no | 88 (68%) | 60-76% | 99 | 82 | 0.0.22 | [glm-5.3-flash-r2-pass1](results/glm-5.3-flash-r2-pass1.jsonl) |
| Inkling 2 Small | untrained, hosted API | yes | 86 (67%) | 58-74% | 88 | 81 | 0.0.25 | [inkling-2-small-guide](results/inkling-2-small-guide.jsonl) |
| DeepSeek V4.1 Flash | untrained, hosted API | yes | 75 (58%) | 50-66% | 75 | 71 | 0.0.22 | [deepseek-flash-guide](results/deepseek-flash-guide.jsonl) |
| GLM 5.3 Flash | trained, round 1, pass 2 | no | 68 (53%) | 44-61% | 78 | 67 | 0.0.22 | [glm-5.3-flash-r1-pass2](results/glm-5.3-flash-r1-pass2.jsonl) |
| Inkling 2 Small | trained, round 1, pass 2 | no | 68 (53%) | 44-61% | 73 | 65 | 0.0.22 | [inkling-2-small-r1-pass2](results/inkling-2-small-r1-pass2.jsonl) |
| Inkling 2 Small | trained, round 1, pass 3 | no | 64 (50%) | 41-58% | 70 | 61 | 0.0.22 | [inkling-2-small-r1-pass3](results/inkling-2-small-r1-pass3.jsonl) |
| Inkling 2 Small | trained, round 1, pass 1 | no | 61 (47%) | 39-56% | 64 | 59 | 0.0.22 | [inkling-2-small-r1-pass1](results/inkling-2-small-r1-pass1.jsonl) |
| GLM 5.3 Flash | trained, round 1, pass 3 | no | 56 (43%) | 35-52% | 63 | 54 | 0.0.22 | [glm-5.3-flash-r1-pass3](results/glm-5.3-flash-r1-pass3.jsonl) |
| GLM 5.3 Flash | trained, round 1, pass 1 | no | 49 (38%) | 30-47% | 59 | 47 | 0.0.22 | [glm-5.3-flash-r1-pass1](results/glm-5.3-flash-r1-pass1.jsonl) |
| GLM 5.3 | untrained, hosted API | yes | 42 (33%) | 25-41% | 47 | 42 | 0.0.22 | [glm-5.3-guide](results/glm-5.3-guide.jsonl) |
| Inkling 2 Small | untrained, same setup as training, answers at once | yes | 37 (29%) | 22-37% | 39 | 36 | 0.0.22 | [inkling-2-small-untrained-direct-guide](results/inkling-2-small-untrained-direct-guide.jsonl) |
| GLM 5.3 Flash | untrained, hosted API | yes | 28 (22%) | 15-30% | 30 | 28 | 0.0.22 | [glm-5.3-flash-guide](results/glm-5.3-flash-guide.jsonl) |
| GLM 5.3 Flash | untrained, same setup as training, thinks first | no | 12 (9%) | 5-16% | 12 | 12 | 0.0.22 | [glm-5.3-flash-untrained-think](results/glm-5.3-flash-untrained-think.jsonl) |
| Inkling 2 Small | untrained, same setup as training, thinks first | no | 12 (9%) | 5-16% | 12 | 12 | 0.0.22 | [inkling-2-small-untrained-think](results/inkling-2-small-untrained-think.jsonl) |
| Inkling 2 Small | untrained, hosted API | no | 10 (8%) | 4-14% | 11 | 10 | 0.0.22 | [inkling-2-small-noguide](results/inkling-2-small-noguide.jsonl) |
| Inkling 2 Small | untrained, same setup as training, answers at once | no | 9 (7%) | 4-13% | 10 | 9 | 0.0.22 | [inkling-2-small-untrained-direct](results/inkling-2-small-untrained-direct.jsonl) |
| DeepSeek V4.1 Flash | untrained, hosted API | no | 9 (7%) | 4-13% | 9 | 9 | 0.0.22 | [deepseek-flash-noguide](results/deepseek-flash-noguide.jsonl) |
| GLM 5.3 Flash | untrained, hosted API | no | 7 (5%) | 3-11% | 7 | 7 | 0.0.22 | [glm-5.3-flash-noguide](results/glm-5.3-flash-noguide.jsonl) |
| GLM 5.3 | untrained, hosted API | no | 6 (5%) | 2-10% | 7 | 6 | 0.0.22 | [glm-5.3-noguide](results/glm-5.3-noguide.jsonl) |
| GLM 5.3 Flash | untrained, same setup as training, answers at once | no | 4 (3%) | 1-8% | 4 | 4 | 0.0.22 | [glm-5.3-flash-untrained-direct](results/glm-5.3-flash-untrained-direct.jsonl) |

Solved of 122 leaves out 7 tasks that a reading on 2026-12-28 found too close to training material ([METHOD.md](METHOD.md), point 3). On those 122, round 4's last pass solves 98 (80%, against 81% on all 129).

The answers of the untrained model (no guide and guide), round 2 (both), round 3, round 4 and DeepSeek with the guide, last pass of each, were judged again on Blood 0.0.24 and 0.0.25: the counts are the same, except that the untrained model with the guide solves 86 (85 on 0.0.22). That row shows 86.

## Tokens per solved task

All tokens over all 129 tries (prompt and reply, thinking included), divided by the tasks solved. Reply tokens are the `out_tokens` in each result file; prompts are counted with Inkling's tokenizer without chat formatting: 35,045 tokens over the 129 tasks, 2,441,669 with the guide.

| Model | Guide in prompt | Solved | Tokens per solved task |
|---|---|---|---|
| Inkling 2 Small, untrained, answers at once | no | 9 of 129 | 9,389 |
| Inkling 2 Small, untrained, hosted API, thinks first | yes | 86 of 129 | 31,519 |
| Bloodling (trained, round 4, pass 2) | no | 105 of 129 | 727 |
| Bloodling (trained, round 3, pass 2) | no | 101 of 129 | 743 |
| Bloodling (trained, round 2, pass 2) | no | 97 of 129 | 781 |
| DeepSeek V4.1 Flash, untrained, hosted API, thinks first | yes | 75 of 129 | 46,199 |

On the 122 tasks: Bloodling round 4 748, untrained with the guide 31,678 (42 times as many), untrained without it 8,982 (12 times as many).

## Whole programs: public problems

The first 100 Ag-LiveCodeBench-X problems (read input, print the answer), one try each. The untrained run that answers at once with the guide has 88 of them scored. "Hosted" is a different setup from the rest.

Same setup, guide in the prompt, thinking first at effort 0.2, Blood 0.0.25: the untrained model solves 45, Bloodling after round 4 solves 65 (28 gained, 8 lost, exact sign test p = 0.0012). Replies stop at 12,000 tokens. At effort 0.9 round 3 solves 72 and round 4 68; the untrained model ran into that cap on 35 of its first 48 answers and the run was stopped, with 10 of the 48 solved.

| Model | How it answers | Language | Guide in prompt | Solved | Compiled | Mean reply tokens | Blood | Answers |
|---|---|---|---|---|---|---|---|---|
| Bloodling, round 4 | answers at once | Blood | no | 20 of 100 | 39 | 725 | 0.0.24 | [bloodling-r4-blood](results/public/bloodling-r4-blood.jsonl) |
| Bloodling, round 4 | answers at once | Python | no | 60 of 100 | 99 | 758 | 0.0.24 | [bloodling-r4-python](results/public/bloodling-r4-python.jsonl) |
| Bloodling, round 3 | answers at once | Blood | no | 10 of 100 | 23 | 659 | 0.0.22 | [bloodling-r3-blood](results/public/bloodling-r3-blood.jsonl) |
| Bloodling, round 3 | answers at once | Python | no | 57 of 100 | 100 | 515 | 0.0.22 | [bloodling-r3-python](results/public/bloodling-r3-python.jsonl) |
| Bloodling, round 4 | thinks first, effort 0.2 | Blood | yes | 65 of 100 | 79 | 4,173 | 0.0.25 | [bloodling-r4-guide-think-e02](results/public/bloodling-r4-guide-think-e02.jsonl) |
| untrained Inkling 2 Small | thinks first, effort 0.2 | Blood | yes | 45 of 100 | 47 | 6,638 | 0.0.25 | [inkling-2-small-untrained-guide-think-e02](results/public/inkling-2-small-untrained-guide-think-e02.jsonl) |
| Bloodling, round 3 | thinks first, effort 0.9 | Blood | yes | 72 of 100 | 83 | 5,212 | 0.0.24 | [bloodling-r3-guide-think-e09](results/public/bloodling-r3-guide-think-e09.jsonl) |
| Bloodling, round 4 | thinks first, effort 0.9 | Blood | yes | 68 of 100 | 80 | 5,651 | 0.0.24 | [bloodling-r4-guide-think-e09](results/public/bloodling-r4-guide-think-e09.jsonl) |
| untrained Inkling 2 Small | thinks first, effort 0.9, stopped early | Blood | yes | 10 of 48 | 10 | 11,153 | 0.0.24 | [inkling-2-small-untrained-guide-think-e09](results/public/inkling-2-small-untrained-guide-think-e09.jsonl) |
| Bloodling, round 2 | answers at once | Blood | no | 0 of 100 | 0 | 619 | 0.0.22 | [bloodling-blood](results/public/bloodling-blood.jsonl) |
| Bloodling, round 2 | answers at once | Blood | yes | 4 of 100 | 13 | 592 | 0.0.22 | [bloodling-blood-guide](results/public/bloodling-blood-guide.jsonl) |
| Bloodling, round 2 | answers at once | Python | no | 63 of 100 | 100 | 519 | 0.0.22 | [bloodling-python](results/public/bloodling-python.jsonl) |
| untrained Inkling 2 Small | hosted API, thinks first | Blood | yes | 46 of 100 | 50 | 6,436 | 0.0.22 | [inkling-2-small-untrained-guide-think](results/public/inkling-2-small-untrained-guide-think.jsonl) |
| untrained Inkling 2 Small | answers at once | Blood | no | 0 of 100 | 0 | 1,402 | 0.0.22 | [inkling-2-small-untrained-direct](results/public/inkling-2-small-untrained-direct.jsonl) |
| untrained Inkling 2 Small | answers at once | Blood | yes | 3 of 88 | 6 | 1,385 | 0.0.22 | [inkling-2-small-untrained-guide-direct](results/public/inkling-2-small-untrained-guide-direct.jsonl) |

## Whole programs: dev tools

Four small command-line tools, three attempts each, up to 10 tries an attempt. Solved means every visible and hidden case passed.

| Model | How it answers | Guide in prompt | Solved | Attempts |
|---|---|---|---|---|
| Bloodling, round 4 | answers at once | no | 0 of 12 | [tools-bloodling-r4](results/public/tools-bloodling-r4.jsonl) |
| Bloodling, round 4 | answers at once | yes | 1 of 12 | [tools-bloodling-r4-guide](results/public/tools-bloodling-r4-guide.jsonl) |
| Bloodling, round 2 | answers at once | no | 0 of 12 | [tools-bloodling](results/public/tools-bloodling.jsonl) |
| Bloodling, round 2 | answers at once | yes | 0 of 12 | [tools-bloodling-guide](results/public/tools-bloodling-guide.jsonl) |
| untrained Inkling 2 Small | hosted API, thinking set to none, long replies | yes | 8 of 12 | [tools-inkling-2-small-untrained-guide](results/public/tools-inkling-2-small-untrained-guide.jsonl) |

## Reinforcement learning, RL-D

RL-D is reinforcement learning on whole programs, started from the round 4 supervised model. Reward is 1 only when every hidden test passes; the partial score is logged only, not trained on (`--binary`, [code/rl.py](code/rl.py), [code/reward.py](code/reward.py)). The run stopped at its 36-hour limit after 78 of 120 planned steps. Answers are at once, Blood 0.0.25.

**The control beat RL-D on the main test.** CTRL is round 4 given ordinary supervised training on RL-D's own passing answers: every passing answer in the groups RL-D trained on, 1,456 in all, replayed with one update per RL-D step in the same order (78 updates). On public problems 101-400 it solves 110 of 300 against RL-D's 85. So RL-D's gain over round 4 is not shown to need reinforcement learning. The control trains on answers RL-D found, so it does not show that those answers could be had without RL-D's sampling. One run each; a repeat is pending.

### Public problems 101-400

Never scored before and never trained on. One try each, at once, no guide, Blood 0.0.25 for all rows. Paired on the same 300 problems: RL-D against round 4 gained 52 and lost 14 (exact sign test, p < 0.00001); CTRL against round 4 gained 69 and lost 6 (p < 0.00001); CTRL against RL-D gained 41 and lost 16 (p = 0.0013).

| Model | Solved | 95% interval | Compiled | Mean reply tokens | Answers |
|---|---|---|---|---|---|
| Bloodling, round 4 | 47 of 300 (16%) | 12-20% | 104 | 627 | [bloodling-r4-blood-101-400](results/public/bloodling-r4-blood-101-400.jsonl) |
| Bloodling, RL-D | 85 of 300 (28%) | 24-34% | 140 | 756 | [bloodling-rld-blood-101-400](results/public/bloodling-rld-blood-101-400.jsonl) |
| Bloodling, CTRL (plain training) | 110 of 300 (37%) | 31-42% | 196 | 755 | [bloodling-ctrl-blood-101-400](results/public/bloodling-ctrl-blood-101-400.jsonl) |

### Public problems 101-200 with the guide

Same problems, guide in the prompt, answers at once. Paired: RL-D gained 14 and lost 8 (exact sign test, p = 0.29): within noise. CTRL was not scored with the guide.

| Model | Solved | 95% interval | Compiled | Mean reply tokens | Answers |
|---|---|---|---|---|---|
| Bloodling, round 4 | 29 of 100 (29%) | 21-39% | 78 | 612 | [bloodling-r4-blood-guide-101-200](results/public/bloodling-r4-blood-guide-101-200.jsonl) |
| Bloodling, RL-D | 35 of 100 (35%) | 26-45% | 91 | 670 | [bloodling-rld-blood-guide-101-200](results/public/bloodling-rld-blood-guide-101-200.jsonl) |

### Tasks of the kind RL-D trained on

Program tasks: 253 it trained on, and 75 new tasks of the same kind. These are counts as reported by the run; no answer files are published for them, so they were not recounted here. The 253 were trained on, so this is not a test of new problems. RL-D is ahead of CTRL here, but within noise (paired exact sign test, p = 0.37 and 0.27).

| Tasks | Round 4 | RL-D | CTRL |
|---|---|---|---|
| 253 trained on | 172 | 190 | 182 |
| 75 new, same kind | 47 | 51 | 46 |

### Single functions

The 122 functions kept from the 129 (7 left out, see above). Round 4 is its last pass ([inkling-2-small-r4-pass2](results/inkling-2-small-r4-pass2.jsonl)), Blood 0.0.24 as in the table at the top. Paired on the same 122: RL-D gained 9 and lost 11 (sign test p = 0.82). CTRL solves 91: 9 gained and 16 lost against round 4 (p = 0.23), 6 gained and 11 lost against RL-D (p = 0.33). No gain on functions for either.

| Model | Blood | Solved of 122 | Answers |
|---|---|---|---|
| Bloodling, round 4, pass 2 | 0.0.24 | 98 (80%) | [inkling-2-small-r4-pass2](results/inkling-2-small-r4-pass2.jsonl) |
| Bloodling, RL-D | 0.0.25 | 96 (79%) | [inkling-2-small-rld-functions122](results/inkling-2-small-rld-functions122.jsonl) |
| Bloodling, CTRL | 0.0.25 | 91 (75%) | [inkling-2-small-ctrl-functions122](results/inkling-2-small-ctrl-functions122.jsonl) |

### Python, public problems 1-100

The same 100 problem ids in both files, one try each, no guide, answers at once. Paired: RL-D gained 8 and lost 5 (p = 0.58). The round 4 file carries no Blood version; its row in the table above says 0.0.24, which is not checked here. CTRL solves 66: 9 gained and 6 lost against RL-D (p = 0.61).

| Model | Solved of 100 | Compiled | Mean reply tokens | Answers |
|---|---|---|---|---|
| Bloodling, round 4 | 60 | 99 | 758 | [bloodling-r4-python](results/public/bloodling-r4-python.jsonl) |
| Bloodling, RL-D | 63 | 96 | 1,064 | [bloodling-rld-python](results/public/bloodling-rld-python.jsonl) |
| Bloodling, CTRL | 66 | 97 | 1,055 | [bloodling-ctrl-python](results/public/bloodling-ctrl-python.jsonl) |

## Reinforcement learning with thinking, RL-T

RL-T is reinforcement learning on whole programs with thinking, started from the round 4 supervised model: 60 training steps, effort 0.2, guide off, up to 12,000 sampled tokens, 4 groups of 8 per step, reward 1 only when every hidden test passes, thinking tokens trained too, fresh optimizer, seed 1 ([code/rl.py](code/rl.py), [code/reward.py](code/reward.py)). Blood 0.0.25. Scored on public problems 101-400, the same 300 as the RL-D table, one try each, no guide. One run of each; no repeat yet.

CTRL-T is the matching supervised control for RL-T: same round 4 start, ordinary supervised training with [code/sft.py](code/sft.py) on RL-T's own passing rollouts (1,137 examples, 60 updates, one per RL-T step, replayed in order; learning rate 3e-5, guide off, same task ids held out). Blood 0.0.25.

| Model | How it answers | Solved | 95% interval | Compiled | Mean reply tokens | Reply tokens per solved | Answers |
|---|---|---|---|---|---|---|---|
| Bloodling, RL-T | answers at once | 139 of 300 (46%) | 41-52% | 200 | 1,422 | 3,070 | [bloodling-rlt-blood-101-400](results/public/bloodling-rlt-blood-101-400.jsonl) |
| Bloodling, CTRL-T (plain training) | answers at once | 130 of 300 (43%) | 38-49% | 221 | 1,281 | 2,956 | [bloodling-ctrlt-blood-101-400](results/public/bloodling-ctrlt-blood-101-400.jsonl) |
| Bloodling, RL-T | thinks first, effort 0.2 | 184 of 300 (61%) | 56-67% | 220 | 4,329 | 7,058 | [bloodling-rlt-think-blood-101-400](results/public/bloodling-rlt-think-blood-101-400.jsonl) |
| Bloodling, CTRL-T (plain training) | thinks first, effort 0.2 | 167 of 300 (56%) | 50-61% | 220 | 3,107 | 5,582 | [bloodling-ctrlt-think-blood-101-400](results/public/bloodling-ctrlt-think-blood-101-400.jsonl) |
| Bloodling, round 4 | thinks first, effort 0.2 | 85 of 300 (28%) | 24-34% | 97 | 3,960 | 13,976 | [bloodling-r4-think-blood-101-400](results/public/bloodling-r4-think-blood-101-400.jsonl) |

Paired on the same 300 problems (exact sign test). At once: RL-T against CTRL gained 51 and lost 22 (p = 0.0009); against RL-D, 72 and 18 (p < 0.00001); against round 4, 100 and 8 (p < 0.00001); against CTRL-T gained 35 and lost 26 (p = 0.31). CTRL-T against CTRL (the RL-D control) gained 48 and lost 28 (p = 0.029). With thinking: RL-T against round 4 gained 118 and lost 19 (p < 0.00001); against CTRL-T gained 49 and lost 32 (p = 0.075). CTRL-T thinking against round 4 thinking gained 104 and lost 22 (p < 0.00001). RL-T with thinking against RL-T at once gained 65 and lost 20 (p < 0.00001); CTRL-T thinking against CTRL-T at once gained 67 and lost 30 (p = 0.0002).

Plain supervised training on RL-T's own passing answers gets most of RL-T's gain: RL-T scores higher in both modes, but neither difference is clear with one run each, and they are not shown equal either. Cost: reply tokens per solved problem are 3,070 for RL-T at once, 2,956 for CTRL-T at once, 7,058 for RL-T thinking, 5,582 for CTRL-T thinking, and 13,976 for round 4 thinking. 45 of the 300 RL-T thinking answers hit the 12,000-token cap, and 33 of the 300 CTRL-T thinking answers.

Caveats. RL-T has thinking and more training than round 4 together, so the thinking gain is not a test of reinforcement learning alone. CTRL-T is trained on answers RL-T found, so it does not show that those answers could be had without RL-T's sampling, and with one run each the difference between RL-T and CTRL-T is not clear in either mode. The CTRL in the at-once comparison replays RL-D's passing answers, not RL-T's, so CTRL-T is the matched control there. Not scored yet for RL-T or CTRL-T: the 129 function tasks, Python, and the guide runs.
