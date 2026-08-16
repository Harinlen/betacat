"""The review stage: the workspace is judged against the specification."""

from acc.agent.base import BaseAgent
from acc.pipeline.step import BaseStep, Task


class Review(BaseStep):
    """Judges whether the workspace satisfies the specification.

    The gate of the compilation. It compares what is in the workspace with
    what the specification demands and delivers a report carrying its verdict:
    satisfied, and the compilation ends; or a list of gaps, which is exactly
    what the revise stage works from. Rejecting the work is a successful
    review — only failing to judge at all is a failure.

    It edits nothing: a stage that both judges and touches the code would be
    reviewing itself.
    """

    def __init__(self, agent: BaseAgent, model: str | None = None) -> None:
        """Takes what this stage runs on; the job itself arrives per call.

        Args:
            agent: The agent that will do the judging.
            model: Which model to spend, or `None` for the agent's default.
        """
        self._agent = agent
        self._model = model

    async def __call__(self, task: Task) -> None:
        """Judges `task.workspace` against `task.specification`, then reports.

        Args:
            task: The job to work on.

        Raises:
            NotImplementedError: The stage is not written yet.
        """
        raise NotImplementedError
