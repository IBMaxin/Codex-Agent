from __future__ import annotations

from runtime.runner import Tool, run_agent


def test_run_agent_handles_tool_flow():
    class FakeLLM:
        def __init__(self):
            self._calls = 0

        def generate(self, prompt: str) -> str:
            # first call asks to run a tool, second call returns final
            self._calls += 1
            if self._calls == 1:
                return "Action: echo\nAction Input: hello"
            return "Final: all-done"

    invoked: list[str] = []

    def echo_run(inp: str) -> str:
        invoked.append(inp)
        return inp[::-1]

    llm = FakeLLM()
    tool = Tool(name="echo", description="reverse", run=echo_run)

    agent = {"systemPrompt": "sys"}
    res = run_agent(agent, "please", llm, tools=[tool], max_steps=3)
    assert res == "all-done"
    assert invoked == ["hello"]


def test_run_agent_unknown_tool_returns_message():
    class LLMUnknown:
        def generate(self, prompt: str) -> str:
            return "Action: no_such_tool\nAction Input: x"

    llm = LLMUnknown()
    agent = {"systemPrompt": "sys"}
    out = run_agent(agent, "u", llm, tools=[], max_steps=1)
    assert "Unknown tool 'no_such_tool'" in out


def test_run_agent_action_none_returns_response():
    class LLMNone:
        def generate(self, prompt: str) -> str:
            return "Action: none\nI will do nothing"

    llm = LLMNone()
    agent = {"systemPrompt": "sys"}
    out = run_agent(agent, "u", llm, tools=[], max_steps=1)
    assert "Action: none" in out
