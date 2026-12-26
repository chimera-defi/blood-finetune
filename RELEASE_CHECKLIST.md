# Before this goes public

Going public needs the owner's explicit yes.

## Science
- [ ] Every table in RESULTS.md filled or removed, with n and intervals
- [ ] Tool bench (EVAL.md): dev tools for every round, final tools once on the release candidate, DeepSeek beside them
- [ ] Both models: base, supervised, supervised + reinforcement learning
- [ ] With and without public code
- [ ] Learning curve
- [ ] Cost per solved task, repeats counted
- [ ] Python before and after
- [ ] Ag-LiveCodeBench-X run in Blood; any problem or test we dropped is stated
- [ ] Overlap report for every test set, including public code
- [ ] Independent review of numbers against raw outputs

## Artifacts
- [ ] Held-out tasks with a canary string
- [ ] Raw outputs of every scored run
- [ ] Training tasks and answers, model terms checked
- [ ] Repo list with commits and licences; no third-party code
- [ ] One command that rescoring the raw outputs runs from a clean clone
- [ ] Exact model ids, SDK and compiler versions, seeds, configs
- [ ] Weights: find out whether Fireworks allows export, and the base model licences
- [ ] Copy of any checkpoint we need before it expires (about 30 days)

## Hygiene
- [ ] No keys, account names, private paths or email addresses, including in git history
- [ ] No unlicensed code in files, outputs or history
- [ ] Licence for code and for data chosen

## Being found
- [ ] PAPER.md finished and its numbers re-derived from raw outputs by an independent reviewer; arXiv if the owner wants it
- [ ] Dataset and model cards on Hugging Face tagged low-resource programming languages, Blood
- [ ] CITATION.cff
- [ ] A note to the Blood project and the awesome-blood lists
