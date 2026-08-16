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
            f"check the path, or write one with the compose-plan skill"
        )
        self.specification = specification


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
