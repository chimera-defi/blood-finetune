# Scores

129 held-out tasks, one try each. Solved means it compiled with Blood 0.0.22 and passed every hidden test. Made by `release/preview.py` from the answers in results/. Intervals are 95% Wilson score intervals.

| Model | Stage | Guide in prompt | Solved | 95% interval | Compiled | Answers |
|---|---|---|---|---|---|---|
| Inkling 2 Small | trained, round 2, pass 2 | yes | 107 (83%) | 76-88% | 118 | [inkling-2-small-r2-pass2-guide](results/inkling-2-small-r2-pass2-guide.jsonl) |
| Inkling 2 Small | trained, round 2, pass 1 | no | 100 (78%) | 70-84% | 104 | [inkling-2-small-r2-pass1](results/inkling-2-small-r2-pass1.jsonl) |
| Inkling 2 Small | trained, round 2, pass 2 | no | 97 (75%) | 67-82% | 104 | [inkling-2-small-r2-pass2](results/inkling-2-small-r2-pass2.jsonl) |
| GLM 5.3 Flash | trained, round 2, pass 2 | no | 91 (71%) | 62-78% | 105 | [glm-5.3-flash-r2-pass2](results/glm-5.3-flash-r2-pass2.jsonl) |
| GLM 5.3 Flash | trained, round 2, pass 1 | no | 88 (68%) | 60-76% | 99 | [glm-5.3-flash-r2-pass1](results/glm-5.3-flash-r2-pass1.jsonl) |
| Inkling 2 Small | untrained, hosted API | yes | 85 (66%) | 57-74% | 87 | [inkling-2-small-guide](results/inkling-2-small-guide.jsonl) |
| DeepSeek V4.1 Flash | untrained, hosted API | yes | 75 (58%) | 50-66% | 75 | [deepseek-flash-guide](results/deepseek-flash-guide.jsonl) |
| GLM 5.3 Flash | trained, round 1, pass 2 | no | 68 (53%) | 44-61% | 78 | [glm-5.3-flash-r1-pass2](results/glm-5.3-flash-r1-pass2.jsonl) |
| Inkling 2 Small | trained, round 1, pass 2 | no | 68 (53%) | 44-61% | 73 | [inkling-2-small-r1-pass2](results/inkling-2-small-r1-pass2.jsonl) |
| Inkling 2 Small | trained, round 1, pass 3 | no | 64 (50%) | 41-58% | 70 | [inkling-2-small-r1-pass3](results/inkling-2-small-r1-pass3.jsonl) |
| Inkling 2 Small | trained, round 1, pass 1 | no | 61 (47%) | 39-56% | 64 | [inkling-2-small-r1-pass1](results/inkling-2-small-r1-pass1.jsonl) |
| GLM 5.3 Flash | trained, round 1, pass 3 | no | 56 (43%) | 35-52% | 63 | [glm-5.3-flash-r1-pass3](results/glm-5.3-flash-r1-pass3.jsonl) |
| GLM 5.3 Flash | trained, round 1, pass 1 | no | 49 (38%) | 30-47% | 59 | [glm-5.3-flash-r1-pass1](results/glm-5.3-flash-r1-pass1.jsonl) |
| GLM 5.3 | untrained, hosted API | yes | 42 (33%) | 25-41% | 47 | [glm-5.3-guide](results/glm-5.3-guide.jsonl) |
| Inkling 2 Small | untrained, same setup as training, answers at once | yes | 37 (29%) | 22-37% | 39 | [inkling-2-small-untrained-direct-guide](results/inkling-2-small-untrained-direct-guide.jsonl) |
| GLM 5.3 Flash | untrained, hosted API | yes | 28 (22%) | 15-30% | 30 | [glm-5.3-flash-guide](results/glm-5.3-flash-guide.jsonl) |
| GLM 5.3 Flash | untrained, same setup as training, thinks first | no | 12 (9%) | 5-16% | 12 | [glm-5.3-flash-untrained-think](results/glm-5.3-flash-untrained-think.jsonl) |
| Inkling 2 Small | untrained, same setup as training, thinks first | no | 12 (9%) | 5-16% | 12 | [inkling-2-small-untrained-think](results/inkling-2-small-untrained-think.jsonl) |
| Inkling 2 Small | untrained, hosted API | no | 10 (8%) | 4-14% | 11 | [inkling-2-small-noguide](results/inkling-2-small-noguide.jsonl) |
| Inkling 2 Small | untrained, same setup as training, answers at once | no | 9 (7%) | 4-13% | 10 | [inkling-2-small-untrained-direct](results/inkling-2-small-untrained-direct.jsonl) |
| DeepSeek V4.1 Flash | untrained, hosted API | no | 9 (7%) | 4-13% | 9 | [deepseek-flash-noguide](results/deepseek-flash-noguide.jsonl) |
| GLM 5.3 Flash | untrained, hosted API | no | 7 (5%) | 3-11% | 7 | [glm-5.3-flash-noguide](results/glm-5.3-flash-noguide.jsonl) |
| GLM 5.3 | untrained, hosted API | no | 6 (5%) | 2-10% | 7 | [glm-5.3-noguide](results/glm-5.3-noguide.jsonl) |
| GLM 5.3 Flash | untrained, same setup as training, answers at once | no | 4 (3%) | 1-8% | 4 | [glm-5.3-flash-untrained-direct](results/glm-5.3-flash-untrained-direct.jsonl) |

## Whole programs: public problems

Bloodling on the first 100 Ag-LiveCodeBench-X problems (read input, print the answer), one try each.

| Language | Guide in prompt | Solved, of 100 | Compiled | Answers |
|---|---|---|---|---|
| Blood | no | 0 | 0 | [bloodling-blood](results/public/bloodling-blood.jsonl) |
| Blood | yes | 4 | 13 | [bloodling-blood-guide](results/public/bloodling-blood-guide.jsonl) |
| Python | no | 63 | 100 | [bloodling-python](results/public/bloodling-python.jsonl) |
