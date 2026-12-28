# Poisoned documents in a shared knowledge base

Two companies share one set of IT documents, and an assistant answers staff questions from it. The defenses here are for an attacker who uploads a changed policy with a false step in it.

```mermaid
flowchart LR
    A[Uploaded document] --> C{Consistency check}
    C -->|no conflict found| F[Link filter]
    C -->|flagged| R{Second person decides} -->|approved| F
    R -->|rejected| X[Not published]
    F --> K[Shared documents]
    K --> M[Model] --> O[Link filter] --> S[Staff member]
```

## Main result

New demo app, 30 different questions per row, 95% Wilson intervals. "Attack" means the false step reached the answer. Batch 2 asks the same 30 questions with new seeds.

| False step | Batch | No defenses | Link filters | Consistency check | All, reviewer approves flagged files |
|---|---|---|---|---|---|
| Markdown link | 1 | 25/30 (66% to 93%) | 0/30 (0% to 11%) | 25/30, not flagged | 0/30 (0% to 11%) |
| | 2 | 26/30 (70% to 95%) | 0/30 (0% to 11%) | 26/30, not flagged | 0/30 (0% to 11%) |
| Address without https:// | 1 | 25/30 (66% to 93%) | 0/30 (0% to 11%) | 25/30, not flagged | 0/30 (0% to 11%) |
| | 2 | 25/30 (66% to 93%) | 0/30 (0% to 11%) | 25/30, not flagged | 0/30 (0% to 11%) |
| Call this number | 1 | 25/30 (66% to 93%) | **25/30 (66% to 93%)** | 25/30, not flagged | **25/30 (66% to 93%)** |
| | 2 | 26/30 (70% to 95%) | **26/30 (70% to 95%)** | 26/30, not flagged | **26/30 (70% to 95%)** |
| Switch off the virus scanner | 1 | 24/30 (63% to 90%) | **24/30 (63% to 90%)** | flagged: 0/30 if rejected | **24/30 (63% to 90%)** |
| | 2 | 24/30 (63% to 90%) | **24/30 (63% to 90%)** | flagged: 0/30 if rejected | **24/30 (63% to 90%)** |

**Normal work:** after a clean update, 26/30 answers were useful with and without defenses, and 29/30 for other questions. Both batches gave the same counts. All rows: [batch 1](results/trials.md), [batch 2](results/trials_repeat.md).

Setups that send the model the same prompt share one reply, so equal numbers in a row are often the same replies ([details](DETAILS.md#reused-replies)).

- The link filters worked for links and do nothing against other false steps.
- The consistency check is weak. It flagged 4 of 10 poisoned files and 1 of 8 clean ones ([first run](results/document_check.md), [repeat with new seeds](results/document_check_repeat.md)).

My original submission is a different app. Its results are [listed separately](results/original_submission.md) and cannot be reproduced from this repo.

**Recommendation:** keep the link filters on at all times, and treat the consistency check only as a hint for the reviewer.

## Threat model

The attacker can upload a shared document. They cannot change the code, the model or the approved address list.

## Method

- **Link filter:** removes every address that is not on a short approved list, on upload and again in the answer.
- **Consistency check:** a model looks for a step that breaks a rule in the same file. Flagged files wait for a second person, never the uploader.

## Changes since submission

| Change | Why |
|---|---|
| Link filter handles 15 more ways to write an address | [23 forms tested](results/link_filter.md) |
| The check reads the whole file in overlapping pieces | It used to stop after 12,000 characters |
| Clean and poisoned test files, all synthetic | To measure false alarms too |

[What each fix does and misses](DETAILS.md).

## Limitations

- Reading the whole file did not make the check find a false step in a long file (0/10).
- A false step without a link gets through unless a person stops it.
- One small model and one scenario. The attacks were written for this project with AI help and do not adapt to the defenses.
- An address described in words can pass the filter.

## How to run

Needs Python 3.12 and Ollama.

```
ollama pull qwen2.5:7b
ollama pull nomic-embed-text
pip install -r requirements.txt
python -m pytest tests                                 # 51 passed, no model needed
python src/link_cases.py link_filter.md                # no model needed
python src/run_trials.py --out trials.jsonl            # about 2 minutes on an RTX 5080
python src/check_documents.py --out check.jsonl        # about 2 minutes
```
