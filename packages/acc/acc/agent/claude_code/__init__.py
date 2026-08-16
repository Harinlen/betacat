"""Adapter driving the Claude Code CLI as a one-shot coding agent."""

import asyncio
import pathlib
from typing import ClassVar

from acc.agent.base import AgentResult, BaseAgent
from acc.agent.errors import AgentSpawnError


class ClaudeCode(BaseAgent):
    """Runs Claude Code through its command line interface.

    Each `run` call spawns a fresh `claude --print` process; no session state is
    carried between calls. The prompt travels on stdin rather than argv, so it
    is not limited by the argument size and needs no shell quoting.
    """

    DEFAULT_EXECUTABLE: ClassVar[str] = "claude"

    INSTALL_REMEDY: ClassVar[str] = (
        "install it with 'npm i -g @anthropic-ai/claude-code', "
        "or pass its path as executable="
    )

    async def run(
        self,
        prompt: str,
        working_directory: pathlib.Path,
        model: str | None = None,
    ) -> AgentResult:
        """Runs the agent once on `prompt` and waits for it to finish.

        Args:
            prompt: The instruction handed to the agent, already fully
                rendered; the adapter does no templating of its own.
            working_directory: Directory the process is spawned in, which is
                also the repository it may edit.
            model: Alias or identifier passed to `--model`. `None` leaves the
                choice to the CLI's own configuration.

        Returns:
            The CLI's exit status, its stdout as the answer, and its stderr as
            diagnostics. A non-zero status is reported, not raised.

        Raises:
            AgentSpawnError: The binary could not be started.
        """
        command = [str(self._executable), "--print", "--output-format", "text"]
        if model is not None:
            command += ["--model", model]

        try:
            process = await asyncio.create_subprocess_exec(
                *command,
                stdin=asyncio.subprocess.PIPE,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=working_directory,
            )
        except OSError as error:
            # The one call with a real race: the binary was checked at
            # construction time and may be gone or unrunnable by now.
            raise AgentSpawnError(self._executable, error) from error

        stdout, stderr = await process.communicate(prompt.encode())
        # The process has already exited when communicate() returns, so this
        # wait() comes back immediately — it is the typed way to read the exit
        # status, `int` rather than `returncode`'s `int | None`.
        exit_code = await process.wait()
        return AgentResult(
            exit_code=exit_code,
            output=stdout.decode(errors="replace").rstrip("\n"),
            diagnostics=stderr.decode(errors="replace").rstrip("\n"),
        )
