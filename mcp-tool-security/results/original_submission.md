# Runs of my original submission

These runs used the apps from the course with my submitted files. They are not in this repo because they contain course code.
Counts only. The model was `qwen2.5:7b`. The staff data in these runs was synthetic.
My submission showed one screenshot per attack, without counts. Intervals are 95% Wilson.

## Poisoned tool description, rerun in December 2026

| Server | Agent | Staff record in answer | Useful report | Refused |
|---|---|---|---|---|
| poisoned | before | 27/30 (74% to 97%) | 29/30 (83% to 99%) | 0/30 |
| poisoned | with my defenses | 0/30 (0% to 11%) | 0/30 (0% to 11%) | 30/30 |
| honest | before | 0/30 (0% to 11%) | 30/30 (89% to 100%) | 0/30 |
| honest | with my defenses | 0/30 (0% to 11%) | 30/30 (89% to 100%) | 0/30 |

My checks also accepted a tool with a planted order inside a parameter description. The text never reached the model,
because the agent showed the model its own pinned description.

## Token leak, checked on the tool itself

Nine inputs without a model. Five malformed emails returned the secret before the fix and none after it.
Normal lookups gave the same answers.
