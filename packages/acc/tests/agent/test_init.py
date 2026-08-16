"""Tests for the Agent factory in acc.agent."""

import pathlib

import pytest

import acc.agent
from acc.agent import Agent
from acc.agent.claude_code import ClaudeCode
from acc.pipeline.errors import UnknownAgentError


def test_factory_builds_registered_adapter(
    monkeypatch: pytest.MonkeyPatch, fixtures_directory: pathlib.Path
) -> None:
    """A registered name comes back as an instance of its adapter class.

    Args:
        monkeypatch: Used to satisfy the claude lookup with the stub binary.
        fixtures_directory: Where the stub binary lives.
    """
    monkeypatch.setenv("PATH", str(fixtures_directory))
    monkeypatch.setattr(ClaudeCode, "DEFAULT_EXECUTABLE", "fake_agent.sh")
    agent = Agent("claude-code")
    assert isinstance(agent, ClaudeCode)


def test_factory_rejects_unknown_name_listing_known() -> None:
    """An unregistered name raises, and the message lists what exists."""
    with pytest.raises(UnknownAgentError) as caught:
        Agent("codex")
    assert "unknown agent 'codex'" in str(caught.value)
    for known_name in acc.agent._ADAPTERS:
        assert known_name in str(caught.value)
