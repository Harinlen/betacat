"""The command line entry point: run a compilation, report how it went.

The real implementation, shared by the `acc` console script and by
`python -m acc`. It does not live in `__main__.py` because that module is
executed a second time under the name `__main__`, which would give anything
defined there two identities.
"""

import asyncio
import enum
import sys
import traceback

from acc import pipeline
from acc.errors import AccError
from acc.pipeline.errors import AgentFailedError


class ExitCode(enum.IntEnum):
    """What the process tells its caller.

    Split the way ruff splits it: a compilation that ran and reached a bad
    conclusion is not the same as acc failing to run one. A script can retry
    the first and must not retry the second.
    """

    OK = 0
    """The compilation finished."""

    FAILED = 1
    """It ran, but an agent could not finish the work."""

    ERROR = 2
    """acc itself could not proceed: no agent binary, bad setup, interrupted."""


def main() -> ExitCode:
    """Runs the compilation pipeline and reports how it went.

    Returns a code rather than calling `sys.exit`, so the whole entry point
    stays testable and nothing deep in the program can end the process.
    Exceptions stop here too: a caller wants one line saying what broke, not
    our call stack.

    Returns:
        `OK` on success, `FAILED` if an agent gave up, `ERROR` if acc could
        not run the compilation at all.
    """
    try:
        asyncio.run(pipeline.main())
    except AgentFailedError as error:
        print(f"acc: {error}", file=sys.stderr)
        return ExitCode.FAILED
    except (AccError, OSError, ValueError) as error:
        print(f"acc: {error}", file=sys.stderr)
        return ExitCode.ERROR
    except KeyboardInterrupt:
        print("acc: interrupted", file=sys.stderr)
        return ExitCode.ERROR
    except Exception:
        # Not a foreseen outcome, so the traceback is the point: someone has
        # to fix acc. It still exits as ERROR, never as a failed compilation.
        traceback.print_exc()
        print("acc: internal error, see the traceback above", file=sys.stderr)
        return ExitCode.ERROR
    return ExitCode.OK
