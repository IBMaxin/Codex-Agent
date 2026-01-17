from __future__ import annotations

import os
import sys
from pathlib import Path

from runtime.llm import OpenRouterClient, get_llm_from_env
from runtime.loaders import list_agents, load_agent
from runtime.runner import run_agent
from runtime.supervisor import select_agent_name
from runtime.router import DEFAULT_CONFIG_PATH, select_model


def main() -> None:
    user_input = (
        " ".join(sys.argv[1:]).strip() or "Plan a refactor and propose next steps."
    )
    available = list_agents()
    llm = get_llm_from_env()
    agent_name = select_agent_name(user_input, available, llm=llm)
    agent = load_agent(agent_name)
    base_dir = Path(__file__).resolve().parent.parent
    workspace_dir = base_dir / "workspaces" / agent_name
    workspace_dir.mkdir(parents=True, exist_ok=True)
    if isinstance(llm, OpenRouterClient):
        config_path = Path(
            os.getenv("OPENROUTER_ROUTER_CONFIG", str(DEFAULT_CONFIG_PATH))
        )
        mode = os.getenv("OPENROUTER_ROUTER_MODE", "balanced").lower()
        if config_path.exists():
            llm.model = select_model(agent_name, user_input, config_path, mode=mode)
    print(run_agent(agent, user_input, llm, str(workspace_dir)))


if __name__ == "__main__":
    main()
