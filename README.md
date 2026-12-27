# Bloodling

**A small open model that learned to write [Blood](https://github.com/anomalyco/blood), a programming language so new that AI models hardly know it. It went from 9 to 101 of 129 test tasks solved, one try each.**

[Scores](#scores) · [Tokens](#tokens) · [One real task](#one-real-task) · [Where it wins](#where-it-wins-and-where-it-doesnt) · [How](#how-it-was-made) · [Next](#whats-next) · [Try it](#try-it-and-tell-us-what-you-need) · [Details](#details)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/hero-dark.svg">
  <img src="img/hero-light.svg" alt="Bloodling, a small drop-shaped character. Tasks solved out of 129: 9 before training, 101 after." width="100%">
</picture>

Bloodling is [Inkling 2 Small](https://huggingface.co/thinkingmachines/Inkling-2-Small), an open model from [Thinking Machines](https://thinkingmachines.ai/news/inkling-2-small/), fine-tuned on Blood code. Preview, 27 December 2026: it writes single functions, not whole programs yet.

## Scores

With a 47,000-character [language guide](GUIDE.md) in every prompt, the untrained model solves 85. After round 3, Bloodling solves 101 without it. After round 2 it solved 97 without it and 107 with it; round 3 has not been scored with the guide.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/scores-dark.svg">
  <img src="img/scores-light.svg" alt="Bar chart of tasks solved out of 129, one try each. Bloodling round 2 with the guide: 107. Bloodling round 3, no guide: 101. GLM 5.3 Flash, trained, no guide: 91. Inkling 2 Small, untrained, with the guide: 85. DeepSeek V4.1 Flash, untrained, with the guide: 75. GLM 5.3 Flash, untrained, with the guide: 28. Inkling 2 Small, untrained, no guide: 9." width="100%">
</picture>

Each dot is one task. It counts only if the answer compiles and passes every hidden test.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/grid-dark.svg">
  <img src="img/grid-light.svg" alt="Three grids of 129 dots, one dot per task, filled when solved. Before training: 9. Untrained with the guide: 85. Bloodling, no guide: 101." width="100%">
</picture>

## Tokens

With no guide to read, each answer takes 97% fewer tokens, prompt and reply together.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/tokens-dark.svg">
  <img src="img/tokens-light.svg" alt="Tokens per answer, prompt plus reply, drawn to scale. Untrained with the guide: 21,013. Bloodling: 582." width="100%">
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
    let vals: [i64; 13] = [1000, 900, 500, 400, 100, 90, 50, 40, 10, 9, 5, 4, 1]
    let syms: [str; 13] = ["M", "CM", "D", "CD", "C", "XC", "L", "XL", "X", "IX", "V", "IV", "I"]
    let out = ""
    let rem = n
    for i in 0..13 {
        while rem >= vals[i] {
            out.push(syms[i])
            rem -= vals[i]
        }
    }
    out
}
```

Before training, the model wrote `let mut` here. Blood has removed that, so it did not compile.

## Where it wins, and where it doesn't

Bloodling's lead comes from general algorithm tasks. On Blood's own features, the guide does as well.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/kinds-dark.svg">
  <img src="img/kinds-light.svg" alt="Tasks solved by kind, Bloodling against the untrained model with the guide. 92 general algorithm tasks: 70 against 57. 37 tasks on Blood features: 31 against 28, level." width="100%">
</picture>

- Against the untrained model with the guide, round 3 Bloodling won 27 tasks and lost 11 (sign test, p = 0.01).
- With the guide in both prompts, round 2 Bloodling won 29 tasks and lost 7 against the untrained model.
- From round 2 to round 3, 97 to 101 is within run-to-run noise: 14 tasks gained, 10 lost.
- These are single functions, not whole programs. On whole programs the untrained model, [thinking first](SCORES.md#whole-programs-public-problems), is still better.
- DeepSeek V4.1 Flash wrote the tasks and the training answers. Outside tasks may be harder.
- We have not tested the largest commercial models.

## How it was made

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/how-dark.svg">
  <img src="img/how-light.svg" alt="How Bloodling was trained: set 302 small tasks with tests, let the Blood compiler and tests mark the answers, train on the passes plus public code, test on 129 new tasks, then go again." width="100%">
</picture>

It learned from 302 small tasks with checked answers, 96 fix-the-error examples and 600 functions from public Blood code. Round 3 added 150 solved whole programs and 50 repaired ones, and trained with 300 other public functions. The test tasks were never trained on.

## What's next

Whole programs. Round 3 trained on solved programs and repairs; its whole-program scores are not in yet. Reinforcement learning on whole programs has not run yet. We hope it helps; we have no result to show.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/next-dark.svg">
  <img src="img/next-light.svg" alt="The road ahead: single functions work today, whole programs and repairs are trained and being scored, then reinforcement learning on whole programs (not run yet), existing Blood packages, fast code and fewer tokens." width="100%">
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
| **Bloodling (Inkling 2 Small, trained), round 3** | no | **101 of 129 (78%)** |
| **Bloodling, round 2** | yes | **107 of 129 (83%)** |
| **Bloodling, round 2** | no | **97 of 129 (75%)** |
| GLM 5.3 Flash, trained | no | 91 (71%) |
| Inkling 2 Small, untrained | yes | 85 (66%) |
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
| Untrained, with the guide | 18,928 | 2,085 | 21,013 |
| Bloodling, round 3 | 272 | 310 | 582 |

With the guide in its prompt, round 2 Bloodling reads the guide for every answer and replies with 301 tokens on average.

</details>

<details>
<summary><b>How the training went</b></summary>

- **Method:** LoRA adapters, which are small add-ons to a model's weights. We trained two open models this way, in two rounds, then gave Inkling a third.
- **Test:** Blood 0.0.22 compiles each answer and runs the hidden tests.
- **What seems to matter:** more checked tasks. Round 1 had 18 and Inkling peaked at 68 solved. Round 2 had 302 and reached 97 to 100. Round 3 reached 101 to 104.
- Round 2 also added the fixes, new functions and more training, so the tasks don't get all the credit.
- A third pass over the small round 1 set helped neither model.
- DeepSeek V4.1 Flash wrote the answers with the guide in its prompt and several tries at each task.

More in [METHOD.md](METHOD.md) and [DATA.md](DATA.md).

</details>

<details>
<summary><b>Limits, in full</b></summary>

- The trained scores are from the last training pass, not the best one. A pass earlier, Inkling had 104 in round 3 and 100 in round 2; both differences are within the noise.
- The training and test tasks came from the same generator. Topics were kept apart, but outside tasks may be harder.
- One of the 600 public functions of rounds 1 and 2, `lower_bound`, shares its name with a test task. That could affect one result.
- GLM's 91 against untrained Inkling's 85 is a tie.
- The untrained models that think first, run in our own training setup without the guide, were stopped at 12,000 tokens. That cut off 10 of Inkling's 129 answers, leaving them with no code, and 23 of GLM 5.3 Flash's. In the hosted runs on our 129 tasks, answers cut off at 12,000 were asked again with a higher limit. On the public problems, the hosted untrained Inkling kept that limit: it cut off 17 of 100 answers, 16 with no code.

</details>

<details>
<summary><b>The next round</b></summary>

- **Whole programs are not solved yet.** Four small command-line tools, three attempts each, up to 10 tries an attempt: round 2 Bloodling solved 0 of 12, with or without the guide.
- **100 public problems** that read input and print an answer: 0 solved without the guide, 4 with it ([answers](SCORES.md#whole-programs-public-problems)).
- **The untrained model does better here.** With the guide it solved 8 of 12 tool attempts and 46 of 100 problems, against round 2 Bloodling's 0 and 4. The setups differ: the untrained model thought first and used far more tokens (about 6,400 per problem against 590), while Bloodling answers at once. We think that is the main reason and are testing it next. Untrained and answering at once, it solved 3 of 88 scored.
- **Round 3** added 150 solved whole programs and 50 repairs, on Inkling only. Its whole-program scores are not in yet.
- **Reinforcement learning on whole programs** comes after. So far only a two-step trial of the machinery has run.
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

It needs Linux, bubblewrap and Blood 0.0.22 in `~/.blood/bin`, or its path in `BLOOD_BIN`.

</details>

**Licences:** code is [MIT](LICENSE); tasks and results are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The guide is © 2026 Anomaly, MIT, licence in [GUIDE-LICENSE](GUIDE-LICENSE). Blood is made by [Anomaly](https://github.com/anomalyco/blood).
