import json
from pathlib import Path

import pytest

from runtime.loaders import ensure_agents_exist, list_agents, load_agent


def test_list_agents_includes_defaults() -> None:
    agents = list_agents()
    assert "planner" in agents
    assert "coder" in agents
    assert "reviewer" in agents


def test_load_agent_reads_persona_and_examples() -> None:
    agent = load_agent("planner")
    assert agent["name"] == "planner"
    assert isinstance(agent.get("persona"), str)
    assert isinstance(agent.get("examples"), list)


def test_load_agent_handles_missing_examples(monkeypatch, tmp_path) -> None:
    agents_dir = tmp_path / "agents"
    personas_dir = tmp_path / "personas"
    examples_dir = tmp_path / "examples"
    for directory in (agents_dir, personas_dir, examples_dir):
        directory.mkdir(parents=True)

    (agents_dir / "planner.json").write_text(
        json.dumps({"name": "planner", "systemPrompt": "System"})
    )
    monkeypatch.setattr("runtime.loaders.BASE_DIR", Path(tmp_path))

    agent = load_agent("planner")
    assert agent["examples"] == []


def test_ensure_agents_exist_raises_for_missing(monkeypatch, tmp_path) -> None:
    agents_dir = tmp_path / "agents"
    agents_dir.mkdir(parents=True)
    (agents_dir / "planner.json").write_text(
        json.dumps({"name": "planner", "systemPrompt": "System"})
    )
    monkeypatch.setattr("runtime.loaders.BASE_DIR", Path(tmp_path))

    with pytest.raises(FileNotFoundError):
        ensure_agents_exist(["planner", "reviewer"])
