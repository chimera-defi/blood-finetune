# Data

| Set | Source | Released here |
|---|---|---|
| Held-out tasks | written for this study | yes, with a canary string |
| Training tasks and answers | written by models, kept only when tests pass | yes, once the terms of the models that wrote them are checked |
| Public Blood code | repos listed by Blood Watch | no. A list of repo names, commits and licences will come with the full release; the counts are below |

Some public repos state no licence. They were used for training and their code is not redistributed. Model outputs are checked for long verbatim copies before release.

So far we have checked 294 public repos: 22,628 files, of which 7,409 compile on Blood 0.0.22. They gave 26,538 function pairs, or 19,485 after limiting any one repo to 5%. None of these are in the preview models, which used functions from the main Blood repo: 600 in rounds 1 and 2, and 300 more in each of rounds 3 and 4.
