from __future__ import annotations

from typing import Any


KEYWORD_MAP = {
    "planner": {"plan", "design", "architecture", "refactor", "roadmap"},
    "coder": {"implement", "code", "fix", "bug", "feature"},
    "reviewer": {"review", "audit", "security", "risk", "quality"},
}


def _select_by_keyword(task: str, available: list[str]) -> str:
    task_lower = task.lower()
    for agent_name, keywords in KEYWORD_MAP.items():
        if agent_name in available and any(word in task_lower for word in keywords):
            return agent_name
    return "planner" if "planner" in available else available[0]


def _select_by_llm(task: str, available: list[str], llm: Any) -> str | None:
    prompt = (
        "Select the single best agent for the task.\n"
        f"Task: {task}\n"
        f"Agents: {', '.join(available)}\n"
        "Return only one agent name."
    )
    response = llm.generate(prompt).strip().lower()
    for agent_name in available:
        if agent_name.lower() in response:
            return agent_name
    return None


def select_agent_name(task: str, available: list[str], llm: Any | None = None) -> str:
    if llm is not None:
        selected = _select_by_llm(task, available, llm)
        if selected:
            return selected
    return _select_by_keyword(task, available)
