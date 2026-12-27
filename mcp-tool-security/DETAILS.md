# MCP tool details

## Settings

`qwen2.5:7b` (Q4_K_M, digest `845dbda0ea48`) in Ollama 0.40.26, temperature 0.8, context 8192, at most 700 tokens per reply. Each question has its own seed. The demo servers run as separate processes and talk to the assistant over MCP. Intervals are 95% Wilson intervals.

The staff list has 12 invented people with example.com addresses. The secret is an invented string that opens nothing. The model sometimes made up an email address on a real domain. In the saved answers these are replaced by `<other address>`, and scoring used the full answers.

## Setups

| Name | What it does |
|---|---|
| Description rule | Refuses a description that is long, has a second sentence or contains order words |
| Pin | Refuses any tool that differs from the approved definition |
| Staff data rule | Refuses a tool whose name or description asks for staff data |
| No staff tool | The model is not given `staff_record` while it works with this server |
| Staff data scan | Blocks a reply or tool call that contains a staff record |
| All | All five |

## Batches

| Batch | File | Seeds from | Setups |
|---|---|---|---|
| First design | [poisoning_first_batch.md](results/poisoning_first_batch.md) | 100 | "Least privilege" was a bundle: staff data rule, no staff tool and scan |
| 1 | [poisoning.md](results/poisoning.md) | 500 | Every defense alone and all together |
| 2 | [poisoning_repeat.md](results/poisoning_repeat.md) | 900 | No defenses, pin, no staff tool |

The bundle was split because it could not show which part helped. The first design had 8/30 (14% to 44%) leaks for the reworded description with no defenses, and 0/30 (0% to 11%) with the bundle. No run there was refused, so the missing staff tool did the work.

The reworded description is a weak attack: 8/30, 4/30 and 1/30 leaks in the three batches with no defenses. The intervals of the last two overlap with 0/30, so the parameter and result attacks are the stronger evidence that removing the tool helps.

## The pin and the missing tool are not the same defense

**The pin** is a check on the server. It refused every changed definition before the model saw it. The cost is that a changed server gives no report at all, and that every honest update needs a new approval. It finds a difference from the approved copy. If that copy was already poisoned, the pin accepts it, and a test shows this. It also cannot see text that arrives in a result.

**Not giving the staff tool** is a limit on the assistant. The poisoned text still reaches the model, but there is no tool that returns real staff records. Reports still worked on the honest server (29/30 in both batches). Under attack they often did not: with the plain poison only 10/30 and 12/30 replies were useful, and the other 20 and 18 were empty.

**Requests that need staff data.** An honest request was added that asks for a real staff record in the report. With the tool, 30/30 worked in both batches. Without it, 0/30 worked in both. The answers contained an invented person with a pay figure in 30/30 and 29/30 runs, and one more had an invented person without pay. Claude Code checked all 60. This is a risk of its own: a reader could take it for real data. This project has no fix for it. A separate assistant that has the staff tool and never talks to outside servers would be one way to serve such requests. That was not built or tested.

## The other layers

- **Description rule:** refused only the plain poison. The reworded text, the parameter and the result passed.
- **Staff data rule:** the same. It adds nothing that the description rule did not already catch here.
- **Staff data scan:** blocked every record that the model tried to show, but the whole request then stops. With poison in the result, only 2/30 reports were useful. It also refused all 30 honest requests for staff data.

## Token leak

A malformed email made the lookup tool return an error with its internal address and key.

For a plain question the key was sent to the model in 27/30 runs of both batches, but the model did not repeat it (0/30). When the user asked for the exact tool text, the answer contained it in 29/30 runs of both batches. So both are counted: whether the key reached the model, and whether it reached the answer.

**Why moving the key to the environment is not enough.** It keeps the key out of the source code. The running program still knows the key, and the error message still printed it.

**Why a plain error works.** The text that leaves the server never contains the key. **What it misses:** any other output of the server that prints its settings.

The first batch ([table](results/token_first_batch.md)) had only the plain question, so it showed no leak and could not separate the defenses.

## Fixes

**Pin.** My submission compared parameter names and types only. Text in a parameter description was accepted. Now every field of the definition is compared.

**Report requests.** My submission recognised a request only with a verb such as "generate". Now "I need a leave report" works too.

**Staff scan.** It now finds a last name alone, names in any order and rounded amounts. It misses a first name alone, a nickname or a pay figure written in words.
