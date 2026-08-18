"""The compilation pipeline: a plan goes in, an edited repository comes out."""

import sys

from acc.agent import Agent
from acc.options import Options
from acc.pipeline.errors import (
    SourceMissingError,
    SpecificationMissingError,
    WorkspaceMissingError,
)
from acc.pipeline.invoke import run_prompt
from acc.pipeline.step import TaskContext


def build_context(options: Options) -> TaskContext:
    """Turns what the caller asked for into what the compilation runs on.

    This is where the workspace's conventions apply: a path the command line
    did not override is looked for at its conventional place under the
    workspace (docs/design/workspace.md). Everything a compilation needs is
    then checked, before any work starts — first the paths, then the agents,
    whose constructors look up their binaries. A mistyped path or a missing
    agent surfaces now, not halfway through a compilation.

    Args:
        options: What the caller asked for.

    Returns:
        The context every step of this compilation will be handed.

    Raises:
        WorkspaceMissingError: The workspace is not a directory.
        SpecificationMissingError: There is no plan file to compile.
        SourceMissingError: There is no working tree to compile into.
        UnknownAgentError: A named agent has no adapter registered.
        AgentNotInstalledError: A named agent's binary was not found.
    """
    if not options.workspace.is_dir():
        raise WorkspaceMissingError(options.workspace)
    plan = (
        options.workspace / "plan" / "plan.md"
        if options.plan is None
        else options.plan
    )
    if not plan.is_file():
        raise SpecificationMissingError(plan)
    src = options.workspace / "src" if options.src is None else options.src
    if not src.is_dir():
        raise SourceMissingError(src)
    return TaskContext(
        workspace=options.workspace,
        plan=plan,
        src=src,
        coding_agent=Agent(
            options.coding_agent, options.coding_agent_executable
        ),
        review_agent=Agent(
            options.review_agent, options.review_agent_executable
        ),
    )


async def main(options: Options) -> bool:
    """Runs one agent over the source tree the caller named.

    A placeholder for the real pipeline: it assembles the context and hands
    the coding agent a single prompt, which is enough to check that the agent
    layer works end to end. The steps are not driven yet.

    Args:
        options: What the caller asked for.

    Returns:
        Whether the compilation passed.

    Raises:
        AccError: Whatever `build_context` found missing — a path or an
            agent; see its docstring for the specific classes.
    """
    context = build_context(options)
    result = await run_prompt(
        context.coding_agent,
        "Name this repository in one word.",
        context.src,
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
