"""The command line entry point: run a compilation, report how it went.

The real implementation, shared by the `acc` console script and by
`python -m acc`. It does not live in `__main__.py` because that module is
executed a second time under the name `__main__`, which would give anything
defined there two identities.
"""

import asyncio
import signal
import sys
import traceback
import types

from acc import options, pipeline
from acc.errors import EXIT_FAILURE, EXIT_INTERNAL_ERROR, EXIT_SUCCESS, AccError


def _report_bug(
    exception_type: type[BaseException],
    exception: BaseException,
    traceback_object: types.TracebackType | None,
) -> None:
    """Reports a bug in acc and exits with EXIT_INTERNAL_ERROR.

    Installed as `sys.excepthook`, the counterpart of LLVM's fatal error
    handler: it reports what nothing caught, and it does not catch. The
    `sys.exit` is load-bearing — the interpreter answers an uncaught exception
    with 1, and 1 means the compilation ran and did not pass.

    Args:
        exception_type: Class of the exception that went uncaught.
        exception: The exception itself.
        traceback_object: Where it came from. The whole point of this hook.
    """
    traceback.print_exception(exception_type, exception, traceback_object)
    print("acc: error: this is a bug in acc, please report it", file=sys.stderr)
    sys.exit(EXIT_INTERNAL_ERROR)


def main() -> int:
    """Runs the compilation pipeline and reports how it went.

    Translates the two kinds of endings into exit codes: the pipeline's
    conclusion into EXIT_SUCCESS or EXIT_FAILURE, and a failure into the code
    the error class carries. It neither classifies nor phrases anything — the
    type decides the code, the error renders the message.

    Returns:
        `EXIT_SUCCESS` or `EXIT_FAILURE` for a compilation that ran, or the
        `exit_code` of the `AccError` that stopped it.
    """
    sys.excepthook = _report_bug
    try:
        # Inside the try: a bad command line is an anticipated failure like any
        # other, and reports through the same channel.
        passed = asyncio.run(pipeline.main(options.parse()))
    except AccError as error:
        print(f"acc: error: {error}", file=sys.stderr)
        return error.exit_code
    except KeyboardInterrupt:
        # As LLVM's SignalHandler does: restore the default disposition and
        # send the signal again, so the process really dies of SIGINT. A
        # returned code would tell the shell something else happened.
        signal.signal(signal.SIGINT, signal.SIG_DFL)
        signal.raise_signal(signal.SIGINT)
        raise  # Unreachable; the line above does not return.
    return EXIT_SUCCESS if passed else EXIT_FAILURE
