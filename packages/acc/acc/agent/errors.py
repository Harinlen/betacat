"""What can go wrong between acc and an agent's binary.

Both errors here are raised by the agent layer itself, at the point where the
foreign failure occurs — a missing lookup result, an `OSError` out of the
spawn call — so nothing above this layer ever has to inspect anything but
`AccError` subclasses.
"""

import pathlib

from acc.errors import OSFileError, SystemFailureError


class AgentNotInstalledError(OSFileError):
    """No executable binary was found for an agent."""

    def __init__(self, executable: str, remedy: str) -> None:
        """Renders what is missing together with what to do about it.

        Args:
            executable: The name that was looked for.
            remedy: How to obtain this particular agent, supplied by the
                adapter, which is the only layer that knows.
        """
        super().__init__(f"no executable {executable!r} on PATH; {remedy}")
        self.executable = executable


class AgentSpawnError(SystemFailureError):
    """The binary is there, but the system would not run it."""

    def __init__(self, executable: pathlib.Path, cause: OSError) -> None:
        """Renders what refused to start and why.

        Args:
            executable: The binary that could not be spawned.
            cause: What the operating system said.
        """
        super().__init__(
            f"could not start {executable}: {cause}; "
            f"check that it is executable and that the system can spawn "
            f"processes"
        )
        self.executable = executable
        self.cause = cause
