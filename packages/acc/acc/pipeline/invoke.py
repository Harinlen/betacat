"""The primitive every pipeline step is built from: run a prompt, get a result.

Each step of a compilation — planning, implementing, reviewing — differs only
in the prompt it sends and what it does with the answer. Sending is the same
every time, so it lives here rather than in each step.
"""

import pathlib

from acc.agent.base import AgentResult, BaseAgent


async def run_prompt(
    agent: BaseAgent,
    prompt: str,
    working_directory: pathlib.Path,
    model: str | None = None,
) -> AgentResult:
    """Runs one prompt on `agent` and reports how it went.

    A run that did not succeed is part of the result, not an exception:
    whether to try again, to switch models, or to record the compilation as
    not passed is the caller's decision, made where the context is.

    Args:
        agent: The agent to spend on this prompt.
        prompt: The instruction to send, already fully rendered.
        working_directory: Repository the agent runs against.
        model: Which model to use, or `None` for the agent's default.

    Returns:
        Everything the run produced, including a non-zero exit code and
        whatever the agent said about it.
    """
    return await agent.run(prompt, working_directory, model)
