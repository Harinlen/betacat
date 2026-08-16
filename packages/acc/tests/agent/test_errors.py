"""Tests for acc.agent.errors: rendering and structured fields."""

import pathlib

from acc.agent.errors import AgentNotInstalledError, AgentSpawnError
from acc.errors import OSFileError, SystemFailureError


def test_agent_not_installed_renders_name_and_remedy() -> None:
    """The message joins what is missing with the adapter's remedy."""
    error = AgentNotInstalledError("claude", "install it with 'npm i -g x'")
    assert str(error) == (
        "no executable 'claude' on PATH; install it with 'npm i -g x'"
    )


def test_agent_not_installed_carries_structured_fields() -> None:
    """The looked-for name stays readable as a field, not only as prose."""
    error = AgentNotInstalledError("claude", "install it")
    assert error.executable == "claude"
    assert isinstance(error, OSFileError)
    assert error.exit_code == 72


def test_agent_spawn_renders_path_and_cause() -> None:
    """The message names the binary and repeats what the system said."""
    cause = OSError("Permission denied")
    error = AgentSpawnError(pathlib.Path("/opt/claude"), cause)
    assert "could not start /opt/claude: Permission denied" in str(error)
    assert "check that it is executable" in str(error)


def test_agent_spawn_carries_structured_fields() -> None:
    """Both the binary and the original OSError stay reachable as fields."""
    cause = OSError("boom")
    error = AgentSpawnError(pathlib.Path("/opt/claude"), cause)
    assert error.executable == pathlib.Path("/opt/claude")
    assert error.cause is cause
    assert isinstance(error, SystemFailureError)
    assert error.exit_code == 71
