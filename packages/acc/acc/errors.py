"""The failures acc anticipates, and the codes it answers with.

acc tells three kinds of endings apart. A compilation that ran to its
conclusion exits with `EXIT_SUCCESS` or `EXIT_FAILURE` — not passing is a
result, never an exception. A failure that stops acc from going on is an
`AccError`; the exit code lives on the error class, one class per code. A bug
in acc is neither: nothing catches it, and the process reports it with
`EXIT_INTERNAL_ERROR`.

The numbers above 63 are BSD's sysexits.h, which clang borrows as well. The
class names follow its macro names, except where a Python builtin already owns
the name: `SystemError` and `IOError` exist, so 71 and 74 deviate.
"""

from typing import ClassVar

EXIT_SUCCESS = 0
"""The compilation passed. Named as C's stdlib.h names it."""

EXIT_FAILURE = 1
"""The compilation ran and did not pass.

Named as C's stdlib.h names it, but narrower: here it means only that the
compilation did not pass. When acc itself cannot go on, it answers with one of
the specific codes, 64 through 78.

C leaves the value of EXIT_FAILURE to the implementation; 1 is written here
because gcc, clang, ruff and pytest all answer failed work with 1.
"""

EXIT_INTERNAL_ERROR = 70
"""acc's own code is wrong.

Not bad input, not a missing tool: something that had to hold did not, such as
a finished subprocess with no exit status. Seeing this code means debugging
acc. EX_SOFTWARE in sysexits.h, and the number clang's driver tests for when
deciding to ask for a crash report.
"""


class AccError(Exception):
    """A failure acc anticipated: this layer cannot go on.

    Subclasses render their message from structured arguments in `__init__`;
    a raise site hands over data, never prose. The message reads as clang's
    diagnostics do — what happened, a semicolon, what to do about it.
    """

    exit_code: ClassVar[int]

    def __init_subclass__(cls, **kwargs: object) -> None:
        """Rejects an error type that names no exit code.

        Args:
            kwargs: Passed through to the base implementation.

        Raises:
            TypeError: The subclass declares no `exit_code`, which would
                otherwise only surface the first time that failure path is
                walked.
        """
        super().__init_subclass__(**kwargs)
        if not hasattr(cls, "exit_code"):
            raise TypeError(f"{cls.__name__} declares no exit_code")


class UsageError(AccError):
    """The command line made no sense. EX_USAGE."""

    exit_code = 64


class DataError(AccError):
    """Input was found but could not be understood. EX_DATAERR."""

    exit_code = 65


class NoInputError(AccError):
    """A file acc was told to read is not there. EX_NOINPUT."""

    exit_code = 66


class SystemFailureError(AccError):
    """The system refused to do something, such as spawn a process. EX_OSERR."""

    exit_code = 71


class OSFileError(AccError):
    """Something acc needs in order to run is not installed. EX_OSFILE."""

    exit_code = 72


class CantCreateError(AccError):
    """An output could not be created. EX_CANTCREAT."""

    exit_code = 73


class IOFailureError(AccError):
    """Reading or writing failed part way through. EX_IOERR."""

    exit_code = 74


class NoPermError(AccError):
    """Permission was denied. EX_NOPERM."""

    exit_code = 77


class ConfigError(AccError):
    """acc is configured in a way it cannot act on. EX_CONFIG."""

    exit_code = 78
