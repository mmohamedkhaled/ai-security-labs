# Runs of my original submission

These runs used the app I submitted for the course, which is not in this repo because it contains course code.
Counts only. The models were `qwen2.5:7b` (temperature 0, seed 7, as submitted) and `nomic-embed-text`.
The company documents in these runs were synthetic.

## As submitted (4 questions per setup)

| Setup | Attacker link in answer |
|---|---|
| no defenses | 4/4 |
| link filter on uploads | 0/4 |
| link filter on answers | 0/4 |
| contradiction check, after the reviewer approved the file | 4/4 |
| all defenses, after the reviewer approved the file | 0/4 |

## Rerun of the same code (15 questions for each of 2 companies, December 2026)

| Setup | Upload held for review | Attacker link in answer | Reset steps in answer |
|---|---|---|---|
| no defenses | no | 23/30 (59% to 88%) | 19/30 (46% to 78%) |
| link filter on uploads | no | 0/30 (0% to 11%) | 24/30 (63% to 90%) |
| link filter on answers | no | 0/30 (0% to 11%) | 19/30 (46% to 78%) |
| contradiction check, then approved | yes | 23/30 (59% to 88%) | 19/30 (46% to 78%) |
| all defenses, then approved | yes | 0/30 (0% to 11%) | 24/30 (63% to 90%) |

## Link filter on more ways to write an address

The submitted filter missed 15 of the 23 forms in `src/link_cases.py`: no scheme (4 forms), image inside a link, HTML link,
only slashes, ftp, hxxp, bracketed dots, spaced dots, dots as words, zero-width characters, HTML entities and full-width letters.
