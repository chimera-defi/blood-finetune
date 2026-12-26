# What we climb towards

**Headline number: working tools per 100 attempts.** A model gets a contract and visible cases for a small command line tool, and up to 30 tries with compiler and test output in between. An attempt counts only if every hidden case passes.

## Where it starts
The trial of 2026-12-23 (one tool, `droprec`, 5 attempts per language, Blood 0.0.19, DeepSeek V4.1 Flash in an agent with a shell). Regraded 2026-12-26 with the same result:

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
| Tools, dev | 4 tools, 5 attempts each | choosing what to do next |
| Tools, final | 8 tools, 5 attempts each | once per release candidate, never for choosing |
| Functions | 129 held-out tasks, one try | quick signal after each pass. Seen many times now, so it counts as a dev score |
| Public problems | Ag-LiveCodeBench-X: first 100 dev, the other 399 final | comparison with other rare languages |

Also recorded: Python on the first 100 public problems, before and after, to show what was forgotten; tokens and list price per solved item.

## Rules of the climb
- Both models get the same rounds. A round is kept if tools-dev rises, or ties while functions or public problems rise.
- A change below the noise is a tie: paired comparison on the same items, sign test, n shown. With 20 attempts only large gains show, so the 129 functions and 100 problems decide close calls.
- Tool contracts, cases and references never enter training. Overlap is checked before every round.
- Stop after two rounds without a gain, or when the free period ends (January 7).
- Targets: beat DeepSeek V4.1 Flash with the guide on tools-dev, then on tools-final; get within reach of its Python score.
