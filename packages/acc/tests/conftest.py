"""Fixtures shared across the acc test suite."""

import pathlib

import pytest

FIXTURES = pathlib.Path(__file__).parent / "fixtures"


@pytest.fixture
def fixtures_directory() -> pathlib.Path:
    """Directory holding the test material files."""
    return FIXTURES


@pytest.fixture
def fake_agent_executable() -> pathlib.Path:
    """The executable stub that stands in for any agent CLI.

    It echoes its argv and stdin back on stdout and obeys FAKE_AGENT_EXIT and
    FAKE_AGENT_STDERR, so tests can stage success and failure without a real
    agent installed.
    """
    return FIXTURES / "fake_agent.sh"
