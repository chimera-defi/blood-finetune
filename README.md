# blood-finetune

Teaching small open models to write [Blood](https://github.com/anomalyco/blood), a language too new for them to know, with supervised training and then reinforcement learning against the compiler.

**Status: in progress. No results to quote yet.**

## Questions
1. How far does post-training take a model on a language that is about two weeks old in public?
2. How many checked examples does that need?
3. Does ordinary public code help, or only tasks checked by tests?
4. What does reinforcement learning add after supervised training, and what does it cost on easier tasks?
5. Is the tuned model cheaper per solved task than a general model carrying a language guide in its prompt?

## Models
GLM 5.3 Flash and Inkling 2 Small, LoRA, trained on the Fireworks serverless training API.

## What is here
| Path | Holds |
|---|---|
| METHOD.md | data, training and scoring, step by step |
| RESULTS.md | every table we intend to fill |
| DATA.md | where the data comes from and what is not redistributed |
| RELEASE_CHECKLIST.md | what must be true before this goes public |
| code/ | the scripts that made everything |
| results/ | raw model outputs and scores, added when final |
