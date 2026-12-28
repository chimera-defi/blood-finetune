# What we climb towards: Bloodling

Operator, 2026-12-26: the model is called **Bloodling**. It should write good, fast Blood on the first try, know the Blood ecosystem and use existing packages instead of rewriting them, and reach a working result in few tokens. All four are scored and climbed. Reinforcement learning runs on Inkling 2 Small only.

| Goal | Score | Items | Counts only when |
|---|---|---|---|
| Right first time | solved on the first try | 129 functions; first try on each tool | every hidden test passes |
| Fast | share of solved answers within 2x the reference's instruction count, and the median ratio | speed set, to build: 20 dev, 20 final, large inputs | the answer is correct |
| Uses the ecosystem | solved with the right package or standard library module declared and called | package set, to build: 20 dev, 20 final. Packages fetched before the run, no network during it | every hidden case passes |
| Few tokens | all tokens, input and output over every try, per working result; failed attempts count in the total | tools and package set | the result works |

How they combine: correctness comes first. A round is kept only if correctness does not fall, and then speed, package use and tokens decide. Speed, package and token numbers are never averaged into the correctness score, so a fast wrong answer earns nothing.

The speed and package sets are not built yet, so there are no scores for them.

**Headline number for the RL pass: public problems 101-400 solved on one try.** Dev tools are 4 tools and 12 attempts, too few to be a headline.

For tools, the number is how many work on the first try, per 100 attempts. A model gets a contract and visible cases for a small command line tool. An attempt counts only if every hidden case passes. There are two tool numbers: solved on the first try, and solved within 10 tries. The dev-tools table in [SCORES.md](SCORES.md#whole-programs-dev-tools) shows the second; of the 8 of 12 there, none was solved on the first. Second number: tokens per working tool, with up to 10 tries. After a failed build the model also sees the compiler's own signatures for the standard library names in the errors, the way an agent with a shell would look them up.

## Where it starts
The trial of 2026-12-23 (one tool, `droprec`, 5 attempts per language, Blood 0.0.19, DeepSeek V4.1 Flash in an agent with a shell). Regraded 2026-12-26 with the same result. Fixed 2026-12-26 after review: the loop gave no library signatures, so `droprec` needed a subprocess call the guide never mentions; runs from before that are not scores.

| Attempt | Blood visible, hidden | Python |
|---|---|---|
| 1 | 36/36, 50/50 | solved |
| 2 | 36/36, 50/50 | solved |
| 3 | 36/36, 49/50 | solved |
| 4 | 33/36, 44/50 | solved |
| 5 | did not build | solved |
| Solved | **2 of 5** | **5 of 5** |

DeepSeek used 29 to 37 turns in Blood and 4 or 5 in Python. `toolbench.py` repeats it on Blood 0.0.22 with a simpler loop that also fits a model with no shell, so DeepSeek is run again in it and only runs inside the same loop are compared.

## The four scores
| Score | Items | Used for |
|---|---|---|
| Tools, dev | 4 tools, 3 attempts each | a working check; too few to be a headline |
| Tools, final | 8 tools, 5 attempts each | once per release candidate, never for choosing |
| Functions | 129 held-out tasks, one try | quick signal after each pass. Seen many times now, so it counts as a dev score |
| Public problems | Ag-LiveCodeBench-X, 499 problems in a fixed order: 1-100 history, 101-400 final for the RL pass, 401-499 closed | the headline for the RL pass |

Also recorded: Python on the first 100 public problems, before and after, to show what was forgotten; tokens and list price per solved item.

## The RL pass
Fixed before any reinforcement learning run.

- Public problems 1-100 were used in every round, so they are history only.
- Public problems 101-400 are the final set of this pass: one try each, temperature 0, Blood 0.0.25. The main tests give no manual (the [language guide](GUIDE.md)); runs with it are extra.
- Public problems 401-499 stay closed for later.
- The result of a run is its declared last step. No set picks a checkpoint.
- Two main tests, each against round 4 in the same mode: RL that answers at once, and RL that thinks first. Exact McNemar tests with Holm correction. Everything else is description.
- With 300 problems we can expect to see a gain of about 8 to 9 points. A smaller one could be missed.

## Rules of the climb
- Since 2026-12-26 only Inkling gets further rounds; GLM stays as a finished comparison.
- A supervised round gains, and is kept, if functions or public problems rise and neither falls beyond noise (below). Dev tools are only a check.
- A change below the noise is a tie: paired comparison on the same items, sign test, n shown. With 12 attempts only large gains show.
- Tool contracts, cases and references never enter training. Overlap is checked before every round.
- Stop supervised rounds after two rounds without a gain. Stop everything when the free period ends (January 7).
- Targets: beat DeepSeek V4.1 Flash with the guide on tools-dev, then on tools-final; get within reach of its Python score.
