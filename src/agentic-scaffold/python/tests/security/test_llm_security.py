import pytest

from runtime.llm import LlamaCppServerClient, OpenRouterClient


@pytest.mark.security
@pytest.mark.no_llm_stub
def test_openrouter_requires_https_base_url() -> None:
    client = OpenRouterClient(
        api_key="x", model="test-model", base_url="http://example.com"
    )
    with pytest.raises(ValueError):
        client.generate("Hello")


@pytest.mark.security
@pytest.mark.no_llm_stub
def test_llama_cpp_generate_validates_base_url() -> None:
    client = LlamaCppServerClient(base_url="ftp://example.com")
    with pytest.raises(ValueError):
        client.generate("Hello")
    client = LlamaCppServerClient(base_url="http:///v1/chat/completions")
    with pytest.raises(ValueError):
        client.generate("Hello")
