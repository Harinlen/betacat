"""Tests for the placeholder pipeline in acc.pipeline."""

import pathlib

import pytest

import acc.pipeline
from acc.agent.base import AgentResult, BaseAgent
from acc.options import Options


def _options() -> Options:
    """Builds the options the placeholder pipeline needs.

    Returns:
        A command line naming the current directory and the default agents.
    """
    return Options(
        workspace=pathlib.Path.cwd(),
        coding_agent="claude-code",
        review_agent="claude-code",
        coding_agent_executable=None,
        review_agent_executable=None,
    )


class RiggedAgent(BaseAgent):
    """An agent rigged to answer with one fixed result."""

    DEFAULT_EXECUTABLE = "unused"

    INSTALL_REMEDY = "unused"

    def __init__(self, result: AgentResult) -> None:
        """Stores the result to hand back; no binary is looked up.

        Args:
            result: What every `run` call will return.
        """
        self._result = result

    async def run(
        self,
        prompt: str,
        working_directory: pathlib.Path,
        model: str | None = None,
    ) -> AgentResult:
        """Returns the rigged result.

        Args:
            prompt: Ignored.
            working_directory: Ignored.
            model: Ignored.
        """
        return self._result


def _rig(monkeypatch: pytest.MonkeyPatch, result: AgentResult) -> None:
    """Points the pipeline's agent factory at a rigged agent.

    Args:
        monkeypatch: Used to replace the factory the pipeline calls.
        result: What the rigged agent will answer.
    """
    monkeypatch.setattr(
        acc.pipeline,
        "Agent",
        lambda name, executable=None: RiggedAgent(result),
    )


@pytest.mark.asyncio
async def test_main_passes_and_prints_output(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """A successful run prints the agent's answer and passes.

    Args:
        monkeypatch: Used to rig the agent.
        capsys: Captures what the pipeline printed.
    """
    _rig(
        monkeypatch,
        AgentResult(exit_code=0, output="BetaCat", diagnostics=""),
    )
    assert await acc.pipeline.main(_options()) is True
    assert capsys.readouterr().out == "BetaCat\n"


@pytest.mark.asyncio
async def test_main_reports_agent_giving_up_on_stderr(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """A failed run lands on stderr and the compilation does not pass.

    Args:
        monkeypatch: Used to rig the agent.
        capsys: Captures what the pipeline printed.
    """
    _rig(
        monkeypatch,
        AgentResult(exit_code=1, output="bad model", diagnostics=""),
    )
    assert await acc.pipeline.main(_options()) is False
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "bad model" in captured.err
