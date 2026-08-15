"""Command-line entry point for acc."""

import asyncio

from acc import pipeline


def main() -> None:
    """Runs the compilation pipeline to completion.

    Stays synchronous because this is what `console_scripts` calls; the event
    loop starts and ends here, so the pipeline never has to know whether one
    was already running.
    """
    asyncio.run(pipeline.main())


if __name__ == "__main__":
    main()
