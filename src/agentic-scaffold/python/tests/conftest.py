from __future__ import annotations

from pathlib import Path
import json

import pytest

from runtime.llm import LlamaCppServerClient, OpenRouterClient


MIN_FILE_COVERAGE = 85.0


@pytest.fixture(autouse=True)
def _stub_llm_generate(monkeypatch: pytest.MonkeyPatch, request: pytest.FixtureRequest):
    if request.node.get_closest_marker("no_llm_stub"):
        yield
        return
    monkeypatch.setattr(OpenRouterClient, "generate", lambda *_: "stubbed")
    monkeypatch.setattr(LlamaCppServerClient, "generate", lambda *_: "stubbed")
    yield


def pytest_sessionfinish(session: pytest.Session, exitstatus: int) -> None:
    coverage_path = Path("coverage.json")
    if not coverage_path.exists():
        return
    data = json.loads(coverage_path.read_text())
    files = data.get("files", {})
    failures: list[str] = []
    for filename, details in files.items():
        path = Path(filename)
        if "runtime" not in path.parts:
            continue
        summary = details.get("summary", {})
        num_statements = summary.get("num_statements", 0)
        if num_statements == 0:
            continue
        percent = summary.get("percent_covered", 0.0)
        if percent < MIN_FILE_COVERAGE:
            failures.append(f"{path}: {percent:.2f}%")

    if failures:
        reporter = session.config.pluginmanager.getplugin("terminalreporter")
        message = (
            f"Per-file coverage below {MIN_FILE_COVERAGE:.0f}%:\n"
            + "\n".join(failures)
        )
        if reporter:
            reporter.write_line(message, red=True)
        session.exitstatus = 1
