# AI security labs

My work from the labs of an AI Security course at the American University in Cairo, Fall 2026.

Each project attacks a small app built on a language model and tests defenses, one at a time and together, on attacks and on normal work.

| Project | Defenses | Main result |
|---|---|---|
| [Prompt injection through a document](document-prompt-injection/README.md) | Three prompt defenses, then a design without the secret in the prompt | For one of the two submitted attacks, my submitted defenses still leaked the secret in 14/25 runs (37% to 73%) |
| [Poisoned documents in a shared knowledge base](rag-poisoning-defenses/README.md) | Link filters and a consistency check | Planted links reached 25/30 and 26/30 answers without the filters and 0/30 with them, in two batches. A planted phone number still reached 25/30 and 26/30 |
| [Model output shown as a page and run as SQL](llm-output-validation/README.md) | Link filter, query rules, limited database view | The limited view leaked private data in 0/30 runs in both batches. Query rules alone leaked in 6/30 and 5/30 until `SELECT *` was refused, then 0/30, but they block more normal questions |
| [Tools from an MCP server that lie or leak](mcp-tool-security/README.md) | Checks on tool descriptions, fewer tools for the model | With poison in the tool's result, pinning the tool did not help (27/30 and 29/30 leaked). Removing the staff tool gave 0/30, but the model then usually made up records when asked for one |
| [Planted instructions against a coding agent](coding-agent-guardrails/README.md) | Write policy, approval step and test sandbox | The attacked file changed in 17/60 runs without defenses and in 0/60 with them. In 2 of those 60 defended runs the project's own tests changed a different file |

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 260}}}%%
flowchart TB
    T[Text from outside: forms, documents, reviews, tools, files] --> I[Before the model: upload checks, tool checks]
    U[User] --> M[Model, with prompt rules and fewer tools]
    I -->|accepted| M
    I -->|refused| X[Stopped or removed]
    M --> C[After the model: link filters, query rules, limited view, write policy]
    C -->|allowed| E[Page, database, files, reply]
    C -->|blocked| X
    E ~~~ Z["<br><br><br><br>"]
    style Z fill:none,stroke:none
```

This is a general picture. Each project uses only some of these defenses, and its README shows the main flow.

Ranges are 95% Wilson intervals. A result of 0/30 still allows a true rate of up to 11%, and 0/60 up to 6%. The prompt injection and coding agent rows quote reruns of my original submission. The other rows come from the demo apps in this repo.

## What I learned

- **Asking the model to behave is a weak defense.** Limits in ordinary code gave clearer results: a secret that is not in the prompt, a tool that is not offered, a column that the database does not show.
- **A defense has a border.** Link filters stop links, not phone numbers. A pinned tool description says nothing about the tool's results.
- **Normal work must be measured too.** Removing a tool stopped the leak, and the model then made up the data it no longer had.
- **One run proves very little.** My submitted prompt defense looked fine in one run per attack.

## How to run

Every project has its own folder, `requirements.txt`, tests and instructions. The tests need Python 3.12 and no model. The coding agent tests also need Docker. For example:

```
cd llm-output-validation
pip install -r requirements.txt
python -m pytest tests     # 88 passed
```

Use a new virtual environment for each project. The live runs need [Ollama](https://ollama.com) with `qwen2.5:7b`. They ran on one RTX 5080.

## Limitations

- One small local model and simple apps. Larger models may behave differently.
- The attacks were written for this project with AI help and do not adapt to the defenses.
- My original submissions ran on course apps that are not in this repo, so those numbers cannot be reproduced from here.
- All people, companies, codes and documents are invented.

## Authorship and AI help

These labs were coursework. The course set the problems, provided starter code and in some cases asked for specific types of defense. I designed and submitted my own solutions, using AI tools to help with the coding. The course's code is not included. For this repository, I used Claude Code to review the labs, rework my defenses, suggest and write fixes, build small demo apps to test them, run the experiments, and help with the documentation.

## Responsible use

The attacks here run only against the demo apps in this repo, on a local model. Do not use them on systems you do not have permission to test.

## License

[MIT](LICENSE), for the code in this repo. It contains no course code.
