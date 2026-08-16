"""The implement stage: the specification becomes code in the workspace."""

from acc.pipeline.step import BaseStep, TaskContext


class Implement(BaseStep):
    """Writes the code the specification calls for.

    The first stage of a compilation. It reads the specification, edits the
    workspace to satisfy it, and delivers a report of what it built and what
    it left out; the report is what the review stage judges against.
    """

    def __init__(self, model: str | None = None) -> None:
        """Takes this stage's own settings; the compilation arrives per call.

        Args:
            model: Which model to spend, or `None` for the agent's default.
        """
        self._model = model

    async def __call__(self, context: TaskContext) -> None:
        """Builds the specification into the workspace, then reports.

        Runs on `context.coding_agent`.

        Args:
            context: What the compilation runs on.

        Raises:
            NotImplementedError: The stage is not written yet.
        """
        raise NotImplementedError
