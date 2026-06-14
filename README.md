# Agentic Codebase Explainer

> Built at OvGU Academic Club Workshop · June 2026

An AI-powered tool that reads any software project folder and automatically generates a structured explanation: architecture, file map, API endpoints, dependencies, risks, and a 5-minute demo script — all via a crew of specialized AI agents.

---

## What it does

Point it at any local project folder. Six agents collaborate in sequence:

```
Scanner Agent         → maps directory structure (4 levels deep), identifies key files
Reader Agent          → reads each key file, extracts purpose and relationships
API Detector Agent    → finds all HTTP endpoints (FastAPI, Flask, Express, Django)
Dependency Analyst    → reads requirements.txt, pyproject.toml, Dockerfile, etc.
Explainer Agent       → synthesises an 8-section architecture report
Demo Scripter Agent   → writes a 5-minute presentation script with Q&A prep
```

Output: a Markdown report saved to `outputs/generated_report.md`.

---

## Quickstart

```powershell
# 1. Clone
git clone https://github.com/Nandish-Karki/agent-workshop
cd agent-workshop

# 2. Create venv — Python 3.10 required (CrewAI deps have no cp314 Windows wheels)
py -3.10 -m venv .venv
.\.venv\Scripts\pip install -e .

# 3. Set up environment
copy .env.example .env
# Edit .env — add your GROQ_API_KEY (free at https://console.groq.com/keys)
# Default provider is Groq. To switch: set LLM_PROVIDER=gemini|github in .env
#   (gemini needs GEMINI_API_KEY, github needs GITHUB_TOKEN)

# 4. Run on any project folder
$env:PYTHONUTF8 = "1"
.\.venv\Scripts\python -m codebase_explainer.main <path-to-project>

# Run on this repo itself
.\.venv\Scripts\python -m codebase_explainer.main .
```

> **Python 3.10 required** — CrewAI dependencies have no pre-built wheels for Python 3.14 on Windows.

---

## Use from another project

```python
from codebase_explainer import explain_codebase

result = explain_codebase("/path/to/any/project")
print(result["explanation"])   # architecture + file map + risks (Markdown)
print(result["demo_script"])   # 5-minute demo script (Markdown)
print(result["report_path"])   # path to saved outputs/generated_report.md
```

Install as a local package from any project's venv:
```powershell
.\.venv\Scripts\pip install -e path\to\agent-workshop
```

---

## Project structure

```
agent-workshop/
├── src/
│   └── codebase_explainer/
│       ├── __init__.py              # exposes explain_codebase()
│       ├── main.py                  # CLI entry point + public API
│       ├── crew.py                  # @CrewBase, @agent, @task, @crew decorators
│       ├── eval.py                  # deterministic grounding eval (no LLM)
│       ├── config/
│       │   ├── agents.yaml          # agent roles, goals, backstories
│       │   └── tasks.yaml           # task descriptions, outputs, context chains
│       └── tools/
│           └── file_tools.py        # list_files, read_file, search_pattern,
│                                    # find_endpoints, read_dependency_files
├── outputs/
│   └── generated_report.md          # latest generated report
├── .env.example                     # key template (never commit .env)
├── pyproject.toml                   # package config + dependencies
└── CLAUDE.md                        # workshop context
```

---

## Architecture — how the agents work

Each agent has a **role**, a **goal**, and access to specific **tools**. They run sequentially; each task's output becomes context for the next via `context:` in `tasks.yaml`.

| Agent | Tools | Produces |
|---|---|---|
| Scanner | `list_files`, `search_pattern` | Directory tree, ranked key files |
| Reader | `read_file`, `search_pattern` | Per-file: purpose, functions, imports |
| API Detector | `find_endpoints`, `read_file` | Endpoint table (Method, Path, File) |
| Dependency Analyst | `read_dependency_files`, `read_file` | Library summary, run & deploy info |
| Explainer | — | 8-section architecture report |
| Demo Scripter | — | 5-min presentation script |

The Explainer and Demo Scripter have **no tools** — they synthesise only from the other agents' outputs, which grounds them in evidence rather than hallucination.

---

## Evaluating output quality

The crew can produce a plausible-looking report that is quietly wrong — an invented
library, a file that doesn't exist, a run command that wouldn't run. A deterministic
grounding eval turns those failure modes into a number (no LLM call, runs in seconds):

```powershell
# Grades outputs/generated_report.md against the target named in its header
.\.venv\Scripts\python -m codebase_explainer.eval

# Or grade any report against any target explicitly
.\.venv\Scripts\python -m codebase_explainer.eval <report.md> <target-path>
```

It checks: every cited **file** exists, every named **library** is a real dependency,
the **run command** references a real entry point, and (advisory) the report cites
real **functions/classes** rather than generic prose. Exit code is non-zero if any
hard check fails, so it doubles as a CI gate. Run it before/after any prompt change
to prove the change actually improved output instead of guessing.

> Not caught yet: semantically wrong *descriptions* of a correctly-named library —
> that needs an LLM judge, a deliberate next layer.

---

## Tech stack

| Component | Choice |
|---|---|
| Agent framework | [CrewAI](https://docs.crewai.com) 1.14 |
| LLM | Groq `llama-3.3-70b-versatile` (default) · Gemini · GitHub Models — pick via `LLM_PROVIDER` |
| LLM routing | LiteLLM |
| Language | Python 3.10 |

> **Note on Groq free tier:** The 12k token per-request limit means intermediate agents are instructed to produce compact outputs (under 300 words). Upgrading to Groq Dev tier or using a Gemini key lifts this constraint.
>
> **Note on Groq tool calls:** Llama models on Groq emit malformed *parallel* tool calls, so the app forces one tool call per turn (`parallel_tool_calls=False`) and auto-retries transient `tool_use_failed` and rate-limit errors. See `crew.py`.

---

## Author

Nandish Karki — M.Sc. Data & Knowledge Engineering, OvGU Magdeburg
3.5 years production data engineering · LISA speech pipeline · First agentic AI project
