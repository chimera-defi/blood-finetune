# Method

1. **Tasks.** Topics are split into train and test before any task is written. Algorithm tasks take expected values from a Python reference, cross-checked by a second model. Blood-specific tasks must compile and pass with their own solution.
2. **Judge.** Blood compiles the answer (0.0.22 for rounds 1 to 3, 0.0.24 for round 4) and runs hidden tests in a sandbox with no network. A task counts only if every test passes.
3. **Overlap.** A training task is dropped if it shares a name, or more than 20% of its 8-word runs, with any test task. The same check on public functions was added after rounds 1 and 2 had started. Run on the public functions of all four rounds, it finds one: `lower_bound`, which shares only its name with a test task. On 2026-12-28 a reader pass over the closest pairs found 7 of the 129 test tasks too close; the automatic check had passed them. One is `lower_bound`. The other six are the same small task as a whole program. `int_to_roman` and `roman_to_int` match a program trained on in rounds 3 and 4. Programs matching `generate_spiral_matrix` and `merge_intervals` were trained on in round 4. The program matching `competition_rank` and `dense_rank` was not used in rounds 1 to 4; those 2 tasks are left out too. Scores without the 7 are in [SCORES.md](SCORES.md).
4. **Supervised training.** Tasks with passing answers, broken-to-fixed pairs, and documented functions from public code.
5. **Reinforcement learning.** Starts from the best supervised checkpoint. Reward is 1 when every test passes, otherwise 0.
6. **Scoring.** Before training, after each pass, and after reinforcement learning. Models are scored with and without the language guide; of the trained ones, the 129 tasks were scored with it only after round 2; rounds 3 and 4 were scored with it on public problems.

Steps 1 to 4 are done for four rounds; rounds 3 and 4, on Inkling only, added solved whole programs and repairs. Step 5: the first run started on 28 December 2026 and has not been scored.

The base model of Bloodling is [Inkling 2 Small](https://huggingface.co/thinkingmachines/Inkling-2-Small) from Thinking Machines (Apache 2.0). We fine-tuned it with LoRA adapters; we did not pre-train it.

## Runs so far
| Round | Checked tasks | Failed-answer fixes | Public functions | Learning rate | Passes |
|---|---|---|---|---|---|
| 1 | 18 | 0 | 300 | 1e-4 | 3 |
| 2, continued from round 1 | 302 | 96 | 300 others | 5e-5 | 2 |
| 3, Inkling only, continued from round 2; plus 150 whole programs and 50 repairs | 302 | 96 | 300 others | 5e-5 | 2 |
| 4, Inkling only, continued from round 3; plus 324 whole programs and 84 repairs | 302 | 96 | 300 others | 5e-5 | 2 |

## Prior work this builds on
- MultiPL-T, arXiv 2308.09895: translate Python functions, keep those that pass tests.
- Agnostics, arXiv 2508.04865: reinforcement learning from language-independent input/output tests.
- Selective Left-Shift, arXiv 2607.07748: supervised training first, then reinforcement learning; Julia and Ballerina.
