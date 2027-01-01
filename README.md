# Bloodling

**An open model that learned to write [Blood](https://github.com/anomalyco/blood), a programming language so new that AI models hardly know it. It went from 9 to 105 of 129 test tasks solved, one try each.** Without 7 tasks found [too close to training material](METHOD.md), it is 9 to 98 of 122.

[Scores](#scores) · [Tokens](#tokens) · [One real task](#one-real-task) · [Where it wins](#where-it-wins-and-where-it-doesnt) · [How](#how-it-was-made) · [Next](#whats-next) · [Try it](#try-it-and-tell-us-what-you-need) · [Details](#details)

**How we made it, step by step, with charts and the film:** [chimericlabs.xyz/research/bloodling](https://chimericlabs.xyz/research/bloodling/)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/hero-dark.svg">
  <img src="img/hero-light.svg" alt="Bloodling, a small drop-shaped character. Tasks solved out of 129: 9 before training, 105 after." width="100%">
</picture>

Bloodling is [Inkling 2 Small](https://huggingface.co/thinkingmachines/Inkling-2-Small), an open model from [Thinking Machines](https://thinkingmachines.ai/news/inkling-2-small/), fine-tuned on Blood code. Preview, 28 December 2026, round 4: it is strongest on single functions; whole programs are still weak. "Small" is part of the name: the model has 594 billion parameters, 17 billion of them active at a time, so it runs on several data-center GPUs, not on a laptop.

## Scores

With a 47,000-character [language guide](GUIDE.md) in every prompt, the untrained model solves 86. After round 4, Bloodling solves 105 without it. After round 2 it solved 97 without it and 107 with it; rounds 3 and 4 have not been scored with the guide on these tasks.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/scores-dark.svg">
  <img src="img/scores-light.svg" alt="Bar chart of tasks solved out of 129, one try each. Bloodling round 2 with the guide: 107. Bloodling round 4, no guide: 105. GLM 5.3 Flash, trained in round 2, no guide: 91. Inkling 2 Small, untrained, with the guide: 86. DeepSeek V4.1 Flash, untrained, with the guide: 75. GLM 5.3 Flash, untrained, with the guide: 28. Inkling 2 Small, untrained, no guide: 9." width="100%">
</picture>

Each dot is one task. It counts only if the answer compiles and passes every hidden test.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/grid-dark.svg">
  <img src="img/grid-light.svg" alt="Three grids of 129 dots, one dot per task, filled when solved. Before training: 9. Untrained with the guide: 86. Bloodling, no guide: 105." width="100%">
</picture>

## Tokens

With no guide to read, each answer takes 97% fewer tokens, prompt and reply together. Per solved task, failed tries included, that is 727 tokens, against 31,519 for the untrained model with the guide, which thinks before it answers: 43 times fewer.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/tokens-dark.svg">
  <img src="img/tokens-light.svg" alt="Tokens per answer, prompt plus reply, drawn to scale. Untrained with the guide: 21,012. Bloodling: 592." width="100%">
</picture>

## One real task

Here is one of the 129, with Bloodling's own passing answer.

<!-- blood-finetune held-out tasks, do not train on this file. canary 6f0b6d1e-3c55-4c0e-9a53-blood-heldout-2026 -->

> Given an integer n, return its representation as a Roman numeral using the standard symbols I, V, X, L, C, D, M. Use the subtractive notation for 4, 9, 40, 90, 400, and 900. If n is less than 1 or greater than 3999, return an empty string. The result is always uppercase.
>
> Write exactly this function:
> `pub fn int_to_roman(n: i64) -> str`

```rust
pub fn int_to_roman(n: i64) -> str {
    if n < 1 || n > 3999 { return "" }
    let out = std.bytes.Bytes.with_capacity(16)
    let v = n
    while v >= 1000 { out.push_str("M"); v -= 1000 }
    if v >= 900 { out.push_str("CM"); v -= 900 }
    if v >= 500 { out.push_str("D"); v -= 500 }
    if v >= 400 { out.push_str("CD"); v -= 400 }
    while v >= 100 { out.push_str("C"); v -= 100 }
    if v >= 90 { out.push_str("XC"); v -= 90 }
    if v >= 50 { out.push_str("L"); v -= 50 }
    if v >= 40 { out.push_str("XL"); v -= 40 }
    while v >= 10 { out.push_str("X"); v -= 10 }
    if v >= 9 { out.push_str("IX"); v -= 9 }
    if v >= 5 { out.push_str("V"); v -= 5 }
    if v >= 4 { out.push_str("IV"); v -= 4 }
    while v >= 1 { out.push_str("I"); v -= 1 }
    out.to_str() ?? ""
}
```

Before training, the model wrote `let mut` here. Blood has removed that, so it did not compile.

## Where it wins, and where it doesn't

Bloodling's lead comes from general algorithm tasks. On Blood's own features, the guide does as well.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/kinds-dark.svg">
  <img src="img/kinds-light.svg" alt="Tasks solved by kind, Bloodling against the untrained model with the guide. 92 general algorithm tasks: 73 against 58. 37 tasks on Blood features: 32 against 28, level." width="100%">
</picture>

- Against the untrained model with the guide, round 4 Bloodling won 30 tasks and lost 11 (sign test, p = 0.004).
- With the guide in both prompts, round 2 Bloodling won 28 tasks and lost 7 against the untrained model.
- From round 3 to round 4, 101 to 105 is within run-to-run noise: 11 tasks gained, 7 lost.
- These are single functions. Whole programs are weaker: answering at once without the guide, round 4 solves 20 of 100 public problems in Blood (60 in Python), against 0 in Blood before training. With the guide and thinking first it solves 65, against 45 for the untrained model [in the same setup](SCORES.md#whole-programs-public-problems).
- DeepSeek V4.1 Flash wrote the tasks and the training answers. Outside tasks may be harder.
- We have not tested the largest commercial models.

## How it was made

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/how-dark.svg">
  <img src="img/how-light.svg" alt="How Bloodling was trained: set 302 small tasks with tests, let the Blood compiler and tests mark the answers, train on the passes plus public code, test on 129 new tasks, then go again." width="100%">
</picture>

Rounds 1 and 2 taught it 302 small tasks with checked answers, 96 fix-the-error examples and 600 functions from public Blood code. Round 3 added 150 solved whole programs and 50 repaired ones; round 4 had 324 and 84. Each of those two also trained with 300 other public functions. The test tasks were never trained on as written; [METHOD.md](METHOD.md) lists 7 that are close to training material.

## What's next

Whole programs. On the first 100 public problems, answering at once, Blood solves went from 10 after round 3 to 20 after round 4. Reinforcement learning on whole programs, on public problems 101-400 never used before, without the guide. RL-D answers at once: 47 of 300 before, 85 after. RL-T, which thinks first, solves 139 at once and 184 with thinking, against 85 for round 4 with thinking. Plain supervised training on RL-D's passing answers solves 110 at once; on RL-T's own passing answers it solves 130 at once and 167 with thinking. So supervised training on RL-T's own answers gets most of RL-T's gain; RL-T scores higher in both modes, but neither difference is clear with one run each. One run each; no repeat yet. [Details](SCORES.md#reinforcement-learning-rl-d), [RL-T](SCORES.md#reinforcement-learning-with-thinking-rl-t).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/next-dark.svg">
  <img src="img/next-light.svg" alt="The road ahead: single functions work today, whole programs are trained but still weak, then reinforcement learning on whole programs (at once 139 of 300 public problems, was 47; with thinking 184, was 85), existing Blood packages, fast code and fewer tokens." width="100%">
</picture>

## Try it, and tell us what you need

The weights are not released yet. You can read [every score and answer](SCORES.md) and rerun the tests.

**Would you use a Blood model? Open an issue and say what for.** Real Blood tasks that models get wrong help most. Interest decides how far we go: more rounds, model weights, or the same recipe for another language.

How does Blood compare with another new language? [Blood and CleverLang, side by side](comparison/).

**Please do not train on `heldout.jsonl`, or on the task shown above.** The file carries a canary string so copies can be found.

## Details

<details>
<summary><b>Every model we compared</b></summary>

| Model | Guide in prompt | Solved, one try |
|---|---|---|
| **Bloodling (Inkling 2 Small, trained), round 4** | no | **105 of 129 (81%)** |
| **Bloodling, round 3** | no | **101 of 129 (78%)** |
| **Bloodling, round 2** | yes | **107 of 129 (83%)** |
| **Bloodling, round 2** | no | **97 of 129 (75%)** |
| GLM 5.3 Flash, trained, round 2 | no | 91 (71%) |
| Inkling 2 Small, untrained | yes | 86 (67%) |
| Inkling 2 Small, untrained, answers at once | yes | 37 (29%) |
| DeepSeek V4.1 Flash, untrained | yes | 75 (58%) |
| GLM 5.3, untrained | yes | 42 (33%) |
| GLM 5.3 Flash, untrained | yes | 28 (22%) |
| All four, untrained | no | 4 to 12 (3 to 9%), depending on the setup |

- The 9 before training is Inkling answering at once, the way the trained models are tested. GLM 5.3 Flash scored 4 that way.
- DeepSeek ran out of its 64,000 tokens on 8 tasks, so its score could be at most 83.
- [SCORES.md](SCORES.md) has every score, with intervals and the answers behind it.

| Tokens per answer | Prompt | Reply | Total |
|---|---|---|---|
| Untrained, with the guide | 18,928 | 2,085 | 21,012 |
| Bloodling, round 4 | 272 | 320 | 592 |

With the guide in its prompt, round 2 Bloodling reads the guide for every answer and replies with 301 tokens on average.

</details>

<details>
<summary><b>How the training went</b></summary>

- **Method:** LoRA adapters, which are small add-ons to a model's weights. We trained two open models this way, in two rounds, then gave Inkling a third and a fourth.
- **Test:** Blood compiles each answer and runs the hidden tests: 0.0.22 for rounds 1 to 3, 0.0.24 for round 4. [SCORES.md](SCORES.md) names the version for every row.
- **What seems to matter:** more checked tasks. Round 1 had 18 and Inkling peaked at 68 solved. Round 2 had 302 and reached 97 to 100. Round 3 reached 101 to 104 and round 4, with more programs, 105 to 107.
- Round 2 also added the fixes, new functions and more training, so the tasks don't get all the credit.
- A third pass over the small round 1 set helped neither model.
- DeepSeek V4.1 Flash wrote the answers with the guide in its prompt and several tries at each task.

More in [METHOD.md](METHOD.md) and [DATA.md](DATA.md).

</details>

<details>
<summary><b>Limits, in full</b></summary>

- The trained scores are from the last training pass, not the best one. A pass earlier, Inkling had 107 in round 4, 104 in round 3 and 100 in round 2; all three differences are within the noise.
- The training and test tasks came from the same generator. Topics were kept apart, but outside tasks may be harder.
- One of the public functions of rounds 1 and 2, `lower_bound`, shares its name with a test task. That could affect one result.
- GLM's round 2 score of 91 against untrained Inkling's 86 is a tie.
- The untrained models that think first, run in our own training setup without the guide, were stopped at 12,000 tokens. That cut off 10 of Inkling's 129 answers, leaving them with no code, and 23 of GLM 5.3 Flash's. In the hosted runs on our 129 tasks, answers cut off at 12,000 were asked again with a higher limit. On the public problems, the hosted untrained Inkling kept that limit: it cut off 17 of 100 answers, 16 with no code.

</details>

<details>
<summary><b>The next round</b></summary>

- **Whole programs are not solved yet.** Four small command-line tools, three attempts each, up to 10 tries an attempt: round 4 Bloodling solved 1 of 12 with the guide and 0 without; round 2 solved 0.
- **100 public problems** that read input and print an answer: answering at once without the guide, round 2 Bloodling solved 0, round 3 10 and round 4 20 ([answers](SCORES.md#whole-programs-public-problems)).
- **With the guide and thinking first**, round 4 solves 65 of the 100 and the untrained model 45 in the same setup. The older hosted untrained run, a different setup, solved 46.
- **On the dev tools the untrained model does better:** 8 of 12 attempts on the hosted API with thinking set to none and long replies; Bloodling answers at once.
- **Reinforcement learning on whole programs (RL-D)**: public problems 101-400, at once, no guide: 47 of 300 before, 85 after. With the guide on 101-200: 29 to 35 of 100, within noise. On 122 single functions it is 96 against 98, no gain. The control, round 4 given plain supervised training on RL-D's own passing answers, solves 110 of 300 on 101-400, so RL-D did not beat plain training there. [SCORES](SCORES.md#reinforcement-learning-rl-d).
- **RL-T, with thinking**: public problems 101-400, no guide: 139 of 300 at once and 184 with thinking, against round 4's 85 with thinking. Its supervised control, CTRL-T (plain training on RL-T's own passing answers), solves 130 at once and 167 with thinking. RL-T is ahead in both modes, but neither difference is clear with one run each (paired exact sign test, p = 0.31 and 0.075), and they are not shown equal either. Thinking costs 7,058 reply tokens per solved problem for RL-T, against 3,070 at once; CTRL-T costs 5,582, against 2,956 at once. 45 of 300 RL-T thinking answers hit the 12,000-token cap, and 33 of 300 CTRL-T thinking answers. Not scored yet: the 129 function tasks, Python, the guide runs. [SCORES](SCORES.md#reinforcement-learning-with-thinking-rl-t).
- **Four goals:** right on the first try, fast programs, existing packages instead of rewritten code, and few tokens per working result. [EVAL.md](EVAL.md) says how we score them.

</details>

<details>
<summary><b>What is in this repo, and how to check a score</b></summary>

| Path | Holds |
|---|---|
| [SCORES.md](SCORES.md), [results/](results/) | every score and every answer |
| [heldout.jsonl](heldout.jsonl) | the 129 tasks and their tests. Please do not train on them |
| [METHOD.md](METHOD.md), [DATA.md](DATA.md) | how it was done and where the data came from |
| [PAPER.md](PAPER.md) | outline of the write-up |
| [EVAL.md](EVAL.md) | what we score next, and how |
| [code/](code/) | the scripts |
| [GUIDE.md](GUIDE.md) | the guide used in the prompts, taken from Blood 0.0.22 |

To check any score again:

```sh
python3 code/rescore.py results/FILE.jsonl
```

It needs Linux, bubblewrap and the Blood version SCORES.md names for the row, in `~/.blood/bin`, or its path in `BLOOD_BIN`.

</details>

**Licences:** code is [MIT](LICENSE); tasks and results are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The guide is © 2026 Anomaly, MIT, licence in [GUIDE-LICENSE](GUIDE-LICENSE). Blood is made by [Anomaly](https://github.com/anomalyco/blood).
