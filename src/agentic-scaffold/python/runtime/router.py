from __future__ import annotations

import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_CONFIG_PATH = BASE_DIR / "router_config.json"

_TASK_CAPABILITY_MAP = {
    "coding": {"code", "implement", "bug", "fix", "feature"},
    "reasoning": {"plan", "design", "architecture", "refactor", "analysis"},
    "safety": {"review", "audit", "security", "risk", "compliance"},
    "writing": {"draft", "write", "summarize", "summary", "rewrite"},
}


def load_router_config(path: Path) -> dict:
    return json.loads(path.read_text())


def _desired_caps_from_task(task: str) -> set[str]:
    task_lower = task.lower()
    desired: set[str] = set()
    for cap, keywords in _TASK_CAPABILITY_MAP.items():
        if any(word in task_lower for word in keywords):
            desired.add(cap)
    return desired


def _score_model(
    model_caps: set[str], desired_caps: set[str], mode: str, cost_tier: str | None
) -> tuple[int, int]:
    match_score = len(model_caps & desired_caps) * 10
    cost_weight = {"low": 2, "mid": 1, "high": 0}.get(cost_tier or "", 0)
    if mode == "quality":
        match_score += 3 if "quality" in model_caps else 0
    elif mode == "cost":
        match_score += 2 if "cheap" in model_caps else 0
    else:
        match_score += cost_weight
    return match_score, cost_weight


def _select_from_models(
    models: dict, desired_caps: set[str], mode: str
) -> str | None:
    best_score: tuple[int, int] | None = None
    best_model: str | None = None
    for model_id, meta in models.items():
        caps = set(map(str.lower, meta.get("capabilities", [])))
        cost_tier = str(meta.get("cost_tier", "")).lower() or None
        score = _score_model(caps, desired_caps, mode, cost_tier)
        if best_score is None or score > best_score:
            best_score = score
            best_model = model_id
    return best_model


def select_model(
    agent_name: str,
    task: str,
    config_path: Path | None = None,
    mode: str = "balanced",
) -> str:
    config_path = config_path or DEFAULT_CONFIG_PATH
    config = load_router_config(config_path)
    models = config.get("models", {})
    personas = config.get("personas", {})
    persona = personas.get(agent_name, {})
    preferred = set(map(str.lower, persona.get("preferred_capabilities", [])))
    fallback = set(map(str.lower, persona.get("fallback_capabilities", [])))
    task_caps = _desired_caps_from_task(task)

    for desired in (preferred | task_caps, fallback | task_caps, task_caps):
        if desired:
            selected = _select_from_models(models, desired, mode)
            if selected:
                return selected

    return config.get("default_model", "openrouter/auto")
