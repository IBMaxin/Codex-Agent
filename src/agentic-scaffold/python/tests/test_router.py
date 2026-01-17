from __future__ import annotations

import json
from pathlib import Path

from runtime.router import select_model


def _write_config(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload))


def test_select_model_prefers_persona_caps(tmp_path: Path) -> None:
    config_path = tmp_path / "router.json"
    _write_config(
        config_path,
        {
            "default_model": "openrouter/auto",
            "models": {
                "model-a": {"capabilities": ["general"], "cost_tier": "low"},
                "model-b": {"capabilities": ["coding"], "cost_tier": "mid"},
            },
            "personas": {
                "coder": {
                    "preferred_capabilities": ["coding"],
                    "fallback_capabilities": ["general"],
                }
            },
        },
    )
    selected = select_model("coder", "Implement the feature", config_path)
    assert selected == "model-b"


def test_select_model_falls_back_to_default(tmp_path: Path) -> None:
    config_path = tmp_path / "router.json"
    _write_config(
        config_path,
        {
            "default_model": "openrouter/auto",
            "models": {},
            "personas": {},
        },
    )
    selected = select_model("unknown", "Unclear task", config_path)
    assert selected == "openrouter/auto"
