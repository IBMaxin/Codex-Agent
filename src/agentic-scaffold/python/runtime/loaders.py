from __future__ import annotations

from pathlib import Path
import json
from typing import Iterable


BASE_DIR = Path(__file__).resolve().parent.parent


def list_agents() -> list[str]:
    agents_dir = BASE_DIR / "agents"
    return sorted(p.stem for p in agents_dir.glob("*.json"))


def load_agent(name: str) -> dict:
    agent_path = BASE_DIR / "agents" / f"{name}.json"
    persona_path = BASE_DIR / "personas" / f"{name}.txt"
    examples_path = BASE_DIR / "examples" / f"{name}.txt"

    agent = json.loads(agent_path.read_text())
    agent["persona"] = persona_path.read_text() if persona_path.exists() else ""

    raw_examples = examples_path.read_text().strip() if examples_path.exists() else ""
    agent["examples"] = [e for e in raw_examples.split("\n\n") if e]

    return agent


def ensure_agents_exist(names: Iterable[str]) -> None:
    missing = [
        name for name in names if not (BASE_DIR / "agents" / f"{name}.json").exists()
    ]
    if missing:
        raise FileNotFoundError(f"Missing agents: {', '.join(missing)}")
