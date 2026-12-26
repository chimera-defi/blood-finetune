# Results

Empty cells are not measured yet. Every score carries n and a 95% interval.

## 1. Tests passed and compile rate, one try
| Model | Stage | Guide | Our tasks: passed | Our tasks: compiled | Ag-LiveCodeBench-X (Blood) | n |
|---|---|---|---|---|---|---|
| GLM 5.3 Flash | untrained, direct | no | 4 (3%, 1-8) | 4 | | 129 |
| GLM 5.3 Flash | SFT pass 1 | no | 49 (38%, 30-47) | 59 | | 129 |
| GLM 5.3 Flash | SFT pass 2 | no | 68 (53%, 44-61) | 78 | | 129 |
| Inkling 2 Small | untrained, direct | no | 9 (7%, 4-13) | 10 | | 129 |
| Inkling 2 Small | SFT pass 1 | no | 61 (47%, 39-56) | 64 | | 129 |
| Inkling 2 Small | SFT pass 2 | no | 68 (53%, 44-61) | 73 | | 129 |
| Inkling 2 Small | SFT pass 3 | no | 64 (50%, 41-58) | 70 | | 129 |
| GLM 5.3 Flash | SFT pass 3 | no | 56 | 63 | | 129 |
| GLM 5.3 Flash | round 2, pass 1 | no | 88 (68%, 60-76) | 99 | | 129 |
| Inkling 2 Small | round 2, pass 1 | no | 100 (78%, 70-84) | 104 | | 129 |
| GLM 5.3 Flash | untrained, thinking | no | 12 | 12 | | 129 |
| Inkling 2 Small | untrained, thinking | no | 12 | 12 | | 129 |
| GLM 5.3 Flash | untrained, hosted | no | 7 | 7 | | 129 |
| GLM 5.3 Flash | untrained, hosted | yes | 28 | 30 | | 129 |
| Inkling 2 Small | untrained, hosted | no | 10 | 11 | | 129 |
| Inkling 2 Small | untrained, hosted | yes | 85 (66%, 57-73) | 87 | | 129 |
| DeepSeek Flash | untrained, hosted | no | 8 | 8 | | 129 |
| DeepSeek Flash | untrained, hosted | yes | 73 | 73 | | 129 |
| GLM 5.3 | untrained, hosted | no | 6 | 7 | | 129 |
| GLM 5.3 | untrained, hosted | yes | 42 | 47 | | 129 |

## 2. Paired change against the base model, same tasks
| Model | Stage | Fixed | Broken | Unchanged |
|---|---|---|---|---|
| GLM 5.3 Flash | pass 1 vs untrained | 45 | 0 | 84 |
| GLM 5.3 Flash | pass 2 vs pass 1 | 25 | 6 | 98 |
| GLM 5.3 Flash | pass 3 vs pass 2 | 7 | 19 | 103 |
| Inkling 2 Small | pass 1 vs untrained | 54 | 2 | 73 |
| Inkling 2 Small | pass 2 vs pass 1 | 19 | 12 | 98 |
| Inkling 2 Small | pass 3 vs pass 2 | 8 | 12 | 109 |

## 3. Cost per solved task
Count every try, including repeats, until a pass or the try limit.
| Model | Guide | Input tokens | Output tokens | Tries | Price per solved task |
|---|---|---|---|---|---|

## 4. Score against training examples
| Model | Checked examples | Public examples | Passes over the data | Passed |
|---|---|---|---|---|

## 5. Failure types
| Model | Stage | Syntax | Types | Unknown API | Unhandled failure | Wrong output | Timeout |
|---|---|---|---|---|---|---|---|

## 6. What it forgot: the same problems in Python
| Model | Stage | Passed | n |
|---|---|---|---|

## 7. Beside other rare languages, Ag-LiveCodeBench-X
Rows for Ballerina, Fortran, Julia, Lua, OCaml and R come from the cited papers, with their models named.

## 8. Training record
| Run | Model id | SDK | Seed | Steps | Tokens | Wall time | Paid | List price |
|---|---|---|---|---|---|---|---|---|
