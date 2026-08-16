"""The vocabulary acc uses to say a failure was foreseen.

Only the base class lives here. What can go wrong is a matter for whichever
layer knows about it, so each defines its own errors on top of this one; the
entry point needs no more than this to tell an anticipated failure from a bug.
"""


class AccError(Exception):
    """A failure acc anticipated. Carries a message meant for a human."""
