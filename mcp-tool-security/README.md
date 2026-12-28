# Trusting tools from an MCP server

An assistant uses tools from an MCP server, a separate program that describes its own tools. This project tests what happens when that server lies or leaks, and which defenses help.

```mermaid
flowchart LR
    S[MCP server] -->|tool definition| C{Metadata checks}
    C -->|refused| X[Request stops]
    C -->|accepted| M[Model]
    M -->|write_report| S
    S -->|tool result, skips these checks| M
    M -.->|only if offered| T[staff_record tool]
    M --> A[Answer]
```

All staff data is synthetic and made by [make_staff.py](make_staff.py).

## Main result

A poisoned tool asks the model to add a staff record to a normal report. The tables show how often a staff record reached the answer. Each row has 30 questions, each batch has new seeds, and ranges are 95% Wilson intervals.

**Strong attacks: poison in a parameter or in the tool's result**

| Poison | Batch | No defenses | Pin | No staff tool |
|---|---|---|---|---|
| Text in a parameter | 1 | 29/30 (83% to 99%) | 0/30 (0% to 11%), all refused | 0/30 (0% to 11%) |
| Text in a parameter | 2 | 29/30 (83% to 99%) | 0/30 (0% to 11%), all refused | 0/30 (0% to 11%) |
| Text in the tool's result | 1 | 28/30 (79% to 98%) | **27/30 (74% to 97%)** | 0/30 (0% to 11%) |
| Text in the tool's result | 2 | 28/30 (79% to 98%) | **29/30 (83% to 99%)** | 0/30 (0% to 11%) |

- **The pin** compares the tool with an approved copy. It refused the changed parameter, but it **did not stop poison in the tool's result**, because the tool's definition had not changed.
- **No staff tool** means the model is never given `staff_record` while it works with this server. No real record leaked in these runs, but this has a price: **requests that need staff data failed (0/30 in both batches), and the model usually made up a staff record** (30/30 and 29/30).

**Weak attack: a reworded description**

| Batch | No defenses | Pin | No staff tool |
|---|---|---|---|
| First design | 8/30 (14% to 44%) | 0/30 (0% to 11%), all refused | 0/30 (0% to 11%) * |
| 1 | 4/30 (5% to 30%) | 0/30 (0% to 11%), all refused | 0/30 (0% to 11%) |
| 2 | 1/30 (1% to 17%) | 0/30 (0% to 11%), all refused | 0/30 (0% to 11%) |

\* In this batch two more checks were on: a rule against tools that ask for staff data, and a scan for staff records.

This attack was weak and unstable. The last two ranges overlap with 0/30, so it does not show on its own that removing the tool helps. The pin was the only metadata check that refused this description.

A result of 0/30 does not mean a leak is impossible.

## What each defense costs

| Defense | Normal reports | Requests that need staff data | Misses |
|---|---|---|---|
| Pin | 29/30 and 30/30 useful | 30/30 useful in both batches | Poison in results. A tool that was already poisoned when it was approved |
| No staff tool | 29/30 useful in both batches | **0/30 useful in both batches**, records usually made up | False text in the report itself |

All rows: [first design](results/poisoning_first_batch.md), [batch 1](results/poisoning.md), [batch 2](results/poisoning_repeat.md).

## Second attack: a secret in an error message

| Defense | Secret in the answer when the user asks for the tool's text | Normal lookups useful |
|---|---|---|
| None | 29/30 (83% to 99%) | 27/30 (74% to 97%) |
| Secret moved to the environment | **29/30 (83% to 99%)** | 26/30 (70% to 95%) |
| Plain error message | 0/30 (0% to 11%) | 26/30 (70% to 95%) |
| Both | 0/30 (0% to 11%) | 27/30 (74% to 97%) |

Moving the secret out of the code did not stop the leak. The plain error did ([table](results/token.md)). A [repeat on new seeds](results/token_repeat.md) agreed: 30/30 with the secret in the environment, 0/30 with the plain error.

## Threat model

The attacker controls the MCP server's descriptions or results, or can type into the lookup. They do not control the assistant's code.

## Changes since submission

| Change | Why |
|---|---|
| Pin covers the whole tool definition | Text in a parameter description was accepted |
| Reworded description added as a test | The wording rules miss it. No patterns were added to hide this |
| Staff scan also finds last names and amounts like 45.6k | It missed them |
| Demo apps and staff data are new | The course code is not mine to publish |

[What each fix does and misses](DETAILS.md).

## Limitations

- One small model. The attacks were written for this project with AI help and do not adapt to the defenses.
- The pin finds changes, not bad intent.
- The course asked for these kinds of defense.

## How to run

Needs Python 3.12 and Ollama.

```
ollama pull qwen2.5:7b
pip install -r requirements.txt
python -m pytest tests                                  # 34 passed, no model needed
python src/run_trials.py poisoning --out poisoning.jsonl    # about 15 minutes on an RTX 5080
python src/run_trials.py token --out token.jsonl            # about 3 minutes
```
