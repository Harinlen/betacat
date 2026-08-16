"""The revise stage: the review's findings are worked into the workspace."""

from acc.pipeline.step import BaseStep, TaskContext


class Revise(BaseStep):
    """Reworks the workspace along the latest review's findings.

    The stage between a rejecting review and the next one. It reads the gaps
    the review reported, edits the workspace to close them, and delivers a
    report of what it changed; the pipeline then sends the work back to
    review. It answers to the findings, not to the specification at large —
    reading the specification afresh and deciding differently would put it in
    the implement stage's seat.
    """

    def __init__(self, model: str | None = None) -> None:
        """Takes this stage's own settings; the compilation arrives per call.

        Args:
            model: Which model to spend, or `None` for the agent's default.
        """
        self._model = model

    async def __call__(self, context: TaskContext) -> None:
        """Closes the reported gaps in the workspace, then reports.

        Runs on `context.coding_agent`, the same agent the implement stage
        used: closing a gap is writing code, not judging it.

        Args:
            context: What the compilation runs on.

        Raises:
            NotImplementedError: The stage is not written yet.
        """
        raise NotImplementedError
