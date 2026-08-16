"""What the pipeline recognises as going wrong.

The agent layer reports a failed run as a value and raises nothing: an adapter
cannot know whether a failure ends the work. The pipeline can, so turning that
report into an exception — and naming it — belongs here.
"""

from acc.errors import AccError


class AgentFailedError(AccError):
    """An agent ran but could not finish the work it was given.

    Its own concern, not acc's: the model refused, ran out of turns, or the
    task was impossible as stated. Retrying with a different prompt or model
    can succeed, so this is kept apart from acc being unable to run at all.
    """

    def __init__(self, exit_code: int, details: str) -> None:
        """Records how the agent gave up.

        Args:
            exit_code: Status the agent exited with, always non-zero.
            details: Whatever the agent said about it — the only record of why
                it stopped.
        """
        super().__init__(f"agent exited with {exit_code}: {details}")
        self.exit_code = exit_code
        self.details = details
