"""The primitive every pipeline step is built from: run a prompt, get text.

Each step of a compilation — planning, implementing, reviewing — differs only
in the prompt it sends and what it does with the answer. Sending is the same
every time, so it lives here rather than in each step.
"""

import pathlib

from acc.agent.base import BaseAgent
from acc.pipeline.errors import AgentFailedError


async def run_prompt(
    agent: BaseAgent,
    prompt: str,
    working_directory: pathlib.Path,
    model: str | None = None,
) -> str:
    """Runs one prompt on `agent` and insists it worked.

    `BaseAgent.run` reports a failed run instead of raising, because an adapter
    cannot know whether a failure is fatal. Here it is: a step that stopped
    early has nothing to hand to the next one, so the pipeline stops.

    Args:
        agent: The agent to spend on this step.
        prompt: The instruction for the step, already fully rendered.
        working_directory: Repository the step runs against.
        model: Which model to use, or `None` for the agent's default.

    Returns:
        The agent's final response text.

    Raises:
        AgentFailedError: The agent exited non-zero, carrying its exit code and
            whatever it said, the only record of why it stopped.
    """
    result = await agent.run(prompt, working_directory, model)
    if not result.succeeded:
        # Claude Code reports its errors on stdout and leaves stderr empty, so
        # neither stream alone is a reliable account of the failure.
        raise AgentFailedError(
            result.exit_code, result.diagnostics or result.output
        )
    return result.output
