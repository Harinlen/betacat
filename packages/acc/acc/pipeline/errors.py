"""What can go wrong while assembling a compilation.

Note what is absent: an agent failing to finish its work is not an error at
all. That is a result, reported by `run_prompt`'s return value and ultimately
by `EXIT_FAILURE`; the pipeline decides in place whether to retry or to record
the compilation as not passed.
"""

import pathlib
from collections.abc import Iterable

from acc.errors import CantCreateError, ConfigError, NoInputError


class SpecificationMissingError(NoInputError):
    """The plan is not at the path acc was given."""

    def __init__(self, specification: pathlib.Path) -> None:
        """Renders which plan is missing and how to get one.

        Args:
            specification: Where the plan was expected.
        """
        super().__init__(
            f"no plan at {specification}; "
            f"write one with the compose-plan skill, or point --plan at "
            f"an existing plan"
        )
        self.specification = specification


class WorkspaceMissingError(NoInputError):
    """The workspace is not a directory acc can work in."""

    def __init__(self, workspace: pathlib.Path) -> None:
        """Renders which workspace is missing.

        Args:
            workspace: Where the repository was expected.
        """
        super().__init__(
            f"no directory at {workspace}; "
            f"pass an existing workspace, or run acc inside one"
        )
        self.workspace = workspace


class SourceMissingError(NoInputError):
    """The working tree to compile into is not where acc was pointed."""

    def __init__(self, src: pathlib.Path) -> None:
        """Renders which source tree is missing and how to provide one.

        Args:
            src: Where the working tree was expected.
        """
        super().__init__(
            f"no source tree at {src}; "
            f"check out the project there, or point --src at it"
        )
        self.src = src


class ReportNotWritableError(CantCreateError):
    """The reports directory cannot be created, so nothing can be delivered."""

    def __init__(self, reports: pathlib.Path, cause: OSError) -> None:
        """Renders where delivery failed and why.

        Args:
            reports: The directory that could not be created.
            cause: What the operating system said.
        """
        super().__init__(
            f"cannot create the report directory {reports}: {cause}; "
            f"free up the path, or point --reports somewhere writable"
        )
        self.reports = reports
        self.cause = cause


class UnknownAgentError(ConfigError):
    """The configuration names an agent nobody registered."""

    def __init__(self, name: str, known: Iterable[str]) -> None:
        """Renders the unknown name together with the ones that exist.

        Args:
            name: The name that was asked for.
            known: Every registered agent name.
        """
        super().__init__(
            f"unknown agent {name!r}; "
            f"known agents are {', '.join(sorted(known))}"
        )
        self.name = name
