# Method

1. **Tasks.** Topics are split into train and test before any task is written. Algorithm tasks take expected values from a Python reference, cross-checked by a second model. Blood-specific tasks must compile and pass with their own solution.
2. **Judge.** Blood 0.0.22 compiles the answer and runs hidden tests in a sandbox with no network. A task counts only if every test passes.
3. **Overlap.** A training task is dropped if it shares a name, or more than 20% of its 8-word runs, with any test task. The same check on public functions was added after rounds 1 and 2 had started. Run on the 600 functions they used, it finds one: `lower_bound`, which shares only its name with a test task. On 2026-12-28 a reader pass over the closest pairs found 7 of the 129 test tasks too close; the automatic check had passed them. One is `lower_bound`. The other six are the same small task as a whole program: `int_to_roman` and `roman_to_int` (a program trained on in rounds 3 and 4), `generate_spiral_matrix` and `merge_intervals` (two programs trained on in round 4), `competition_rank` and `dense_rank` (a program written for reinforcement learning, not in rounds 1 to 4). Scores without the 7 are in [SCORES.md](SCORES.md).
4. **Supervised training.** Tasks with passing answers, broken-to-fixed pairs, and documented functions from public code.
5. **Reinforcement learning.** Starts from the best supervised checkpoint. Reward is 1 when every test passes, otherwise 0.
6. **Scoring.** Before training, after each pass, and after reinforcement learning. Models are scored with and without the language guide; of the trained ones, only Bloodling after round 2 has been scored with it.

Steps 1 to 4 are done for three rounds; round 3, on Inkling only, added 150 solved whole programs and 50 repairs. Step 5 has only had a two-step trial and has not been scored.

The base model of Bloodling is [Inkling 2 Small](https://huggingface.co/thinkingmachines/Inkling-2-Small) from Thinking Machines (Apache 2.0). We fine-tuned it with LoRA adapters; we did not pre-train it.

## Runs so far
| Round | Checked tasks | Failed-answer fixes | Public functions | Learning rate | Passes |
|---|---|---|---|---|---|
| 1 | 18 | 0 | 300 | 1e-4 | 3 |
| 2, continued from round 1 | 302 | 96 | 300 others | 5e-5 | 2 |
| 3, Inkling only, continued from round 2; plus 150 whole programs and 50 repairs | 302 | 96 | 300 others | 5e-5 | 2 |

## Prior work this builds on
- MultiPL-T, arXiv 2308.09895: translate Python functions, keep those that pass tests.
- Agnostics, arXiv 2508.04865: reinforcement learning from language-independent input/output tests.
- Selective Left-Shift, arXiv 2607.07748: supervised training first, then reinforcement learning; Julia and Ballerina.
