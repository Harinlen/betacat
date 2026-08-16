"""Tests for acc.options: a command line read into Options."""

import pathlib

import pytest

from acc.errors import UsageError
from acc.options import DEFAULT_AGENT, parse
from acc.pipeline.errors import WorkspaceMissingError


def test_bare_command_line_compiles_the_current_directory(
    monkeypatch: pytest.MonkeyPatch, tmp_path: pathlib.Path
) -> None:
    """With no arguments the workspace is the current directory.

    Args:
        monkeypatch: Used to move into a known directory.
        tmp_path: The directory to run in.
    """
    monkeypatch.chdir(tmp_path)
    options = parse([])
    assert options.workspace == pathlib.Path.cwd()
    assert options.coding_agent == DEFAULT_AGENT
    assert options.review_agent == DEFAULT_AGENT
    assert options.coding_agent_executable is None
    assert options.review_agent_executable is None


def test_workspace_argument_is_resolved(tmp_path: pathlib.Path) -> None:
    """A named workspace comes back absolute, so a later chdir cannot move it.

    Args:
        tmp_path: The directory to name.
    """
    assert parse([str(tmp_path)]).workspace == tmp_path.resolve()


def test_missing_workspace_is_reported_before_anything_runs(
    tmp_path: pathlib.Path,
) -> None:
    """A workspace that is not a directory stops the run.

    Args:
        tmp_path: Parent of a path that does not exist.
    """
    absent = tmp_path / "not-here"
    with pytest.raises(WorkspaceMissingError) as caught:
        parse([str(absent)])
    assert str(absent) in str(caught.value)


def test_each_agent_is_named_and_located_separately(
    tmp_path: pathlib.Path,
) -> None:
    """The two agents take their names and binaries independently.

    Args:
        tmp_path: The workspace to name.
    """
    options = parse(
        [
            str(tmp_path),
            "--coding-agent",
            "codex",
            "--coding-agent-executable",
            "/opt/codex",
            "--review-agent",
            "claude-code",
            "--review-agent-executable",
            "/opt/claude",
        ]
    )
    assert (options.coding_agent, options.coding_agent_executable) == (
        "codex",
        "/opt/codex",
    )
    assert (options.review_agent, options.review_agent_executable) == (
        "claude-code",
        "/opt/claude",
    )


def test_bad_command_line_raises_usage_error() -> None:
    """An unknown option raises instead of exiting the way argparse would."""
    with pytest.raises(UsageError) as caught:
        parse(["--no-such-option"])
    assert "acc --help" in str(caught.value)
