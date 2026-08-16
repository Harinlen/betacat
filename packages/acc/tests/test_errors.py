"""Tests for acc.errors: the code-per-class contract and its enforcement."""

import pytest

from acc import errors
from acc.errors import (
    EXIT_FAILURE,
    EXIT_INTERNAL_ERROR,
    EXIT_SUCCESS,
    AccError,
    CantCreateError,
    ConfigError,
    DataError,
    IOFailureError,
    NoInputError,
    NoPermError,
    OSFileError,
    SystemFailureError,
    UsageError,
)

EXPECTED_CODES = {
    UsageError: 64,
    DataError: 65,
    NoInputError: 66,
    SystemFailureError: 71,
    OSFileError: 72,
    CantCreateError: 73,
    IOFailureError: 74,
    NoPermError: 77,
    ConfigError: 78,
}
"""Every intermediate error class and the sysexits.h value it must carry."""


def test_exit_constants_match_convention() -> None:
    """The three codes without error classes carry their conventional values."""
    assert EXIT_SUCCESS == 0
    assert EXIT_FAILURE == 1
    assert EXIT_INTERNAL_ERROR == 70


@pytest.mark.parametrize(
    ("error_class", "expected_code"),
    EXPECTED_CODES.items(),
    ids=[error_class.__name__ for error_class in EXPECTED_CODES],
)
def test_intermediate_class_carries_sysexits_code(
    error_class: type[AccError], expected_code: int
) -> None:
    """Each intermediate class declares exactly its sysexits.h value.

    Args:
        error_class: The intermediate class under test.
        expected_code: The sysexits.h value it must declare.
    """
    assert issubclass(error_class, AccError)
    assert error_class.exit_code == expected_code


def test_no_reserved_sysexits_codes_declared() -> None:
    """Codes acc has no use for are not declared at all.

    sysexits.h reserves 67, 68, 69, 75 and 76 for situations acc is never in
    (unknown user, unknown host, ...); declaring them would promise answers
    acc never gives.
    """
    declared = {
        attribute.exit_code
        for attribute in vars(errors).values()
        if isinstance(attribute, type)
        and issubclass(attribute, AccError)
        and attribute is not AccError
    }
    assert declared == set(EXPECTED_CODES.values())


def test_subclass_without_exit_code_is_rejected() -> None:
    """Leaving out `exit_code` fails at class creation, not at raise time."""
    with pytest.raises(TypeError, match="declares no exit_code"):

        class IncompleteError(AccError):
            """An error type that forgets to say what it exits with."""


def test_leaf_inherits_code_from_intermediate() -> None:
    """A leaf declares no code of its own and gets its parent's."""

    class LeafError(NoInputError):
        """A concrete missing-input failure for this test only."""

    assert LeafError.exit_code == 66
