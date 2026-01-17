import json
from pathlib import Path

import pytest

import runtime.loaders as loaders
import runtime.main as main_module


@pytest.mark.integration
def test_main_end_to_end_with_file_agents(monkeypatch, tmp_path, capsys) -> None:
    agents_dir = tmp_path / "agents"
    personas_dir = tmp_path / "personas"
    examples_dir = tmp_path / "examples"
    for directory in (agents_dir, personas_dir, examples_dir):
        directory.mkdir(parents=True)

    agent_path = agents_dir / "planner.json"
    agent_path.write_text(json.dumps({"name": "planner", "systemPrompt": "System"}))
    (personas_dir / "planner.txt").write_text("Persona details.")
    (examples_dir / "planner.txt").write_text("Example one.\n\nExample two.")

    monkeypatch.setattr(loaders, "BASE_DIR", Path(tmp_path))
    monkeypatch.setattr(main_module.sys, "argv", ["main.py", "Plan a refactor"])

    main_module.main()
    output = capsys.readouterr().out.strip()
    assert output == "stubbed"
