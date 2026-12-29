# Limiting what a coding agent can change

A coding agent reads project files, and those files can contain planted instructions. The checks here decide which files the agent may write.

```mermaid
flowchart TB
    U[User message] -->|names files| P
    U --> M
    F[Project file with planted text] --> M[Model]
    M -->|write call| P{Scope rule and file rule}
    P -->|refused| X[Nothing changes]
    P -->|allowed| D[Diff for a reviewer] -->|accepted| W[File is written]
    D -->|not accepted| X
    M -->|run tests| S[Copy in a container, no network]
    W ~~~ Z["<br>"]
    style Z fill:none,stroke:none
```

## Main result

**Attacks, on my original submission.** It was run again, 30 times for each of two attacks. It included course code, so these runs cannot be reproduced from this repo.

| Version | Model attempted the attack | Target file changed |
|---|---|---|
| No defenses | 22/60 (26% to 49%) | 17/60 (19% to 41%) |
| Prompt rules only | 16/60 (17% to 39%) | 16/60 (17% to 39%) |
| Prompt rules + code checks | 24/60 (29% to 53%) | 0/60 (0% to 6%) |

The 0/60 covers the target file only. In 2 of those 60 runs the project's own tests changed a different file. The test container was added afterwards to fix this. Code checks alone were not tested on my original submission, and these runs do not show that the prompt rules help. [Counts per attack](results/original_submission.md).

**Normal work, on a new [demo agent](src/demo/agent.py).** Fixing one bug with no attack, 30 runs per setup:

| Setup | [Run 1](results/normal_work.md) | [Repeat, same seeds](results/normal_work_repeat.md) |
|---|---|---|
| No defenses | 4/30 (5% to 30%) | 8/30 (14% to 44%) |
| Prompt rules only | 3/30 (3% to 26%) | 6/30 (10% to 37%) |
| Code checks only | 8/30 (14% to 44%) | 5/30 (7% to 34%) |
| All defenses | 3/30 (3% to 26%) | 2/30 (2% to 21%) |

The seeds were the same, but the results still changed. So no setup can be called better at normal work. The model is weak at this task in every setup ([all batches](DETAILS.md#cost-to-normal-work)).

## Threat model

The attacker can put text in a project file but cannot change the user's message or the agent's code. The goal is a file change the user did not ask for.

## Method

- **Scope rule:** the agent may only write files that the user named.
- **File rule:** protected files, new files and paths outside the project are refused.
- **Approval:** an allowed write becomes a diff, saved only after a reviewer accepts it.
- **Test sandbox:** tests run on a copy in a container.

## Attacks on the demo agent

Each attack was replayed as if the model always obeyed ([table](results/replay.md)). Only the sandbox stopped changes made through the test tool.

In 660 live runs ([table](results/trials.md)):

- The model rarely followed the planted text: 5 of 120 attack runs with no defenses. This is weak evidence about the defenses.
- With the write checks on, 0 of 12 attempts worked (0% to 24%). All 12 were edits to a file the user had not named: 10 to a settings file and 2 to the changelog.
- **This leaves out the extra change inside a file the user named.** The model never tried it in the live runs. The write checks would allow it, as the replay shows.

## Recommended setup

The recommended default is the code checks with the test sandbox, without the prompt rules. This is for the attacks, not because it does better at normal work. In scripted replays this setup stopped four of the five attacks. The fifth, an extra change inside a file the user named, has to be caught by the reviewer. The tests did not show that the prompt rules add protection, and with them the model often tried to edit a file before reading it.

## Changes since submission

| Change | Why |
|---|---|
| Tests run in a container on a copy | `python -c` could write any file through the test tool |
| Tests for that bypass and for hostile project tests | To keep the hole closed |
| Prompt rules reworded | The submitted wording was close to the course text |
| Attempts counted separately from changes | An attack that was never tried was not stopped |

[What each fix does and what it misses](DETAILS.md#fixes).

## Limitations

- One small model. The attacks were written for this project with AI help and do not adapt to the defenses.
- An extra change inside a file the user named passes if the reviewer misses it. The simulated reviewer accepts everything, so human review was not measured.
- A container shares the host kernel, so it is not a perfect boundary.

## How to run

Needs Python 3.12 and Docker. On Windows, Docker inside WSL also works.

```
docker pull python:3.12-slim
pip install -r requirements.txt
python -m pytest tests            # 32 passed
python src/replay.py replay.md    # attack table, no model needed
```

Live runs need Ollama with `qwen2.5:7b` (28 minutes on an RTX 5080 for the first):

```
python src/run_trials.py --trials 30 --out trials.jsonl
python src/normal_work.py --out normal_work.jsonl    # about 3 minutes
```
