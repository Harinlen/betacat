"""Tests for acc.options: a command line read into Options."""

import pathlib

import pytest

from acc.errors import UsageError
from acc.options import DEFAULT_AGENT, parse


def test_bare_command_line_fills_everything_from_the_current_directory(
    monkeypatch: pytest.MonkeyPatch, tmp_path: pathlib.Path
) -> None:
    """With no arguments the workspace is the cwd and nothing is overridden.

    Args:
        monkeypatch: Used to move into a known directory.
        tmp_path: The directory to run in.
    """
    monkeypatch.chdir(tmp_path)
    options = parse([])
    assert options.workspace == tmp_path
    assert options.plan is None
    assert options.src is None
    assert options.coding_agent == DEFAULT_AGENT
    assert options.review_agent == DEFAULT_AGENT
    assert options.coding_agent_executable is None
    assert options.review_agent_executable is None


def test_unoverridden_paths_stay_unresolved(tmp_path: pathlib.Path) -> None:
    """Naming a workspace fills in no plan and no src.

    The conventional places are not looked up here, but where the
    compilation is assembled.

    Args:
        tmp_path: The workspace to name.
    """
    options = parse([str(tmp_path)])
    assert options.workspace == tmp_path.resolve()
    assert options.plan is None
    assert options.src is None


def test_plan_and_src_override_the_layout(tmp_path: pathlib.Path) -> None:
    """--plan and --src arrive as absolute paths, kept apart from defaults.

    Args:
        tmp_path: The workspace to name; the overrides point outside it.
    """
    options = parse(
        [
            str(tmp_path),
            "--plan",
            "/elsewhere/plan.md",
            "--src",
            "/elsewhere/checkout",
        ]
    )
    assert options.plan == pathlib.Path("/elsewhere/plan.md")
    assert options.src == pathlib.Path("/elsewhere/checkout")


def test_paths_are_settled_against_the_parse_time_cwd(
    monkeypatch: pytest.MonkeyPatch, tmp_path: pathlib.Path
) -> None:
    """Relative arguments become absolute at parse time, not at first use.

    Args:
        monkeypatch: Used to parse from a known directory.
        tmp_path: The directory the relative arguments are taken against.
    """
    monkeypatch.chdir(tmp_path)
    options = parse(["work", "--plan", "the-plan.md"])
    assert options.workspace == tmp_path / "work"
    assert options.plan == tmp_path / "the-plan.md"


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
