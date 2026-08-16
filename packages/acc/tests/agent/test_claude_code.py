"""Tests for acc.agent.claude_code, run against the stub CLI."""

import pathlib

import pytest

from acc.agent.claude_code import ClaudeCode
from acc.agent.errors import AgentSpawnError


@pytest.fixture
def agent(fake_agent_executable: pathlib.Path) -> ClaudeCode:
    """A ClaudeCode adapter pointed at the stub CLI.

    Args:
        fake_agent_executable: The stub standing in for the claude binary.
    """
    return ClaudeCode(executable=str(fake_agent_executable))


@pytest.mark.asyncio
async def test_run_sends_prompt_on_stdin(
    agent: ClaudeCode, tmp_path: pathlib.Path
) -> None:
    """The prompt reaches the CLI through stdin, not argv.

    Args:
        agent: The adapter under test.
        tmp_path: A working directory for the spawned process.
    """
    result = await agent.run("name this repository", tmp_path)
    assert result.succeeded
    assert "stdin:name this repository" in result.output


@pytest.mark.asyncio
async def test_run_asks_for_headless_text_output(
    agent: ClaudeCode, tmp_path: pathlib.Path
) -> None:
    """The CLI is driven with --print and plain text output.

    Args:
        agent: The adapter under test.
        tmp_path: A working directory for the spawned process.
    """
    result = await agent.run("hi", tmp_path)
    assert "--print" in result.output
    assert "--output-format text" in result.output


@pytest.mark.asyncio
async def test_run_forwards_model_only_when_given(
    agent: ClaudeCode, tmp_path: pathlib.Path
) -> None:
    """--model appears exactly when the caller chose a model.

    Args:
        agent: The adapter under test.
        tmp_path: A working directory for the spawned process.
    """
    with_model = await agent.run("hi", tmp_path, model="opus")
    without_model = await agent.run("hi", tmp_path)
    assert "--model opus" in with_model.output
    assert "--model" not in without_model.output


@pytest.mark.asyncio
async def test_run_reports_failure_as_result(
    agent: ClaudeCode,
    tmp_path: pathlib.Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A non-zero exit comes back as a result, with stderr as diagnostics.

    Args:
        agent: The adapter under test.
        tmp_path: A working directory for the spawned process.
        monkeypatch: Used to stage the failure in the stub CLI.
    """
    monkeypatch.setenv("FAKE_AGENT_EXIT", "3")
    monkeypatch.setenv("FAKE_AGENT_STDERR", "model overloaded")
    result = await agent.run("hi", tmp_path)
    assert not result.succeeded
    assert result.exit_code == 3
    assert result.diagnostics == "model overloaded"


@pytest.mark.asyncio
async def test_run_wraps_spawn_failure(
    agent: ClaudeCode, tmp_path: pathlib.Path
) -> None:
    """An OSError out of the spawn call arrives as AgentSpawnError.

    Args:
        agent: The adapter under test.
        tmp_path: Parent of a working directory that does not exist.
    """
    with pytest.raises(AgentSpawnError) as caught:
        await agent.run("hi", tmp_path / "missing")
    assert isinstance(caught.value.cause, OSError)
    assert caught.value.exit_code == 71
