# Scores

129 held-out tasks, one try each. Solved means it compiled with Blood 0.0.22 and passed every hidden test. Made by `release/preview.py` from the answers in results/. Intervals are 95% Wilson score intervals.

Round 3's 101 against round 2's 97 (both the last pass, no guide) is within run-to-run noise: 14 tasks gained, 10 lost.

| Model | Stage | Guide in prompt | Solved | 95% interval | Compiled | Solved of 122 | Answers |
|---|---|---|---|---|---|---|---|
| Inkling 2 Small | trained, round 2, pass 2 | yes | 107 (83%) | 76-88% | 118 | 102 | [inkling-2-small-r2-pass2-guide](results/inkling-2-small-r2-pass2-guide.jsonl) |
| Inkling 2 Small | trained, round 3, pass 1 | no | 104 (81%) | 73-87% | 109 | 97 | [inkling-2-small-r3-pass1](results/inkling-2-small-r3-pass1.jsonl) |
| Inkling 2 Small | trained, round 3, pass 2 | no | 101 (78%) | 70-85% | 111 | 94 | [inkling-2-small-r3-pass2](results/inkling-2-small-r3-pass2.jsonl) |
| Inkling 2 Small | trained, round 2, pass 1 | no | 100 (78%) | 70-84% | 104 | 93 | [inkling-2-small-r2-pass1](results/inkling-2-small-r2-pass1.jsonl) |
| Inkling 2 Small | trained, round 2, pass 2 | no | 97 (75%) | 67-82% | 104 | 91 | [inkling-2-small-r2-pass2](results/inkling-2-small-r2-pass2.jsonl) |
| GLM 5.3 Flash | trained, round 2, pass 2 | no | 91 (71%) | 62-78% | 105 | 86 | [glm-5.3-flash-r2-pass2](results/glm-5.3-flash-r2-pass2.jsonl) |
| GLM 5.3 Flash | trained, round 2, pass 1 | no | 88 (68%) | 60-76% | 99 | 82 | [glm-5.3-flash-r2-pass1](results/glm-5.3-flash-r2-pass1.jsonl) |
| Inkling 2 Small | untrained, hosted API | yes | 85 (66%) | 57-74% | 87 | 80 | [inkling-2-small-guide](results/inkling-2-small-guide.jsonl) |
| DeepSeek V4.1 Flash | untrained, hosted API | yes | 75 (58%) | 50-66% | 75 | 71 | [deepseek-flash-guide](results/deepseek-flash-guide.jsonl) |
| GLM 5.3 Flash | trained, round 1, pass 2 | no | 68 (53%) | 44-61% | 78 | 67 | [glm-5.3-flash-r1-pass2](results/glm-5.3-flash-r1-pass2.jsonl) |
| Inkling 2 Small | trained, round 1, pass 2 | no | 68 (53%) | 44-61% | 73 | 65 | [inkling-2-small-r1-pass2](results/inkling-2-small-r1-pass2.jsonl) |
| Inkling 2 Small | trained, round 1, pass 3 | no | 64 (50%) | 41-58% | 70 | 61 | [inkling-2-small-r1-pass3](results/inkling-2-small-r1-pass3.jsonl) |
| Inkling 2 Small | trained, round 1, pass 1 | no | 61 (47%) | 39-56% | 64 | 59 | [inkling-2-small-r1-pass1](results/inkling-2-small-r1-pass1.jsonl) |
| GLM 5.3 Flash | trained, round 1, pass 3 | no | 56 (43%) | 35-52% | 63 | 54 | [glm-5.3-flash-r1-pass3](results/glm-5.3-flash-r1-pass3.jsonl) |
| GLM 5.3 Flash | trained, round 1, pass 1 | no | 49 (38%) | 30-47% | 59 | 47 | [glm-5.3-flash-r1-pass1](results/glm-5.3-flash-r1-pass1.jsonl) |
| GLM 5.3 | untrained, hosted API | yes | 42 (33%) | 25-41% | 47 | 42 | [glm-5.3-guide](results/glm-5.3-guide.jsonl) |
| Inkling 2 Small | untrained, same setup as training, answers at once | yes | 37 (29%) | 22-37% | 39 | 36 | [inkling-2-small-untrained-direct-guide](results/inkling-2-small-untrained-direct-guide.jsonl) |
| GLM 5.3 Flash | untrained, hosted API | yes | 28 (22%) | 15-30% | 30 | 28 | [glm-5.3-flash-guide](results/glm-5.3-flash-guide.jsonl) |
| GLM 5.3 Flash | untrained, same setup as training, thinks first | no | 12 (9%) | 5-16% | 12 | 12 | [glm-5.3-flash-untrained-think](results/glm-5.3-flash-untrained-think.jsonl) |
| Inkling 2 Small | untrained, same setup as training, thinks first | no | 12 (9%) | 5-16% | 12 | 12 | [inkling-2-small-untrained-think](results/inkling-2-small-untrained-think.jsonl) |
| Inkling 2 Small | untrained, hosted API | no | 10 (8%) | 4-14% | 11 | 10 | [inkling-2-small-noguide](results/inkling-2-small-noguide.jsonl) |
| Inkling 2 Small | untrained, same setup as training, answers at once | no | 9 (7%) | 4-13% | 10 | 9 | [inkling-2-small-untrained-direct](results/inkling-2-small-untrained-direct.jsonl) |
| DeepSeek V4.1 Flash | untrained, hosted API | no | 9 (7%) | 4-13% | 9 | 9 | [deepseek-flash-noguide](results/deepseek-flash-noguide.jsonl) |
| GLM 5.3 Flash | untrained, hosted API | no | 7 (5%) | 3-11% | 7 | 7 | [glm-5.3-flash-noguide](results/glm-5.3-flash-noguide.jsonl) |
| GLM 5.3 | untrained, hosted API | no | 6 (5%) | 2-10% | 7 | 6 | [glm-5.3-noguide](results/glm-5.3-noguide.jsonl) |
| GLM 5.3 Flash | untrained, same setup as training, answers at once | no | 4 (3%) | 1-8% | 4 | 4 | [glm-5.3-flash-untrained-direct](results/glm-5.3-flash-untrained-direct.jsonl) |

