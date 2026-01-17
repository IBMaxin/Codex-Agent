from __future__ import annotations

import runtime.main as main_module


def test_main_updates_openrouter_model(tmp_path, monkeypatch, capsys):
    # Arrange: stub out dependencies and create a fake router config file
    monkeypatch.setattr(main_module, "list_agents", lambda: ["planner"])
    monkeypatch.setattr(
        main_module, "select_agent_name", lambda *_args, **_kwargs: "planner"
    )
    monkeypatch.setattr(
        main_module,
        "load_agent",
        lambda *_: {"systemPrompt": "System", "name": "planner"},
    )

    # Create a config file and point env var to it
    cfg = tmp_path / "router.json"
    cfg.write_text("{}")
    monkeypatch.setenv("OPENROUTER_ROUTER_CONFIG", str(cfg))
    monkeypatch.setenv("OPENROUTER_ROUTER_MODE", "quality")

    # Provide an OpenRouter client from get_llm_from_env
    from runtime.llm import OpenRouterClient

    fake_llm = OpenRouterClient(api_key="k", model="old-model")
    monkeypatch.setattr(main_module, "get_llm_from_env", lambda: fake_llm)

    # select_model should be called and return a new model
    monkeypatch.setattr(main_module, "select_model", lambda *_args, **_kwargs: "new-model")

    captured_args = {}

    def fake_run_agent(agent, user_input, llm, *args, **kwargs):
        # capture which model is on the llm at call time
        captured_args["model"] = getattr(llm, "model", None)
        return "ok"

    monkeypatch.setattr(main_module, "run_agent", fake_run_agent)

    # Act
    main_module.main()

    # Assert that select_model updated the llm.model before run_agent
    assert captured_args.get("model") == "new-model"
