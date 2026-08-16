"""Tests for acc.agent.base: construction, lookup, and class-time contracts."""

import pathlib

import pytest

from acc.agent.base import AgentResult, BaseAgent
from acc.agent.errors import AgentNotInstalledError

CANNED_RESULT = AgentResult(exit_code=0, output="", diagnostics="")
"""A result for stub agents whose `run` is never actually awaited."""


class FakeAgent(BaseAgent):
    """An adapter over the stub CLI, for exercising the base class."""

    DEFAULT_EXECUTABLE = "fake_agent.sh"

    INSTALL_REMEDY = "copy tests/fixtures/fake_agent.sh onto PATH"

    async def run(
        self,
        prompt: str,
        working_directory: pathlib.Path,
        model: str | None = None,
    ) -> AgentResult:
        """Returns a canned success; construction is what is under test here.

        Args:
            prompt: Ignored.
            working_directory: Ignored.
            model: Ignored.
        """
        return CANNED_RESULT


def test_default_lookup_resolves_on_path(
    monkeypatch: pytest.MonkeyPatch, fixtures_directory: pathlib.Path
) -> None:
    """With no argument, the binary is found by name on PATH.

    Args:
        monkeypatch: Used to point PATH at the fixtures directory.
        fixtures_directory: Where the stub binary lives.
    """
    monkeypatch.setenv("PATH", str(fixtures_directory))
    agent = FakeAgent()
    assert agent._executable == fixtures_directory / "fake_agent.sh"


def test_default_lookup_missing_names_binary_and_remedy(
    monkeypatch: pytest.MonkeyPatch, tmp_path: pathlib.Path
) -> None:
    """A binary absent from PATH raises, and the message carries the remedy.

    Args:
        monkeypatch: Used to point PATH at an empty directory.
        tmp_path: An empty directory, so the lookup finds nothing.
    """
    monkeypatch.setenv("PATH", str(tmp_path))
    with pytest.raises(AgentNotInstalledError) as caught:
        FakeAgent()
    assert "no executable 'fake_agent.sh' on PATH" in str(caught.value)
    assert FakeAgent.INSTALL_REMEDY in str(caught.value)


def test_explicit_path_is_used_without_consulting_path(
    monkeypatch: pytest.MonkeyPatch, fake_agent_executable: pathlib.Path
) -> None:
    """An explicit path works even when PATH holds nothing at all.

    Args:
        monkeypatch: Used to empty PATH.
        fake_agent_executable: The stub binary, addressed directly.
    """
    monkeypatch.setenv("PATH", "/nonexistent")
    agent = FakeAgent(executable=str(fake_agent_executable))
    assert agent._executable == fake_agent_executable.resolve()


@pytest.mark.parametrize(
    "bad_executable",
    ["/nonexistent/agent", "/tmp", "/etc/hostname", ""],
    ids=["missing", "directory", "not_executable", "empty_string"],
)
def test_explicit_path_rejects_non_executables(bad_executable: str) -> None:
    """Anything that is not an executable file raises at construction.

    Args:
        bad_executable: A path that must not pass for an agent binary.
    """
    with pytest.raises(AgentNotInstalledError):
        FakeAgent(executable=bad_executable)


def test_subclass_without_default_executable_is_rejected() -> None:
    """Leaving out DEFAULT_EXECUTABLE fails when the class is defined."""
    with pytest.raises(TypeError, match="declares no DEFAULT_EXECUTABLE"):

        class NamelessAgent(BaseAgent):
            """An adapter that forgets to name its binary."""

            INSTALL_REMEDY = "irrelevant"

            async def run(
                self,
                prompt: str,
                working_directory: pathlib.Path,
                model: str | None = None,
            ) -> AgentResult:
                """Never reached; class creation fails first.

                Args:
                    prompt: Ignored.
                    working_directory: Ignored.
                    model: Ignored.
                """
                return CANNED_RESULT


def test_subclass_without_install_remedy_is_rejected() -> None:
    """Leaving out INSTALL_REMEDY fails when the class is defined."""
    with pytest.raises(TypeError, match="declares no INSTALL_REMEDY"):

        class UnhelpfulAgent(BaseAgent):
            """An adapter that forgets how it is installed."""

            DEFAULT_EXECUTABLE = "unhelpful"

            async def run(
                self,
                prompt: str,
                working_directory: pathlib.Path,
                model: str | None = None,
            ) -> AgentResult:
                """Never reached; class creation fails first.

                Args:
                    prompt: Ignored.
                    working_directory: Ignored.
                    model: Ignored.
                """
                return CANNED_RESULT


def test_agent_result_succeeded_tracks_exit_code() -> None:
    """`succeeded` is exactly `exit_code == 0`."""
    assert AgentResult(exit_code=0, output="", diagnostics="").succeeded
    assert not AgentResult(exit_code=1, output="", diagnostics="").succeeded
