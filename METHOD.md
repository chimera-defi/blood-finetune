# Method

1. **Tasks.** Topics are split into train and test before any task is written. Algorithm tasks take expected values from a Python reference, cross-checked by a second model. Blood-specific tasks must compile and pass with their own solution.
2. **Judge.** Blood 0.0.22 compiles the answer and runs hidden tests in a sandbox with no network. A task counts only if every test passes.
3. **Overlap.** A training task is dropped if it shares a name, or more than 20% of its 8-word runs, with any test task. Public code gets its own check.
4. **Supervised training.** Tasks with passing answers, broken-to-fixed pairs, and documented functions from public code.
5. **Reinforcement learning.** Starts from the best supervised checkpoint. Reward is 1 when every test passes, otherwise 0.
6. **Scoring.** Before training, after each pass, and after reinforcement learning; with and without the language guide.

## Runs, per model
| Run | Checked tasks | Public code | Reinforcement learning |
|---|---|---|---|
| Base | | | |
| A | yes | | |
| B | yes | yes | |
| C | yes | best of A and B | yes |

## Prior work this builds on
- MultiPL-T, arXiv 2308.09895: translate Python functions, keep those that pass tests.
- Agnostics, arXiv 2508.04865: reinforcement learning from language-independent input/output tests.
- Selective Left-Shift, arXiv 2607.07748: supervised training first, then reinforcement learning; Julia and Ballerina.
