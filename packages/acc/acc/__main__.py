"""Lets `python -m acc` reach the same entry point as the `acc` script."""

import sys

from acc.main import main

if __name__ == "__main__":
    sys.exit(main())
