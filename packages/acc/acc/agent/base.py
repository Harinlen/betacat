"""Base class shared by every coding-agent adapter.

An adapter wraps one external coding agent (Claude Code, Codex, opencode, ...)
behind a single interface so the pipeline can drive any of them without knowing
which one it holds.
"""

import abc
import dataclasses
import os
import pathlib
import shutil
from typing import ClassVar

from acc.agent.errors import AgentNotInstalledError


@dataclasses.dataclass(frozen=True, slots=True)
class AgentResult:
    """Everything one agent run produced.

    A failed run is a result, not an exception: in a fleet an agent giving up
    is ordinary, and the pipeline has to record why before moving on. Only
    never getting to run at all — a missing binary, a refused spawn — raises.
    """

    exit_code: int
    """Process exit status. Zero means the agent finished its work."""

    output: str
    """The agent's final response, from stdout, trailing newlines stripped."""

    diagnostics: str
    """Whatever the agent wrote to stderr: warnings, tracebacks, progress.

    Kept even on success, because agents warn about work they skipped and that
    warning is the only trace of it.
    """

    @property
    def succeeded(self) -> bool:
        """Whether the agent exited cleanly."""
        return self.exit_code == 0


class BaseAgent(abc.ABC):
    """A coding agent, invoked through a command line, that takes work.

    Every agent in the fleet is a binary on PATH, so construction is the same
    for all of them: the only thing an instance holds is which binary to spawn.
    Subclasses supply the default name and are not expected to define an
    `__init__` of their own — uniform construction is what lets the `Agent`
    factory build any of them without knowing which it built.

    Everything else the pipeline decides per task — prompt, repository, model —
    arrives as an argument to `run`, so one instance can be driven over many
    repositories at once.
    """

    DEFAULT_EXECUTABLE: ClassVar[str]
    """Name of the binary, looked up on PATH when it is a bare name."""

    INSTALL_REMEDY: ClassVar[str]
    """How to install this agent, shown when its binary is missing."""

    def __init_subclass__(cls, **kwargs: object) -> None:
        """Rejects an adapter that leaves out a required class attribute.

        Args:
            kwargs: Passed through to the base implementation.

        Raises:
            TypeError: The subclass declares no `DEFAULT_EXECUTABLE` or no
                `INSTALL_REMEDY`. Either omission would otherwise surface only
                when an instance is first built, or when its binary first goes
                missing — the worst possible moments.
        """
        super().__init_subclass__(**kwargs)
        for required in ("DEFAULT_EXECUTABLE", "INSTALL_REMEDY"):
            if not hasattr(cls, required):
                raise TypeError(f"{cls.__name__} declares no {required}")

    def __init__(self, executable: str | None = None) -> None:
        """Locates the binary to spawn without starting it.

        Two cases, told apart by whether the caller said anything:

        * A given `executable` is a path, read the way a shell would read it —
          `~` expanded, anything relative taken against the current directory.
          It is used as given; PATH is not consulted.
        * Otherwise `DEFAULT_EXECUTABLE` is looked up on PATH as the
          environment stands now.

        Either way the answer is settled here rather than at spawn time, so a
        missing agent surfaces when the fleet is assembled and every later
        failure names one fixed path.

        Args:
            executable: Path to the binary, overriding `DEFAULT_EXECUTABLE`.
                Meant for tests and for machines where the agent sits off PATH;
                the factory never sets it.

        Raises:
            AgentNotInstalledError: The given path is not an executable file,
                or nothing named `DEFAULT_EXECUTABLE` is on PATH.
        """
        if executable is None:
            found = shutil.which(self.DEFAULT_EXECUTABLE)
            if found is None:
                raise AgentNotInstalledError(
                    self.DEFAULT_EXECUTABLE, self.INSTALL_REMEDY
                )
            self._executable = pathlib.Path(found)
            return

        path = pathlib.Path(executable).expanduser().resolve()
        if not (path.is_file() and os.access(path, os.X_OK)):
            raise AgentNotInstalledError(str(path), self.INSTALL_REMEDY)
        self._executable = path

    @abc.abstractmethod
    async def run(
        self,
        prompt: str,
        working_directory: pathlib.Path,
        model: str | None = None,
    ) -> AgentResult:
        """Runs the agent once on `prompt` and waits for it to finish.

        Args:
            prompt: The instruction handed to the agent, already fully
                rendered; the adapter does no templating of its own.
            working_directory: Directory the agent runs in, which is also the
                repository it may edit. Chosen per run, not per instance, so
                one agent can be driven over several checkouts.
            model: Which model the agent should use, named as that agent names
                it. `None` leaves the choice to the agent's own configuration.

        Returns:
            What the run produced, including a non-zero exit code and whatever
            the agent said about it. Intermediate turns and tool calls are not
            reported; an adapter that wants to surface them does so as a side
            effect (logging, callbacks).

        Raises:
            AgentSpawnError: The agent could not be started at all, so there
                is no result to speak of.
        """
