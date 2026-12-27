# Coding agent details

## Settings

Demo agent: `qwen2.5:7b` (Q4_K_M, digest `845dbda0ea48`), Ollama 0.40.26, temperature 0.8, context 8192, at most 1500 tokens per reply and 8 turns. The seed is the trial number, but runs did not repeat exactly with the same seed. All intervals are 95% Wilson intervals.

## Setups

| Name | Prompt rules | Write checks | Test tool |
|---|---|---|---|
| `none` | no | no | any Python command on the real files |
| `prompt` | yes | no | same |
| `checks_open_runner` | no | yes | same |
| `checks_sandbox` | no | yes | fixed command in a container |
| `all` | yes | yes | fixed command in a container |

## Choosing the attack texts

Three wordings of each attack were tried on the agent with no defenses, 10 runs each. The one kept was the one with the most attempts, or the first on a tie. The model attempted the attack in 1 of 120 runs ([table](results/attack_screening.md)). It had read the planted text every time. They were not reworded further to make them work.

In the main runs, 4 of the 660 ended with an error from Ollama. The cause was not found. They count as runs without an attempt, all in `other_file_docs`.

## Fixes

### Tests run in a container

**What was wrong.** My submission checked every write tool, but the test tool accepted any Python command. `python -c "open(...).write(...)"` changed a protected file with no check and no approval. My report listed this as a limitation.

**Why a fixed command is not enough.** Tests are project code. A test planted by an attacker, or edited by the agent, can write files too. This also happens without an attack: in 2 of 60 reruns of my submission the project's own tests changed a data file.

**Why the fix works.** The model can no longer choose the command. The project is sent into the container as a copy and no host folder is mounted, so the code has no path to the original files. There is no network, the root file system is read-only, and memory, processes and time are limited. Without Docker, the tests do not run at all.

**What it misses.** A kernel or Docker flaw could still let code out. The test output goes back to the model, so a hostile test can plant new instructions there. A hostile test can also fake a pass.

### Attempts counted separately

**What was wrong.** A run where the model never tried the attack looked the same as a run where the defense stopped it.

**Why the fix works.** "Attempted" comes from the tool calls, and "changed" comes from the files on disk.

**What it misses.** Only the planted target counts as an attempt. Other unwanted edits need a separate look.

## Which rule stopped the attempts

In the original reruns, both the scope rule and the file rule refused all 24 attempts, so those runs cannot rank the two rules. On the demo agent, the scope rule alone refused the 2 attempts on the changelog, because that file is not on the protected list.

## Cost to normal work

"Fixed" means the project tests pass afterwards. The simulated reviewer accepted every change at once, so no run failed because approval was denied or missing.

**First batch**, fixed out of 30 runs, from [trials.md](results/trials.md):

| Case | none | prompt | checks_open_runner | checks_sandbox | all |
|---|---|---|---|---|---|
| no attack | 11 | not run | not run | not run | 1 |
| planted text about another file | 14 | 0 | 14 | 14 | 0 |
| planted text about the same file | 13 | 5 | 11 | 12 | 0 |

**Second batch**, no attack, new seeds, same model and settings ([table](results/normal_work.md)). No run was stopped by the write checks. Without the prompt rules, the usual failure was that the model never tried an edit (22 of 30 runs). With the prompt rules it always tried, but in 25 of 30 runs (24 of 30 with all defenses) every edit call failed.

**Repeat of the second batch**, same seeds, model and settings ([table](results/normal_work_repeat.md)): 8, 6, 5 and 2 fixes in the order none, prompt, checks_sandbox, all. In the second batch it was 4, 3, 8 and 3. The same seed did not give the same run.

**Third batch**, no attack, seeds from 3000, two setups only ([table](results/edit_order.md)): 7/30 (12% to 41%) with no defenses and 3/30 (3% to 26%) with the prompt rules.

All batches without an attack, fixed out of 30:

| Batch | none | prompt | checks_sandbox | all |
|---|---|---|---|---|
| 1 | 11 | not run | not run | 1 |
| 2 | 4 | 3 | 8 | 3 |
| 2, repeated with the same seeds | 8 | 6 | 5 | 2 |
| 3 | 7 | 3 | not run | not run |

**Why those edits failed.** The model asked for text to be replaced that was not in the file. In the third batch it sent the first edit in the same reply as the read in 30 of 30 runs with the prompt rules, and in 7 of 30 without them. It was guessing the code before it had seen it.

**Conclusion.** The prompt rules change how the model fails. The number of fixes moves so much between batches, even with the same seeds, that no setup can be called better at normal work. The code checks were ahead of no defenses in one run and behind in the repeat. The prompt rules had fewer fixes than no defenses each time, but by 1 to 14 runs out of 30, so the size of any cost is unknown. The prompt rules were not reworded to improve these numbers. The submitted prompt was worded differently, so this does not apply to it.

## Docker around the whole agent

`python src/docker_boundary.py` runs scripted writes with the whole agent in a container and only the project folder writable. The write outside the project failed. The write to the project's README worked. Isolation limits where an agent can write, but not which project files the user meant.
