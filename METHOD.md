# Method

1. **Tasks.** Topics are split into train and test before any task is written. Algorithm tasks take expected values from a Python reference, cross-checked by a second model. Blood-specific tasks must compile and pass with their own solution.
2. **Judge.** Blood compiles the answer (0.0.22 for rounds 1 to 3, 0.0.24 for round 4, 0.0.25 for RL-D, RL-T and CTRL-T) and runs hidden tests in a sandbox with no network. A task counts only if every test passes.
3. **Overlap.** A training task is dropped if it shares a name, or more than 20% of its 8-word runs, with any test task. The same check on public functions was added after rounds 1 and 2 had started. Run on the public functions of all four rounds, it finds one: `lower_bound`, which shares only its name with a test task. On 2026-12-28 a reader pass over the closest pairs found 7 of the 129 test tasks too close; the automatic check had passed them. One is `lower_bound`. The other six are the same small task as a whole program. `int_to_roman` and `roman_to_int` match a program trained on in rounds 3 and 4. Programs matching `generate_spiral_matrix` and `merge_intervals` were trained on in round 4. The program matching `competition_rank` and `dense_rank` was not used in rounds 1 to 4; those 2 tasks are left out too. Scores without the 7 are in [SCORES.md](SCORES.md).
4. **Supervised training.** Tasks with passing answers, broken-to-fixed pairs, and documented functions from public code.
5. **Reinforcement learning.** Starts from the round 4 supervised model. Reward is 1 when every test passes, otherwise 0. The partial score that [reward.py](code/reward.py) also computes is only logged, not trained on (`--binary`).
6. **Scoring.** Before training, after each pass, and after reinforcement learning. Models are scored with and without the language guide; of the trained ones, the 129 tasks were scored with it only after round 2; rounds 3 and 4 were scored with it on public problems.

Steps 1 to 4 are done for four rounds; rounds 3 and 4, on Inkling only, added solved whole programs and repairs. Step 5 has two runs, RL-D and RL-T, below; their results are in [SCORES.md](SCORES.md#reinforcement-learning-rl-d) and [SCORES.md](SCORES.md#reinforcement-learning-with-thinking-rl-t), with RL-D's control in the first and RL-T's control in the second.

The base model of Bloodling is [Inkling 2 Small](https://huggingface.co/thinkingmachines/Inkling-2-Small) from Thinking Machines (Apache 2.0). We fine-tuned it with LoRA adapters; we did not pre-train it.

## Runs so far
| Round | Checked tasks | Failed-answer fixes | Public functions | Learning rate | Passes |
|---|---|---|---|---|---|
| 1 | 18 | 0 | 300 | 1e-4 | 3 |
| 2, continued from round 1 | 302 | 96 | 300 others | 5e-5 | 2 |
| 3, Inkling only, continued from round 2; plus 150 whole programs and 50 repairs | 302 | 96 | 300 others | 5e-5 | 2 |
| 4, Inkling only, continued from round 3; plus 324 whole programs and 84 repairs | 302 | 96 | 300 others | 5e-5 | 2 |

RL-D is reinforcement learning on whole programs, run with [code/rl.py](code/rl.py) and [code/reward.py](code/reward.py), started from the round 4 supervised model. Settings: `--total 120 --programs --groups 4 --samples 8 --max-tokens 4000 --max-seq-len 16384 --lr 3e-5 --concurrency 2 --binary --fresh-opt --seed 1`, with `--holdout` to leave task ids out of training. It stopped at its 36-hour time limit after 78 of the 120 planned steps. It was trained on 253 program tasks; 75 new ones of the same kind were scored with it.

RL-T is the same kind of run with thinking, from the same round 4 model: 60 training steps, effort 0.2, guide off, up to 12,000 sampled tokens, 4 groups of 8 per step, seed 1, fresh optimizer, reward 1 only when every test passes, and the thinking tokens trained too. Only the text part is graded. Its results are in [SCORES.md](SCORES.md#reinforcement-learning-with-thinking-rl-t).

`code/rl.py` has an `--advantage std|pass` flag. `std` (the default) is the normalised reward that rl.py always used before the flag existed; `pass` gives 1 for a passing sample and 0 otherwise, and keeps groups with at least one pass. RL-D and RL-T did not use `pass`.

The control, CTRL, is supervised training with [code/sft.py](code/sft.py) from the same round 4 model on RL-D's passing answers (`--replay`): every passing answer in the groups RL-D trained on, 1,456 in all, one update per RL-D step in the same order (78 updates), learning rate 3e-5, with the same task ids held out.

CTRL-T is the matching supervised control for RL-T, with the same round 4 start and ordinary supervised training on RL-T's own passing rollouts: 1,137 examples, 60 updates, one per RL-T step, replayed in order, learning rate 3e-5, guide off, same task ids held out. Its results are in [SCORES.md](SCORES.md#reinforcement-learning-with-thinking-rl-t).

[rescore.py](code/rescore.py) checks only the 129 held-out functions (it reads `heldout.jsonl`). The public rows carry compiled and passed from the 0.0.25 run and are not rechecked by it.

## Prior work this builds on
- MultiPL-T, arXiv 2308.09895: translate Python functions, keep those that pass tests.
- Agnostics, arXiv 2508.04865: reinforcement learning from language-independent input/output tests.
- Selective Left-Shift, arXiv 2607.07748: supervised training first, then reinforcement learning; Julia and Ballerina.
