"""The compilation pipeline: a plan goes in, an edited repository comes out."""

import pathlib

from acc.agent import Agent
from acc.pipeline.invoke import run_prompt


async def main() -> None:
    """Runs one agent over the current repository.

    A placeholder for the real pipeline: it builds an agent and hands it a
    single prompt, which is enough to check that the agent layer works
    end to end.
    """
    agent = Agent("claude-code")
    print(
        await run_prompt(
            agent,
            "Name this repository in one word.",
            pathlib.Path.cwd(),
        )
    )
