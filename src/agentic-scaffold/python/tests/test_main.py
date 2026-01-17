from __future__ import annotations

from types import SimpleNamespace

import runtime.main as main_module


def test_main_runs_with_stubbed_dependencies(monkeypatch) -> None:
    monkeypatch.setattr(main_module, "list_agents", lambda: ["planner"])
    monkeypatch.setattr(main_module, "select_agent_name", lambda *_args, **_kwargs: "planner")
    monkeypatch.setattr(
        main_module,
        "load_agent",
        lambda *_: {"systemPrompt": "System", "name": "planner"},
    )
    monkeypatch.setattr(
        main_module,
        "get_llm_from_env",
        lambda: SimpleNamespace(generate=lambda _: "ok"),
    )
    monkeypatch.setattr(main_module, "run_agent", lambda *_: "ok")
    monkeypatch.setattr(main_module.sys, "argv", ["main.py", "Do the thing"])

    main_module.main()
