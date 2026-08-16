"""The implement stage: the specification becomes code in the workspace."""

from acc.agent.base import BaseAgent
from acc.pipeline.step import BaseStep, Task


class Implement(BaseStep):
    """Writes the code the specification calls for.

    The first stage of a compilation. It reads the specification, edits the
    workspace to satisfy it, and delivers a report of what it built and what
    it left out; the report is what the review stage judges against.
    """

    def __init__(self, agent: BaseAgent, model: str | None = None) -> None:
        """Takes what this stage runs on; the job itself arrives per call.

        Args:
            agent: The agent that will do the writing.
            model: Which model to spend, or `None` for the agent's default.
        """
        self._agent = agent
        self._model = model

    async def __call__(self, task: Task) -> None:
        """Builds `task.specification` into `task.workspace`, then reports.

        Args:
            task: The job to work on.

        Raises:
            NotImplementedError: The stage is not written yet.
        """
        raise NotImplementedError
