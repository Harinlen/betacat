"""The compilation pipeline: a plan goes in, an edited repository comes out."""

import pathlib
import sys

from acc.agent import Agent
from acc.pipeline.invoke import run_prompt


async def main() -> bool:
    """Runs one agent over the current repository.

    A placeholder for the real pipeline: it builds an agent and hands it a
    single prompt, which is enough to check that the agent layer works
    end to end.

    Returns:
        Whether the compilation passed.
    """
    agent = Agent("claude-code")
    result = await run_prompt(
        agent,
        "Name this repository in one word.",
        pathlib.Path.cwd(),
    )
    if not result.succeeded:
        # The agent giving up is a conclusion to report, not an exception:
        # nothing below the entry point can do anything about it. Claude Code
        # reports its errors on stdout and leaves stderr empty, so neither
        # stream alone is a reliable account.
        print(result.diagnostics or result.output, file=sys.stderr)
        return False
    print(result.output)
    return True
