"""What the command line says, turned into what the compilation runs on.

Everything here answers one question: what did the caller ask for? Nothing is
opened, spawned or built — parsing decides the shape of the run, and the layers
below act on it. That split is what lets the pipeline be driven from a test
without a command line at all.

The workspace layout, and which of its paths the command line may override,
is specified in docs/design/workspace.md.
"""

import argparse
import dataclasses
import pathlib
from typing import NoReturn

from acc.errors import UsageError

DEFAULT_AGENT = "claude-code"
"""Which agent both stages run on unless the caller names another."""


@dataclasses.dataclass(frozen=True, slots=True)
class Options:
    """What the caller asked for, already read but not yet acted on.

    Overrides are kept as overrides: an option the caller did not give is
    `None` here, not a filled-in default, so the workspace's conventional
    places are looked up exactly once — when the compilation is assembled.
    Nothing has been checked against the filesystem yet either; that is
    `build_context`'s first act.
    """

    workspace: pathlib.Path
    """Where this compilation keeps its own state — reports, scratch — and
    the conventional home of the plan and the source tree."""

    plan: pathlib.Path | None
    """Where `--plan` pointed, made absolute, or `None` for the workspace's
    `plan/plan.md` — the way `make -f` overrides the Makefile."""

    src: pathlib.Path | None
    """Where `--src` pointed, made absolute, or `None` for the workspace's
    `src` — the way `cmake -S` names the source directory."""

    coding_agent: str
    """Registry name of the agent that writes code."""

    review_agent: str
    """Registry name of the agent that judges code."""

    coding_agent_executable: str | None
    """Where the coding agent's binary sits, or `None` to look it up on PATH."""

    review_agent_executable: str | None
    """Where the review agent's binary sits, or `None` to look it up on PATH."""


class _Parser(argparse.ArgumentParser):
    """An argument parser that reports a bad command line acc's way.

    argparse answers a usage error by printing and exiting 2. acc has one
    channel for anticipated failures — an `AccError` carrying its own exit
    code — and one place that prints them; a parser that exits on its own
    would bypass both and hand the shell a code that means nothing here.
    """

    def error(self, message: str) -> NoReturn:
        """Raises the usage error instead of exiting.

        Args:
            message: What argparse found wrong with the command line.

        Raises:
            UsageError: Always.
        """
        raise UsageError(f"{message}; run 'acc --help' for usage")


def _build_parser() -> _Parser:
    """Describes acc's command line.

    Returns:
        A parser that turns argv into the fields of `Options`.
    """
    parser = _Parser(
        prog="acc",
        description="Compile a plan into code with an agent fleet.",
    )
    parser.add_argument(
        "workspace",
        nargs="?",
        default=None,
        help="workspace to compile in; defaults to the current directory",
    )
    parser.add_argument(
        "--plan",
        default=None,
        metavar="FILE",
        help="plan to compile (default: <workspace>/plan/plan.md)",
    )
    parser.add_argument(
        "--src",
        default=None,
        metavar="DIR",
        help="working tree to edit (default: <workspace>/src)",
    )
    parser.add_argument(
        "--coding-agent",
        default=DEFAULT_AGENT,
        help=f"agent that writes code (default: {DEFAULT_AGENT})",
    )
    parser.add_argument(
        "--review-agent",
        default=DEFAULT_AGENT,
        help=f"agent that judges code (default: {DEFAULT_AGENT})",
    )
    # Separate from --coding-agent rather than accepting a path in it: a name
    # is chosen per fleet and a path per machine, and conflating them would
    # make a working command line unportable to the next machine.
    parser.add_argument(
        "--coding-agent-executable",
        default=None,
        metavar="PATH",
        help="binary for the coding agent, when it is not on PATH",
    )
    parser.add_argument(
        "--review-agent-executable",
        default=None,
        metavar="PATH",
        help="binary for the review agent, when it is not on PATH",
    )
    return parser


def _resolve(path: str) -> pathlib.Path:
    """Reads a path the way a shell would.

    `~` expanded, anything relative taken against the current directory —
    settled at parse time, so a later chdir cannot move any path out from
    under the run.

    Args:
        path: The path as the caller wrote it.

    Returns:
        The absolute form.
    """
    return pathlib.Path(path).expanduser().resolve()


def parse(argv: list[str] | None = None) -> Options:
    """Reads a command line.

    Args:
        argv: Arguments without the program name. `None` reads `sys.argv`.

    Returns:
        What the caller asked for: absolute paths where the caller gave one,
        `None` where the workspace's convention is to apply.

    Raises:
        UsageError: The command line does not parse.
    """
    arguments = _build_parser().parse_args(argv)
    return Options(
        workspace=(
            pathlib.Path.cwd()
            if arguments.workspace is None
            else _resolve(arguments.workspace)
        ),
        plan=None if arguments.plan is None else _resolve(arguments.plan),
        src=None if arguments.src is None else _resolve(arguments.src),
        coding_agent=arguments.coding_agent,
        review_agent=arguments.review_agent,
        coding_agent_executable=arguments.coding_agent_executable,
        review_agent_executable=arguments.review_agent_executable,
    )
