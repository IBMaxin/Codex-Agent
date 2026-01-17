from runtime.supervisor import select_agent_name


class DummyLLM:
    def __init__(self, response: str) -> None:
        self.response = response

    def generate(self, _prompt: str) -> str:
        return self.response


def test_select_agent_by_keyword() -> None:
    available = ["planner", "coder", "reviewer"]
    assert select_agent_name("Fix the bug in payment flow", available) == "coder"


def test_select_agent_default_planner() -> None:
    available = ["planner", "coder"]
    assert select_agent_name("Unclear request", available) == "planner"


def test_select_agent_by_llm() -> None:
    available = ["planner", "coder", "reviewer"]
    llm = DummyLLM("coder")
    assert select_agent_name("Whatever", available, llm=llm) == "coder"
