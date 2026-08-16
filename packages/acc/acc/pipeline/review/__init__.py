"""The review stage: the workspace is judged against the specification."""

from acc.pipeline.step import BaseStep, TaskContext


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

    def __init__(self, model: str | None = None) -> None:
        """Takes this stage's own settings; the compilation arrives per call.

        Args:
            model: Which model to spend, or `None` for the agent's default.
        """
        self._model = model

    async def __call__(self, context: TaskContext) -> None:
        """Judges the workspace against the specification, then reports.

        Runs on `context.review_agent`, never on the agent that wrote the code.

        Args:
            context: What the compilation runs on.

        Raises:
            NotImplementedError: The stage is not written yet.
        """
        raise NotImplementedError
