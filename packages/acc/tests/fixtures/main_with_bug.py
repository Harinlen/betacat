"""Runs acc's entry point with a pipeline that has a planted bug.

Driven by tests as a subprocess: the excepthook ends the interpreter, so its
exit status and stderr can only be observed from outside.
"""

import sys

import acc.pipeline
from acc.main import main
from acc.options import Options


async def buggy(options: Options) -> bool:
    """Stands in for the pipeline and violates an invariant.

    Args:
        options: Ignored.
    """
    raise RuntimeError("planted bug")


acc.pipeline.main = buggy
sys.exit(main())
