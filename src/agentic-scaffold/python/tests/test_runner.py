from runtime.runner import build_prompt, run_agent


class DummyLlm:
    def __init__(self) -> None:
        self.prompt = ""

    def generate(self, prompt: str) -> str:
        self.prompt = prompt
        return "ok"


def test_build_prompt_includes_sections() -> None:
    agent = {
        "systemPrompt": "System rule.",
        "persona": "Persona detail.",
        "examples": ["Example one.", "Example two."],
    }
    prompt = build_prompt(agent, "User input", workspace="/tmp/workspace")
    assert "System rule." in prompt
    assert "Persona:" in prompt
    assert "Example one." in prompt
    assert "User:" in prompt
    assert "Workspace:" in prompt


def test_run_agent_calls_llm() -> None:
    agent = {"systemPrompt": "System rule."}
    llm = DummyLlm()
    result = run_agent(agent, "User input", llm, workspace="/tmp/workspace")
    assert result == "ok"
    assert "User input" in llm.prompt


def test_build_prompt_handles_missing_optional_fields() -> None:
    agent = {"systemPrompt": "System rule."}
    prompt = build_prompt(agent, "User input")
    assert "Persona:" not in prompt
    assert "Examples:" not in prompt
