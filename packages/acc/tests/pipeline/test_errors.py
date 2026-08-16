"""Tests for acc.pipeline.errors: rendering and structured fields."""

import pathlib

from acc.errors import CantCreateError, ConfigError, NoInputError
from acc.pipeline.errors import (
    ReportNotWritableError,
    SpecificationMissingError,
    UnknownAgentError,
)


def test_specification_missing_renders_path_and_next_step() -> None:
    """The message names the missing plan and how to get one."""
    error = SpecificationMissingError(pathlib.Path("docs/design/foo.md"))
    assert "no plan at docs/design/foo.md" in str(error)
    assert "compose-plan" in str(error)
    assert error.specification == pathlib.Path("docs/design/foo.md")
    assert isinstance(error, NoInputError)
    assert error.exit_code == 66


def test_report_not_writable_renders_directory_and_cause() -> None:
    """The message names the directory and repeats what the system said."""
    cause = OSError("Read-only file system")
    error = ReportNotWritableError(pathlib.Path("/mnt/reports"), cause)
    assert "cannot create the report directory /mnt/reports" in str(error)
    assert "Read-only file system" in str(error)
    assert error.reports == pathlib.Path("/mnt/reports")
    assert error.cause is cause
    assert isinstance(error, CantCreateError)
    assert error.exit_code == 73


def test_unknown_agent_lists_known_names_sorted() -> None:
    """The message offers every registered name, in stable order."""
    error = UnknownAgentError("codex", ["zeta", "claude-code"])
    assert str(error) == (
        "unknown agent 'codex'; known agents are claude-code, zeta"
    )
    assert error.name == "codex"
    assert isinstance(error, ConfigError)
    assert error.exit_code == 78