Solved of 122 leaves out 7 tasks that a reading on 2026-12-28 found too close to training material ([METHOD.md](METHOD.md), point 3). On those 122, round 3's last pass solves 94 (77%, against 78% on all 129).

## Tokens per solved task

All tokens over all 129 tries (prompt and reply, thinking included), divided by the tasks solved. Reply tokens are the `out_tokens` in each result file; prompts are counted with Inkling's tokenizer without chat formatting: 35,045 tokens over the 129 tasks, 2,441,669 with the guide.

| Model | Guide in prompt | Solved | Tokens per solved task |
|---|---|---|---|
| Inkling 2 Small, untrained, answers at once | no | 9 of 129 | 9,389 |
| Inkling 2 Small, untrained, hosted API, thinks first | yes | 85 of 129 | 31,889 |
| Bloodling (trained, round 3, pass 2) | no | 101 of 129 | 743 |
| Bloodling (trained, round 2, pass 2) | no | 97 of 129 | 781 |
| DeepSeek V4.1 Flash, untrained, hosted API, thinks first | yes | 75 of 129 | 46,199 |

On the 122 tasks: Bloodling round 3 766, untrained with the guide 32,074 (42 times as many), untrained without it 8,982 (12 times as many).

## Whole programs: public problems

The first 100 Ag-LiveCodeBench-X problems (read input, print the answer), one try each. The untrained run that answers at once has 88 of them scored.

| Model | How it answers | Language | Guide in prompt | Solved | Compiled | Mean reply tokens | Answers |
|---|---|---|---|---|---|---|---|
| Bloodling, round 2 | answers at once | Blood | no | 0 of 100 | 0 | 619 | [bloodling-blood](results/public/bloodling-blood.jsonl) |
| Bloodling, round 2 | answers at once | Blood | yes | 4 of 100 | 13 | 592 | [bloodling-blood-guide](results/public/bloodling-blood-guide.jsonl) |
| Bloodling, round 2 | answers at once | Python | no | 63 of 100 | 100 | 519 | [bloodling-python](results/public/bloodling-python.jsonl) |
| untrained Inkling 2 Small | thinks first | Blood | yes | 46 of 100 | 50 | 6,436 | [inkling-2-small-untrained-guide-think](results/public/inkling-2-small-untrained-guide-think.jsonl) |
| untrained Inkling 2 Small | answers at once | Blood | yes | 3 of 88 | 6 | 1,385 | [inkling-2-small-untrained-guide-direct](results/public/inkling-2-small-untrained-guide-direct.jsonl) |

## Whole programs: dev tools

Four small command-line tools, three attempts each, up to 10 tries an attempt. Solved means every visible and hidden case passed.

| Model | How it answers | Guide in prompt | Solved | Attempts |
|---|---|---|---|---|
| Bloodling, round 2 | answers at once | no | 0 of 12 | [tools-bloodling](results/public/tools-bloodling.jsonl) |
| Bloodling, round 2 | answers at once | yes | 0 of 12 | [tools-bloodling-guide](results/public/tools-bloodling-guide.jsonl) |
| untrained Inkling 2 Small | hosted API, thinking set to none, long replies | yes | 8 of 12 | [tools-inkling-2-small-untrained-guide](results/public/tools-inkling-2-small-untrained-guide.jsonl) |
