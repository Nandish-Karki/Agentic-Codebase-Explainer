# CLAUDE.md — Agentic AI Workshop
# OvGU Academic Club · 11–12 June 2026 · Room G22A-112 · 17:00–19:00

## Who I am
Nandish Karki — M.Sc. Data & Knowledge Engineering, OvGU Magdeburg.
3.5 yrs production data engineering at Clarivate (AWS Glue, PySpark, Airflow, ETL).
Research Assistant: LISA project — 6-service Docker speech-to-speech pipeline,
gRPC + asyncio + Prometheus. Reduced latency 2200ms → 150ms.
Comfortable: Python, Docker, async concurrency, ETL, RAG (ChromaDB), Gemini 2.5, LLaMA 3.2.

**First agentic AI project. Understand software engineering deeply.
→ Explain agent CONCEPTS clearly. Do NOT explain Python, Docker, async, or APIs.**

---

## Project direction (pick one with team on Day 1)

### Option A — Pipeline Doctor Agent (RECOMMENDED)
Agent that ingests mock ETL/job logs, diagnoses failure patterns via tools,
and outputs a structured report with root-cause + fix. Best career fit:
fuses Clarivate data-engineering story with agentic AI.

### Option B — RAG Fact-Check Agent
Agent that takes an LLM-generated answer, breaks it into claims,
retrieves sources for each, and returns a verified/refuted summary per claim.
Bonus: this is a prototype of my thesis verifier pipeline.

### Option C — Multi-Agent Learning Assistant
Planner agent + retriever agent + quiz-generator agent on top of existing
Gemini/LLaMA/ChromaDB stack (github.com/Nandish-Karki/AI-Based-Learning-Assistant).
Lowest effort — repo already exists.

---

## Tech stack
- Python 3.11+ managed with **uv** (NOT pip directly)
- LLM: **Groq** primary (llama-3.3-70b-versatile, free+fast), Gemini 2.0 Flash fallback
- Keys: always in `.env`, loaded via `python-dotenv`. Never hardcode. `.env` in .gitignore.
- Framework: start with **raw tool-calling loop** (see reference below).
  Add LangChain/LangGraph only if the workshop explicitly requires it.
- Time budget: ~4 hrs total. One agent, 2–3 tools, mock data is fine.

## uv commands reference
```bash
uv init agent-workshop    # already done — skip
uv add groq python-dotenv # add a package
uv run main.py            # run a script
uv run pytest             # run tests
```

---

## Core agent loop pattern (reference every session)
```python
import json, os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_logs",
            "description": "Fetch recent pipeline log lines for a given job",
            "parameters": {
                "type": "object",
                "properties": {
                    "job_id": {"type": "string", "description": "The ETL job identifier"}
                },
                "required": ["job_id"]
            }
        }
    }
]

TOOL_REGISTRY = {
    "get_logs": lambda job_id: {"logs": f"[ERROR] Job {job_id}: NullPointerException at transform step 3"}
}

def run_agent(user_goal: str) -> str:
    messages = [
        {"role": "system", "content": "You are an ETL pipeline diagnostics agent. Use tools to investigate, then give a structured report."},
        {"role": "user", "content": user_goal}
    ]
    while True:
        resp = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
            tools=TOOLS,
            tool_choice="auto"
        )
        msg = resp.choices[0].message
        if not msg.tool_calls:
            return msg.content          # final answer
        messages.append(msg)
        for tc in msg.tool_calls:
            result = TOOL_REGISTRY[tc.function.name](**json.loads(tc.function.arguments))
            messages.append({
                "role": "tool",
                "tool_call_id": tc.id,
                "content": json.dumps(result)
            })
```

---

## How Claude Code should work with me
- **Feasibility check first.** Flag blockers before generating code.
- **Surgical, minimal.** One file until it hurts. No premature abstractions.
- **Teach as you go.** Explain tool schemas, ReAct loop, state passing in comments.
- **Production instincts welcome** — error handling and logging where cheap.
- **Debugging:** always ask for the actual traceback before guessing.
- When I say "add a tool", add the function, the schema dict, and register it in TOOL_REGISTRY.

---

## Definition of done
- [ ] Agent completes one end-to-end task with ≥2 tool calls reliably
- [ ] `uv run main.py` works from a clean clone
- [ ] README.md written with: what it does, architecture, how to run
- [ ] Repo pushed to github.com/Nandish-Karki with a clear name
- [ ] Resume bullet drafted (see `docs/resume_bullet.md`)
- [ ] Certificate of completion collected 🎓

---

## After workshop — career follow-up
- Pin repo on GitHub profile
- LinkedIn post tagging OvGU Academic Club (@si_at_fin)
- Reference in Snowflake / SAP interview as "recent agentic AI hands-on work"
- If Option B chosen: keep notes → feeds thesis verifier pipeline
