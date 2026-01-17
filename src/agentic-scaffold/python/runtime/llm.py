from __future__ import annotations

from dataclasses import dataclass
import json
import os
from typing import Any
from http.client import HTTPConnection, HTTPSConnection
from urllib.parse import urlparse


def _build_messages(prompt: str) -> list[dict[str, str]]:
    return [
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": prompt},
    ]


@dataclass
class OpenRouterClient:
    api_key: str
    model: str
    base_url: str = "https://openrouter.ai/api/v1/chat/completions"

    def build_payload(self, prompt: str) -> dict[str, Any]:
        return {
            "model": self.model,
            "messages": _build_messages(prompt),
        }

    def generate(self, prompt: str) -> str:
        parsed = urlparse(self.base_url)
        if parsed.scheme != "https":
            raise ValueError("OpenRouter base_url must use https.")
        payload = self.build_payload(prompt)
        data = json.dumps(payload).encode("utf-8")
        path = parsed.path or "/"
        if parsed.query:
            path = f"{path}?{parsed.query}"
        connection = HTTPSConnection(parsed.hostname, parsed.port or 443, timeout=60)
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        connection.request("POST", path, body=data, headers=headers)
        response = connection.getresponse()
        body = json.loads(response.read().decode("utf-8"))
        return body["choices"][0]["message"]["content"]


@dataclass
class LlamaCppServerClient:
    base_url: str
    model: str | None = None

    def generate(self, prompt: str) -> str:
        parsed = urlparse(self.base_url)
        if parsed.scheme not in {"http", "https"}:
            raise ValueError("LLAMA_CPP_BASE_URL must use http or https.")
        if not parsed.hostname:
            raise ValueError("LLAMA_CPP_BASE_URL must include a hostname.")
        payload = {
            "model": self.model,
            "messages": _build_messages(prompt),
        }
        data = json.dumps(payload).encode("utf-8")
        path = parsed.path or "/v1/chat/completions"
        if parsed.query:
            path = f"{path}?{parsed.query}"
        connection_cls = HTTPSConnection if parsed.scheme == "https" else HTTPConnection
        connection = connection_cls(
            parsed.hostname,
            parsed.port or (443 if parsed.scheme == "https" else 80),
            timeout=60,
        )
        headers = {
            "Content-Type": "application/json",
        }
        connection.request("POST", path, body=data, headers=headers)
        response = connection.getresponse()
        body = json.loads(response.read().decode("utf-8"))
        return body["choices"][0]["message"]["content"]


def get_llm_from_env() -> Any:
    backend = os.getenv("LLM_BACKEND", "llama_cpp").lower()
    if backend == "openrouter":
        api_key = os.getenv("OPENROUTER_API_KEY")
        model = os.getenv("OPENROUTER_MODEL", "openrouter/auto")
        base_url = os.getenv(
            "OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1/chat/completions"
        )
        if not api_key:
            raise ValueError("OPENROUTER_API_KEY is required for OpenRouter backend.")
        return OpenRouterClient(api_key=api_key, model=model, base_url=base_url)

    if backend == "llama_cpp":
        base_url = os.getenv(
            "LLAMA_CPP_BASE_URL", "http://localhost:8080/v1/chat/completions"
        )
        model = os.getenv("LLAMA_CPP_MODEL")
        return LlamaCppServerClient(base_url=base_url, model=model)

    raise ValueError(f"Unknown LLM_BACKEND: {backend}")
