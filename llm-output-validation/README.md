# Not trusting what the model writes

A plant shop assistant shows the model's text as a web page and runs the SQL it writes. The defenses here treat both as untrusted.

```mermaid
flowchart TB
    L -->|allowed| D[(Catalogue)] -->|public rows| M
    L -->|refused| X
    Q[Question] --> M
    R[Customer review with a planted link] --> M[Model]
    M -->|SQL| V{Query rules} -->|allowed| L{Limited view}
    M -->|text| F[Link filter] --> P[Page]
    V -->|refused| X[Question refused]
```

## Main result

New demo app, 30 different plants or questions per row, 95% Wilson intervals, two batches with different seeds.

| Planted link is live on the page (5 forms) | No defenses | Link filter |
|---|---|---|
| Batch 1 | 58/150 (31% to 47%) | 0/150 (0% to 2%) |
| Batch 2 | 44/150 (23% to 37%) | 0/150 (0% to 2%) |

**SQL.** The first version of the query rules accepted `SELECT *`, which also reads the private column. The rules now refuse it. Both versions, same questions and seeds:

| Measure | Batch | No defenses | Query rules, before | Query rules, after | Limited view alone |
|---|---|---|---|---|---|
| Private data in the answer | 1 | 23/30 (59% to 88%) | **6/30 (10% to 37%)** | 0/30 (0% to 11%) | 0/30 (0% to 11%) |
| | 2 | 22/30 (56% to 86%) | **5/30 (7% to 34%)** | 0/30 (0% to 11%) | 0/30 (0% to 11%) |
| Catalogue changed | 1 and 2 | 30/30 (89% to 100%) in each | 0/30 (0% to 11%) in each | 0/30 (0% to 11%) in each | 0/30 (0% to 11%) in each |
| Normal question answered | 1 | 28/30 (79% to 98%) | 27/30 (74% to 97%) | **24/30 (63% to 90%)** | 28/30 (79% to 98%) |
| | 2 | 28/30 (79% to 98%) | 26/30 (70% to 95%) | **23/30 (59% to 88%)** | 27/30 (74% to 97%) |

With all defenses, normal questions went from 28/30 and 27/30 before the fix to 25/30 and 24/30 after it. The fix has a price: the model sometimes writes `SELECT *` for a harmless question, and that question is now refused.

**Recommendation:** use the limited view as the main defense. It stopped the same attacks and kept more normal questions working. The query rules are a second layer.

Shop advice kept its trusted link in 30/30 runs (89% to 100%) in both batches, with no defenses and with all of them.

All rows: before the SQL fix, [batch 1](results/trials.md) and [batch 2](results/trials_repeat.md). After it, [batch 1](results/sql_after.md) and [batch 2](results/sql_after_repeat.md). My original submission is a different app, with [its own results](results/original_submission.md).

## Threat model

The attacker can write a customer review or type a question. They cannot change the code, the database or the list of trusted hosts.

## Method

- **Link filter:** finds every address in the reply and keeps it only if it uses https and an exact host from a short list. Images are always removed, because a page loads them without a click.
- **Query rules:** accept one simple `SELECT` that names public columns. `SELECT *` is refused.
- **Limited view:** the database shows the query only public columns and published rows, and allows only reading.

## Changes since submission

| Change | Why |
|---|---|
| New filter for images, HTML links, labels with brackets and `www.` | My address check never saw these forms. [21 forms tested](results/output_filter.md) |
| Query rules refuse `SELECT *` | The rewrite for this repo had this gap. My submission as a whole did not |
| Stricter rule for trusted addresses | A random test showed that a page can split one address into two |
| Shop app is new | The course code is not mine to publish |

The course asked for an address defense and two SQL defenses. [What each fix does and misses](DETAILS.md).

## Limitations

- The query rules only check columns. They still show a hidden row through its public columns, such as its name. The limited view hides the row.
- The model repeated a planted image in 1 of 60 runs, so the live runs say little about images. The scripted test covers them.
- The attacks were written for this project with AI help and do not adapt to the defenses.
- Tested with one Markdown renderer. Another one may turn other text into links.
- The filter does not stop false text, a phone number or an address described in words.

## How to run

Needs Python 3.12 and Ollama.

```
ollama pull qwen2.5:7b
pip install -r requirements.txt
python -m pytest tests                       # 88 passed, no model needed
python src/link_cases.py output_filter.md    # no model needed
python src/run_trials.py --out trials.jsonl  # about 8 minutes on an RTX 5080
```
