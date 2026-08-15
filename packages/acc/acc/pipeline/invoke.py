"""The primitive every pipeline step is built from: run a prompt, get text.

Each step of a compilation — planning, implementing, reviewing — differs only
in the prompt it sends and what it does with the answer. Sending is the same
every time, so it lives here rather than in each step.
"""

import pathlib

from acc.agent.base import BaseAgent


async def run_prompt(
    agent: BaseAgent,
    prompt: str,
    working_directory: pathlib.Path,
    model: str | None = None,
) -> str:
    """Runs one prompt on `agent` and insists it worked.

    `BaseAgent.run` reports a failed run instead of raising, because an adapter
    cannot know whether a failure is fatal. Here it is: a step that did not
    finish has nothing to hand to the next one, so the pipeline stops.

    Args:
        agent: The agent to spend on this step.
        prompt: The instruction for the step, already fully rendered.
        working_directory: Repository the step runs against.
        model: Which model to use, or `None` for the agent's default.

    Returns:
        The agent's final response text.

    Raises:
        RuntimeError: The agent exited non-zero. The message carries its exit
            code and diagnostics, the only record of why it stopped.
    """
    result = await agent.run(prompt, working_directory, model)
    if not result.succeeded:
        raise RuntimeError(
            f"agent exited with {result.exit_code}: "
            f"{result.diagnostics or result.output}"
        )
    return result.output
