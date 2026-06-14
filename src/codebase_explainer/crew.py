import os
import time
import litellm
from crewai import Agent, Crew, Process, Task, LLM
from crewai.project import CrewBase, agent, crew, task

from codebase_explainer.tools.file_tools import (
    list_files,
    read_file,
    search_pattern,
    find_endpoints,
    read_dependency_files,
)

# ─── Groq free-tier workarounds ───────────────────────────────────────────────
# Three things go wrong with Groq + Llama in CrewAI; all handled in one wrapper:
#   1. CrewAI leaks a `cache_breakpoint` message property — Groq rejects it.
#   2. Rate limits (429) — retried using the provider's suggested wait time.
#   3. `tool_use_failed` — Llama intermittently emits a tool call as literal text
#      (`<function=read_file {...}>`) instead of structured tool_calls JSON, and
#      Groq rejects it. A plain retry tends to reproduce the same garbled output,
#      so we nudge the temperature up to change the sampling and break out of it.
_original_completion = litellm.completion


def _patched_completion(*args, **kwargs):
    for m in kwargs.get("messages") or []:
        if isinstance(m, dict):
            m.pop("cache_breakpoint", None)

    # Groq+Llama garbles PARALLEL tool calls into `<function=...>` text and Groq
    # rejects it (tool_use_failed). Single tool calls work — the Scanner's one
    # list_files call succeeds, the Reader's 5-file batch fails. Force one tool
    # call per turn so the model reads files sequentially instead.
    if kwargs.get("tools") and "groq" in str(kwargs.get("model", "")).lower():
        kwargs["parallel_tool_calls"] = False

    for attempt in range(5):
        try:
            return _original_completion(*args, **kwargs)
        except Exception as e:
            err = str(e)
            if "rate_limit" in err.lower() or "429" in err:
                import re
                m = re.search(r"try again in ([\d.]+)s", err)
                wait = float(m.group(1)) + 2 if m else 20 * (attempt + 1)
                print(f"[rate limit] waiting {wait:.0f}s (attempt {attempt+1}/5)…")
                time.sleep(wait)
            elif "tool_use_failed" in err and attempt < 4:
                # Bump temperature to resample; the malformed generation is sticky.
                bumped = min(0.9, kwargs.get("temperature", 0.2) + 0.25 * (attempt + 1))
                kwargs["temperature"] = bumped
                print(f"[tool_use_failed] malformed tool call — retrying at "
                      f"temperature={bumped:.2f} (attempt {attempt+1}/5)…")
                time.sleep(1)
            else:
                raise
    return _original_completion(*args, **kwargs)


litellm.completion = _patched_completion

# ─── LLM ──────────────────────────────────────────────────────────────────────
# Provider is selected via LLM_PROVIDER in .env: "groq" (default), "gemini", "github".
#   groq   → llama-3.3-70b-versatile, needs GROQ_API_KEY  (12k tokens/request).
#            NOTE: Llama on Groq intermittently/consistently fails native tool
#            calls on multi-tool steps (emits `<function=...>` text) — see the
#            tool_use_failed handler above. Prefer gemini for tool-heavy runs.
#   gemini → gemini-2.0-flash, needs GEMINI_API_KEY (1M context, reliable tools).
#   github → GitHub Models, needs GITHUB_TOKEN            (~8k in / 4k out per request)
# Tool agents use a cheaper/faster model; synthesis agents use the stronger one.
_provider = os.getenv("LLM_PROVIDER", "groq").lower()

if _provider == "github":
    _key = os.getenv("GITHUB_TOKEN") or os.getenv("GITHUB_API_KEY")
    if not _key:
        raise ValueError("LLM_PROVIDER=github but GITHUB_TOKEN is not set in .env")
    _fast_model  = os.getenv("LLM_MODEL_FAST",  "github/gpt-4o-mini")
    _smart_model = os.getenv("LLM_MODEL_SMART", "github/gpt-4o")
elif _provider == "gemini":
    _key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not _key:
        raise ValueError("LLM_PROVIDER=gemini but GEMINI_API_KEY is not set in .env")
    _fast_model  = os.getenv("LLM_MODEL_FAST",  "gemini/gemini-2.0-flash")
    _smart_model = os.getenv("LLM_MODEL_SMART", "gemini/gemini-2.0-flash")
else:
    _key = os.getenv("GROQ_API_KEY")
    if not _key:
        raise ValueError("LLM_PROVIDER=groq but GROQ_API_KEY is not set in .env")
    _fast_model  = os.getenv("LLM_MODEL_FAST",  "groq/llama-3.3-70b-versatile")
    _smart_model = os.getenv("LLM_MODEL_SMART", "groq/llama-3.3-70b-versatile")

print(f"[llm config] provider={_provider}  fast={_fast_model}  smart={_smart_model}")

llm_fast  = LLM(model=_fast_model,  api_key=_key, temperature=0.2)
llm_smart = LLM(model=_smart_model, api_key=_key, temperature=0.2)


# ─── Crew ─────────────────────────────────────────────────────────────────────

@CrewBase
class CodebaseExplainerCrew:
    """Codebase Explainer — 6-agent crew that reads any project and produces
    an architecture report + 5-minute demo script."""

    agents_config = "config/agents.yaml"
    tasks_config  = "config/tasks.yaml"

    # ── Agents ──────────────────────────────────────────────────────────────

    @agent
    def scanner(self) -> Agent:
        return Agent(
            config=self.agents_config["scanner"],
            tools=[list_files, search_pattern],
            llm=llm_fast,
            verbose=True,
        )

    @agent
    def reader(self) -> Agent:
        return Agent(
            config=self.agents_config["reader"],
            tools=[read_file, search_pattern],
            llm=llm_fast,
            verbose=True,
        )

    @agent
    def api_detector(self) -> Agent:
        return Agent(
            config=self.agents_config["api_detector"],
            tools=[find_endpoints, read_file],
            llm=llm_fast,
            verbose=True,
        )

    @agent
    def dependency_analyst(self) -> Agent:
        return Agent(
            config=self.agents_config["dependency_analyst"],
            tools=[read_dependency_files, read_file],
            llm=llm_fast,
            verbose=True,
        )

    @agent
    def explainer(self) -> Agent:
        return Agent(
            config=self.agents_config["explainer"],
            tools=[],
            llm=llm_smart,
            verbose=True,
        )

    @agent
    def demo_scripter(self) -> Agent:
        return Agent(
            config=self.agents_config["demo_scripter"],
            tools=[],
            llm=llm_smart,
            verbose=True,
        )

    # ── Tasks ───────────────────────────────────────────────────────────────

    @task
    def scan_task(self) -> Task:
        return Task(config=self.tasks_config["scan_task"])

    @task
    def read_task(self) -> Task:
        return Task(config=self.tasks_config["read_task"])

    @task
    def api_task(self) -> Task:
        return Task(config=self.tasks_config["api_task"])

    @task
    def dep_task(self) -> Task:
        return Task(config=self.tasks_config["dep_task"])

    @task
    def explain_task(self) -> Task:
        return Task(config=self.tasks_config["explain_task"])

    @task
    def demo_task(self) -> Task:
        return Task(config=self.tasks_config["demo_task"])

    # ── Crew ────────────────────────────────────────────────────────────────

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
