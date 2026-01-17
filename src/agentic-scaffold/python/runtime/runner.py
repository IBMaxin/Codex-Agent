from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Protocol


class LlmClient(Protocol):
    def generate(self, prompt: str) -> str:
        raise NotImplementedError


@dataclass(frozen=True)
class Tool:
    name: str
    description: str
    run: Callable[[str], str]


def build_prompt(agent: dict, user_input: str, workspace: str | None = None) -> str:
    system = agent.get("systemPrompt", "").strip()
    persona = (
        f"\n\nPersona:\n{agent.get('persona', '')}" if agent.get("persona") else ""
    )
    examples = ""
    if agent.get("examples"):
        joined = "\n\n".join(agent["examples"])
        examples = f"\n\nExamples:\n{joined}"
    workspace_section = ""
    if workspace:
        workspace_section = (
            f"\n\nWorkspace:\n{workspace}\n"
            "Instructions: create or update files under this directory in your response."
        )
    return f"{system}{persona}{examples}{workspace_section}\n\nUser:\n{user_input}"


def _format_tools(tools: list[Tool]) -> str:
    if not tools:
        return ""
    lines = ["\n\nTools:"]
    for tool in tools:
        lines.append(f"- {tool.name}: {tool.description}")
    return "\n".join(lines)


def _extract_action(text: str) -> tuple[str | None, str | None, str | None]:
    action = None
    action_input = None
    final = None
    for line in text.splitlines():
        line_stripped = line.strip()
        if line_stripped.lower().startswith("final:"):
            final = line_stripped.split(":", 1)[1].strip()
        elif line_stripped.lower().startswith("action:"):
            action = line_stripped.split(":", 1)[1].strip()
        elif line_stripped.lower().startswith("action input:"):
            action_input = line_stripped.split(":", 1)[1].strip()
    return action, action_input, final


def _tool_by_name(tools: list[Tool], name: str) -> Tool | None:
    for tool in tools:
        if tool.name == name:
            return tool
    return None


def run_agent(
    agent: dict,
    user_input: str,
    llm: LlmClient,
    workspace: str | None = None,
    tools: list[Tool] | None = None,
    max_steps: int = 6,
) -> str:
    tools = tools or []
    base_prompt = build_prompt(agent, user_input, workspace=workspace)
    tools_section = _format_tools(tools)
    react_instructions = (
        "\n\nUse the following format:\n"
        "Thought: <short reasoning>\n"
        "Action: <tool name or 'none'>\n"
        "Action Input: <input>\n"
        "Observation: <result>\n"
        "Reflection: <what changed or was learned>\n"
        "Plan: <next steps if needed>\n"
        "Final: <answer>\n"
        "If no tool is needed, respond with Action: none and provide Final."
    )
    prompt = f"{base_prompt}{tools_section}{react_instructions}"
    transcript: list[str] = []
    memory: list[str] = []

    for _ in range(max_steps):
        if transcript:
            memory_section = (
                "\n\nMemory:\n" + "\n".join(f"- {m}" for m in memory) if memory else ""
            )
            prompt = (
                f"{base_prompt}{tools_section}{react_instructions}"
                f"{memory_section}\n\n{''.join(transcript)}"
            )
        response = llm.generate(prompt).strip()
        action, action_input, final = _extract_action(response)
        if final:
            return final
        if not action or action.lower() == "none":
            return response
        tool = _tool_by_name(tools, action)
        if not tool:
            return f"Unknown tool '{action}'. Available: {', '.join(t.name for t in tools)}"
        observation = tool.run(action_input or "")
        memory.append(f"Observation from {action}: {observation}")
        transcript.append(
            f"Action: {action}\nAction Input: {action_input or ''}\n"
            f"Observation: {observation}\n"
        )

    return "Stopped after max_steps without a final answer."
