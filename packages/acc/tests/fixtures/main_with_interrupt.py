"""Runs acc's entry point with a pipeline interrupted by Ctrl-C.

Driven by tests as a subprocess: the entry point re-raises SIGINT with the
default disposition restored, which kills the interpreter, so the death by
signal can only be observed from outside.
"""

import sys

import acc.pipeline
from acc.main import main
from acc.options import Options


async def interrupted(options: Options) -> bool:
    """Stands in for the pipeline; acts as if the user pressed Ctrl-C.

    Args:
        options: Ignored.
    """
    raise KeyboardInterrupt


acc.pipeline.main = interrupted
sys.exit(main())
