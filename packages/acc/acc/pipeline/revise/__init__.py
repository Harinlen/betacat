"""The revise stage: the review's findings are worked into the workspace."""

from acc.agent.base import BaseAgent
from acc.pipeline.step import BaseStep, Task


class Revise(BaseStep):
    """Reworks the workspace along the latest review's findings.

    The stage between a rejecting review and the next one. It reads the gaps
    the review reported, edits the workspace to close them, and delivers a
    report of what it changed; the pipeline then sends the work back to
    review. It answers to the findings, not to the specification at large —
    reading the specification afresh and deciding differently would put it in
    the implement stage's seat.
    """

    def __init__(self, agent: BaseAgent, model: str | None = None) -> None:
        """Takes what this stage runs on; the job itself arrives per call.

        Args:
            agent: The agent that will do the reworking.
            model: Which model to spend, or `None` for the agent's default.
        """
        self._agent = agent
        self._model = model

    async def __call__(self, task: Task) -> None:
        """Closes the reported gaps in `task.workspace`, then reports.

        Args:
            task: The job to work on.

        Raises:
            NotImplementedError: The stage is not written yet.
        """
        raise NotImplementedError
