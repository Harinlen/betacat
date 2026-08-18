"""What a compilation is: one context, and the steps that act on it.

A step is a stage of the compilation — implementing, reviewing, revising. Steps
are interchangeable: which ones run, and in what order, is the pipeline's
decision, so a step is defined by what it accepts, not by where it sits.

Nothing is handed back in memory. A step delivers by writing its report into
the workspace, which makes the whole compilation re-entrant: the files on disk
are the entire state, and a pipeline restarted after a crash learns where it
got to by reading them.
"""

import abc
import dataclasses
import pathlib

from acc.agent.base import BaseAgent


@dataclasses.dataclass(frozen=True, slots=True)
class TaskContext:
    """Everything one compilation runs on, unchanged from start to finish.

    One acc process compiles one specification, so this is not an entry in a
    queue of jobs — it is the whole state of the run, and every step reads what
    it needs from here rather than from anything it was built with.

    The two agents are separated by who may judge: the work must not be graded
    by the thing that produced it, and that constraint holds for the whole
    compilation, so it is stated here once rather than trusted to each step.
    """

    workspace: pathlib.Path
    """Where this compilation keeps its own state: reports are delivered
    into `reports/` and scratch work belongs in `tmp/`, both under here and
    never anywhere else (docs/design/workspace.md)."""

    plan: pathlib.Path
    """The specification file being compiled, defaults and overrides already
    resolved. Read-only: it is what is being compiled, and a step that
    rewrites its own spec has moved the goalposts."""

    src: pathlib.Path
    """The working tree the specification is compiled into. The only place a
    step may edit, and only the writing stages at that — review reads."""

    coding_agent: BaseAgent
    """The agent that writes code, used by the implement and revise stages."""

    review_agent: BaseAgent
    """The agent that judges code, used by the review stage."""


class BaseStep(abc.ABC):
    """A stage of the compilation, replaceable by any other of the same stage.

    Construction takes only the settings of this implementation — which model
    to spend, how many attempts to allow. Everything the compilation supplies,
    agents included, arrives with the call: an agent is not a step's private
    configuration but a resource of the run, and a step built around one could
    not be handed to a compilation that agreed to review with another.

    An implementation must read nothing but the `TaskContext` it is given, the
    files it points at, and its own settings. No environment, no globals, no
    leftovers from a previous call: whatever it acts on has to be reachable
    from the argument, or the step cannot be replayed, replaced, or tested on
    its own.

    Abstract rather than a typing Protocol: a subclass that forgets to
    implement the call must fail at construction, not quietly inherit an empty
    body and report a stage as done without having run it.
    """

    @abc.abstractmethod
    async def __call__(self, context: TaskContext) -> None:
        """Carries out this stage of the compilation and delivers a report.

        Args:
            context: What the compilation runs on. The step may edit
                `context.src` and must deliver its report under
                `context.workspace`.

        Raises:
            RuntimeError: The stage could not be carried out. A stage that
                merely reaches an unfavourable conclusion — a review that
                rejects the work — has succeeded, and says so in its report.
        """
        ...
