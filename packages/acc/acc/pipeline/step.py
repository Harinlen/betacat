"""What a compilation is made of: one task, and the steps that act on it.

A step is a stage of the compilation — implementing, reviewing, revising. Steps
are interchangeable: which ones run, and in what order, is the pipeline's
decision, so a step is defined by what it accepts, not by where it sits.

Nothing is handed back in memory. A step delivers by writing a report into the
task's report directory, which makes the whole compilation re-entrant: the
files on disk are the entire state, and a pipeline restarted after a crash
learns where it got to by reading them.
"""

import abc
import dataclasses
import pathlib


@dataclasses.dataclass(frozen=True, slots=True)
class Task:
    """One code-implementation job, unchanged for the whole compilation.

    The three directories are separated by who may write to them, which is the
    only thing keeping a step from quietly reaching into another's business.
    """

    workspace: pathlib.Path
    """The repository being built. The only place a step may edit."""

    specification: pathlib.Path
    """The plan that defines the job. Read-only: it is what is being compiled,
    and a step that rewrites its own spec has moved the goalposts."""

    reports: pathlib.Path
    """Directory the steps deliver into, one report per step, in order.

    This is the whole interface between steps, and the whole record of the
    compilation. A step reads its predecessors' reports from here and writes
    its own; it passes nothing in memory.
    """


class BaseStep(abc.ABC):
    """A stage of the compilation, replaceable by any other of the same stage.

    Construction is where an implementation takes what it needs to work — an
    agent, a model, its own settings — so that the call itself carries only the
    job. That split is what lets the pipeline swap one implementation of a
    stage for another without either knowing about the other.

    An implementation must read nothing but the `Task` it is given and the
    files that task points at. No environment, no globals, no leftovers from a
    previous call: whatever it acts on has to be reachable from the argument,
    or the step cannot be replayed, replaced, or tested on its own.

    Abstract rather than a typing Protocol: a subclass that forgets to
    implement the call must fail at construction, not quietly inherit an empty
    body and report a stage as done without having run it.
    """

    @abc.abstractmethod
    async def __call__(self, task: Task) -> None:
        """Carries out this stage of `task` and delivers a report.

        Args:
            task: The job to work on. The step may edit `task.workspace` and
                must write its report into `task.reports`.

        Raises:
            RuntimeError: The stage could not be carried out. A stage that
                merely reaches an unfavourable conclusion — a review that
                rejects the work — has succeeded, and says so in its report.
        """
        ...
