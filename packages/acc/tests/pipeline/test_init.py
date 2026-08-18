"""Tests for context building and the placeholder pipeline in acc.pipeline."""

import pathlib

import pytest

import acc.pipeline
from acc.agent.base import AgentResult, BaseAgent
from acc.options import Options
from acc.pipeline.errors import (
    SourceMissingError,
    SpecificationMissingError,
    WorkspaceMissingError,
)


def _options(
    workspace: pathlib.Path,
    plan: pathlib.Path | None = None,
    src: pathlib.Path | None = None,
) -> Options:
    """Builds options as an `acc <workspace>` command line would.

    Args:
        workspace: The workspace to name.
        plan: A --plan override, or `None` for the workspace's convention.
        src: A --src override, or `None` for the workspace's convention.

    Returns:
        Options naming `workspace` and the default agents.
    """
    return Options(
        workspace=workspace,
        plan=plan,
        src=src,
        coding_agent="claude-code",
        review_agent="claude-code",
        coding_agent_executable=None,
        review_agent_executable=None,
    )


def _lay_out(workspace: pathlib.Path) -> None:
    """Creates the workspace layout `build_context` checks for.

    Args:
        workspace: Directory to fill with plan/plan.md and src/.
    """
    (workspace / "plan").mkdir()
    (workspace / "plan" / "plan.md").write_text("# plan\n")
    (workspace / "src").mkdir()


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


def test_build_context_rejects_a_missing_workspace(
    tmp_path: pathlib.Path,
) -> None:
    """A workspace that is not a directory stops the run first.

    Args:
        tmp_path: Parent of a path that does not exist.
    """
    with pytest.raises(WorkspaceMissingError):
        acc.pipeline.build_context(_options(tmp_path / "not-here"))


def test_build_context_rejects_a_missing_plan(tmp_path: pathlib.Path) -> None:
    """A workspace without a plan cannot be compiled.

    Args:
        tmp_path: A workspace with a src tree but no plan.
    """
    (tmp_path / "src").mkdir()
    with pytest.raises(SpecificationMissingError) as caught:
        acc.pipeline.build_context(_options(tmp_path))
    assert str(tmp_path / "plan" / "plan.md") in str(caught.value)


def test_build_context_rejects_a_missing_source_tree(
    tmp_path: pathlib.Path,
) -> None:
    """A workspace without a working tree has nowhere to compile into.

    Args:
        tmp_path: A workspace with a plan but no src tree.
    """
    (tmp_path / "plan").mkdir()
    (tmp_path / "plan" / "plan.md").write_text("# plan\n")
    with pytest.raises(SourceMissingError) as caught:
        acc.pipeline.build_context(_options(tmp_path))
    assert str(tmp_path / "src") in str(caught.value)


def test_build_context_prefers_the_overrides(
    monkeypatch: pytest.MonkeyPatch, tmp_path: pathlib.Path
) -> None:
    """Overridden plan and src win over the workspace's conventional places.

    Args:
        monkeypatch: Used to rig the agents.
        tmp_path: Holds a bare workspace and the overrides outside it.
    """
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    plan = tmp_path / "elsewhere.md"
    plan.write_text("# plan\n")
    src = tmp_path / "checkout"
    src.mkdir()
    _rig(monkeypatch, AgentResult(exit_code=0, output="", diagnostics=""))
    context = acc.pipeline.build_context(_options(workspace, plan, src))
    assert context.plan == plan
    assert context.src == src


def test_build_context_carries_the_resolved_paths(
    monkeypatch: pytest.MonkeyPatch, tmp_path: pathlib.Path
) -> None:
    """A laid-out workspace becomes a context with its paths and agents.

    Args:
        monkeypatch: Used to rig the agents.
        tmp_path: The workspace to lay out.
    """
    _lay_out(tmp_path)
    _rig(monkeypatch, AgentResult(exit_code=0, output="", diagnostics=""))
    context = acc.pipeline.build_context(_options(tmp_path))
    assert context.workspace == tmp_path
    assert context.plan == tmp_path / "plan" / "plan.md"
    assert context.src == tmp_path / "src"
    assert isinstance(context.coding_agent, RiggedAgent)
    assert isinstance(context.review_agent, RiggedAgent)


@pytest.mark.asyncio
async def test_main_passes_and_prints_output(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: pathlib.Path,
) -> None:
    """A successful run prints the agent's answer and passes.

    Args:
        monkeypatch: Used to rig the agent.
        capsys: Captures what the pipeline printed.
        tmp_path: The workspace to lay out.
    """
    _lay_out(tmp_path)
    _rig(
        monkeypatch,
        AgentResult(exit_code=0, output="BetaCat", diagnostics=""),
    )
    assert await acc.pipeline.main(_options(tmp_path)) is True
    assert capsys.readouterr().out == "BetaCat\n"


@pytest.mark.asyncio
async def test_main_reports_agent_giving_up_on_stderr(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: pathlib.Path,
) -> None:
    """A failed run lands on stderr and the compilation does not pass.

    Args:
        monkeypatch: Used to rig the agent.
        capsys: Captures what the pipeline printed.
        tmp_path: The workspace to lay out.
    """
    _lay_out(tmp_path)
    _rig(
        monkeypatch,
        AgentResult(exit_code=1, output="bad model", diagnostics=""),
    )
    assert await acc.pipeline.main(_options(tmp_path)) is False
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "bad model" in captured.err
