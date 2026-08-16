"""The compilation pipeline: a plan goes in, an edited repository comes out."""

import sys

from acc.agent import Agent
from acc.options import Options
from acc.pipeline.invoke import run_prompt
from acc.pipeline.step import TaskContext


def build_context(options: Options) -> TaskContext:
    """Turns what the caller asked for into what the compilation runs on.

    The one place agents are constructed, and deliberately before any work
    starts: an agent looks up its binary at construction, so an agent missing
    from the machine surfaces here, not halfway through a compilation.

    Args:
        options: What the caller asked for.

    Returns:
        The context every step of this compilation will be handed.

    Raises:
        UnknownAgentError: A named agent has no adapter registered.
        AgentNotInstalledError: A named agent's binary was not found.
    """
    return TaskContext(
        workspace=options.workspace,
        coding_agent=Agent(
            options.coding_agent, options.coding_agent_executable
        ),
        review_agent=Agent(
            options.review_agent, options.review_agent_executable
        ),
    )


async def main(options: Options) -> bool:
    """Runs one agent over the workspace the caller named.

    A placeholder for the real pipeline: it assembles the context and hands
    the coding agent a single prompt, which is enough to check that the agent
    layer works end to end. The steps are not driven yet.

    Args:
        options: What the caller asked for.

    Returns:
        Whether the compilation passed.

    Raises:
        UnknownAgentError: A named agent has no adapter registered.
        AgentNotInstalledError: A named agent's binary was not found.
    """
    context = build_context(options)
    result = await run_prompt(
        context.coding_agent,
        "Name this repository in one word.",
        context.workspace,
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
