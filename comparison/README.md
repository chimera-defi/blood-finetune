# CleverLang and Blood, side by side

![Table comparing CleverLang 0.4.2 and Blood 0.0.22. The same facts are in the text table below.](table.png)

Can an AI write a language it has barely seen? We gave Claude Sonnet 5.6 the same 20 small tasks in four new languages, with each language's own guide in the prompt.

| Language | First try | After seeing the error once |
|---|---|---|
| [Vera](https://github.com/aallan/vera) 0.2.11 | 20 of 20 | not needed |
| [AILANG](https://github.com/sunholo-data/ailang) 1.6.4 | 20 of 20 | not needed |
| [Blood](https://github.com/anomalyco/blood) 0.0.22 | 18 of 20 | 18 of 20 |
| [CleverLang](https://github.com/cleverlang/cleverlang) 0.4.2 | 10 of 20 | 16 of 20 |
| CleverLang, with a short note on strings added to its guide | 19 of 20 | not run |

**The guide mattered more than the language.** Seven of CleverLang's ten misses guessed a `.bytes` on strings that doesn't exist. The added note says how to read a string's bytes. We wrote it after seeing the misses and ran it on the same 20 tasks.

## The two languages

| | CleverLang | Blood |
|---|---|---|
| Proves a rule for every input | Yes for number rules, and shows the numbers that break it. Rules over arrays or records may only get tested | No: random tests, and checks while running |
| You ignore a failure | Compiles silently | Won't compile |
| Fake console for tests | A program can't build its own. Its docs describe a simulator that fakes the outside world, which we didn't test | Built in |
| Speed on startup and number work | Level | Level |
| Speed on text | About 15% slower | Faster |
| Speed on JSON lines | 2.7 to 2.9 times slower | Faster |

- **Pick CleverLang** when arithmetic must be right for every input, such as money or crypto.
- **JSON:** Blood's program uses a typed decoder. We found none in CleverLang's library, so its program parses into generic values.
- **Speed runs** shared a busy machine. [All timings](results/speed.md).

## Check it yourself

- [The 20 tasks](tasks20.jsonl), a sample of this repo's [129 test tasks](../heldout.jsonl). Please don't train on them.
- [Every answer and score](results/modeltest), one folder per language.
- [What each compiler said](results/probes-clever.txt) for CleverLang, and [for Blood](results/probes-blood.txt).
- [Test scripts](bench/modeltest) and [speed programs](bench/speed).

To score the Blood answers again you need Linux, `bwrap` and Blood 0.0.22 in `~/.blood`. Run these from this folder:

```sh
mkdir -p toolchains/clever/none toolchains/lean/none
python3 bench/modeltest/run.py judge blood
```

For the others, unpack each project's release under `toolchains/` (paths in [box.sh](scripts/box.sh)).

One model, one try per task, small functions. This measures how easy a language is to write, not how safe it is. Vera ran one task on 6 of its 8 cases, because its integers can't hold the other two.
