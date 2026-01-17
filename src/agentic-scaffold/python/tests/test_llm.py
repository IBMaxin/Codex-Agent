import json

import pytest

from runtime.llm import LlamaCppServerClient, OpenRouterClient, get_llm_from_env


def test_openrouter_payload_includes_prompt() -> None:
    client = OpenRouterClient(api_key="x", model="test-model")
    payload = client.build_payload("Hello")
    assert payload["model"] == "test-model"
    assert payload["messages"][1]["content"] == "Hello"


def test_get_llm_from_env_openrouter_requires_key(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("LLM_BACKEND", "openrouter")
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    with pytest.raises(ValueError):
        get_llm_from_env()


def test_get_llm_from_env_llama_builds_client(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LLM_BACKEND", "llama_cpp")
    monkeypatch.setenv("LLAMA_CPP_BASE_URL", "http://localhost:8080/v1/chat/completions")
    monkeypatch.setenv("LLAMA_CPP_MODEL", "local-model")
    client = get_llm_from_env()
    assert isinstance(client, LlamaCppServerClient)


@pytest.mark.no_llm_stub
def test_openrouter_generate_builds_request(monkeypatch: pytest.MonkeyPatch) -> None:
    captured: dict[str, object] = {}

    class FakeResponse:
        def read(self) -> bytes:
            return json.dumps({"choices": [{"message": {"content": "ok"}}]}).encode(
                "utf-8"
            )

    class FakeConnection:
        def __init__(self, host: str, port: int, timeout: int) -> None:
            captured["host"] = host
            captured["port"] = port
            captured["timeout"] = timeout

        def request(self, method: str, path: str, body: bytes, headers: dict) -> None:
            captured["method"] = method
            captured["path"] = path
            captured["headers"] = headers
            captured["body"] = body

        def getresponse(self) -> FakeResponse:
            return FakeResponse()

    monkeypatch.setattr("runtime.llm.HTTPSConnection", FakeConnection)
    client = OpenRouterClient(
        api_key="x",
        model="test-model",
        base_url="https://example.com/v1/chat/completions?foo=bar",
    )
    result = client.generate("Hello")
    assert result == "ok"
    assert captured["host"] == "example.com"
    assert captured["port"] == 443
    assert captured["path"] == "/v1/chat/completions?foo=bar"
    assert captured["headers"]["Authorization"] == "Bearer x"
    body = json.loads(captured["body"].decode("utf-8"))
    assert body["model"] == "test-model"
    assert body["messages"][1]["content"] == "Hello"


@pytest.mark.no_llm_stub
def test_llama_cpp_generate_uses_http_and_default_path(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    captured: dict[str, object] = {}

    class FakeResponse:
        def read(self) -> bytes:
            return json.dumps({"choices": [{"message": {"content": "ok"}}]}).encode(
                "utf-8"
            )

    class FakeConnection:
        def __init__(self, host: str, port: int, timeout: int) -> None:
            captured["host"] = host
            captured["port"] = port
            captured["timeout"] = timeout

        def request(self, method: str, path: str, body: bytes, headers: dict) -> None:
            captured["method"] = method
            captured["path"] = path
            captured["headers"] = headers
            captured["body"] = body

        def getresponse(self) -> FakeResponse:
            return FakeResponse()

    monkeypatch.setattr("runtime.llm.HTTPConnection", FakeConnection)
    client = LlamaCppServerClient(base_url="http://localhost:8080")
    result = client.generate("Hello")
    assert result == "ok"
    assert captured["host"] == "localhost"
    assert captured["port"] == 8080
    assert captured["path"] == "/v1/chat/completions"

