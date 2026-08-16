"""Tests for acc.main: endings translated into exit codes.

The in-process tests rig `pipeline.main` and call `main()` directly. The two
endings that kill the interpreter — a bug reaching the excepthook, Ctrl-C
re-raised as a signal — run fixture scripts in a subprocess, because their
whole point is how the process dies.
"""

import pathlib
import signal
import subprocess
import sys

import pytest

import acc.pipeline
from acc.errors import EXIT_FAILURE, EXIT_INTERNAL_ERROR, EXIT_SUCCESS
from acc.main import main
from acc.options import Options
from acc.pipeline.errors import UnknownAgentError


@pytest.fixture(autouse=True)
def bare_command_line(monkeypatch: pytest.MonkeyPatch) -> None:
    """Hides pytest's own argv from the parser main() runs.

    Args:
        monkeypatch: Replaces `sys.argv` for the duration of the test.
    """
    monkeypatch.setattr(sys, "argv", ["acc"])


@pytest.fixture(autouse=True)
def keep_excepthook(monkeypatch: pytest.MonkeyPatch) -> None:
    """Restores sys.excepthook after main() has installed its own.

    Args:
        monkeypatch: Registers the original hook for restoration.
    """
    monkeypatch.setattr(sys, "excepthook", sys.excepthook)


def _rig_conclusion(monkeypatch: pytest.MonkeyPatch, conclusion: bool) -> None:
    """Replaces the pipeline with one that reaches a fixed conclusion.

    Args:
        monkeypatch: Used to replace `pipeline.main`.
        conclusion: What the rigged pipeline concludes.
    """

    async def concluded(options: Options) -> bool:
        """Stands in for the pipeline.

        Args:
            options: Ignored.

        Returns:
            The rigged conclusion.
        """
        return conclusion

    monkeypatch.setattr(acc.pipeline, "main", concluded)


def test_passing_compilation_exits_success(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A compilation that passes answers EXIT_SUCCESS.

    Args:
        monkeypatch: Used to rig the pipeline's conclusion.
    """
    _rig_conclusion(monkeypatch, True)
    assert main() == EXIT_SUCCESS


def test_failed_compilation_exits_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A compilation that ran and did not pass answers EXIT_FAILURE.

    Args:
        monkeypatch: Used to rig the pipeline's conclusion.
    """
    _rig_conclusion(monkeypatch, False)
    assert main() == EXIT_FAILURE


def test_acc_error_exits_with_its_class_code(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """An AccError answers with the code its class carries, in one line.

    Args:
        monkeypatch: Used to rig the pipeline to fail.
        capsys: Captures the diagnostic line.
    """

    async def failing(options: Options) -> bool:
        """Stands in for a pipeline that cannot go on.

        Args:
            options: Ignored.
        """
        raise UnknownAgentError("codex", ["claude-code"])

    monkeypatch.setattr(acc.pipeline, "main", failing)
    assert main() == 78
    standard_error = capsys.readouterr().err
    assert standard_error == (
        "acc: error: unknown agent 'codex'; known agents are claude-code\n"
    )


def _run_fixture_script(name: str) -> subprocess.CompletedProcess[str]:
    """Runs one of the entry-point fixture scripts in a subprocess.

    Args:
        name: File name of the script under tests/fixtures.

    Returns:
        The finished process, with its output captured.
    """
    script = pathlib.Path(__file__).parent / "fixtures" / name
    return subprocess.run(
        [sys.executable, str(script)],
        capture_output=True,
        text=True,
        check=False,
    )


def test_bug_exits_internal_error_with_traceback() -> None:
    """A bug prints its traceback, asks for a report, and exits 70."""
    completed = _run_fixture_script("main_with_bug.py")
    assert completed.returncode == EXIT_INTERNAL_ERROR
    assert "Traceback" in completed.stderr
    assert "planted bug" in completed.stderr
    assert "this is a bug in acc, please report it" in completed.stderr


def test_interrupt_dies_of_sigint() -> None:
    """Ctrl-C ends the process by signal, not by a returned code."""
    completed = _run_fixture_script("main_with_interrupt.py")
    assert completed.returncode == -signal.SIGINT
