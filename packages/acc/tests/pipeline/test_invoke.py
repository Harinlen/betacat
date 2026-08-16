"""Tests for acc.pipeline.invoke: the run-one-prompt primitive."""

import pathlib

import pytest

from acc.agent.base import AgentResult, BaseAgent
from acc.pipeline.invoke import run_prompt


class StubAgent(BaseAgent):
    """An agent that hands back a canned result without any binary."""

    DEFAULT_EXECUTABLE = "unused"

    INSTALL_REMEDY = "unused"

    def __init__(self, result: AgentResult) -> None:
        """Stores the result to hand back; no binary is looked up.

        Args:
            result: What every `run` call will return.
        """
        self._result = result
        self.seen: list[tuple[str, pathlib.Path, str | None]] = []

    async def run(
        self,
        prompt: str,
        working_directory: pathlib.Path,
        model: str | None = None,
    ) -> AgentResult:
        """Records the call and returns the canned result.

        Args:
            prompt: Recorded for the test to inspect.
            working_directory: Recorded for the test to inspect.
            model: Recorded for the test to inspect.
        """
        self.seen.append((prompt, working_directory, model))
        return self._result


@pytest.mark.asyncio
async def test_run_prompt_hands_arguments_through() -> None:
    """The primitive forwards prompt, directory and model untouched."""
    stub = StubAgent(AgentResult(exit_code=0, output="ok", diagnostics=""))
    await run_prompt(stub, "do it", pathlib.Path("/repo"), model="opus")
    assert stub.seen == [("do it", pathlib.Path("/repo"), "opus")]


@pytest.mark.asyncio
async def test_run_prompt_returns_failure_instead_of_raising() -> None:
    """A failed run is returned as a value; nothing is raised."""
    failed = AgentResult(exit_code=1, output="gave up", diagnostics="")
    result = await run_prompt(StubAgent(failed), "do it", pathlib.Path("/repo"))
    assert result is failed
    assert not result.succeeded
