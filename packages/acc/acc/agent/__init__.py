"""Coding-agent adapters, reached through one factory.

Callers name the agent they want and get something that satisfies
`acc.agent.base.BaseAgent`; the adapter classes themselves are an implementation
detail and are not exported.
"""

from acc.agent import claude_code
from acc.agent.base import BaseAgent

_ADAPTERS: dict[str, type[BaseAgent]] = {
    "claude-code": claude_code.ClaudeCode,
}


def Agent(name: str, executable: str | None = None) -> BaseAgent:  # noqa: N802
    """Builds the agent registered under `name`.

    Named like a class rather than a function (N802) because that is what it is
    to a caller: `Agent("claude-code")` is the only way an agent is ever
    constructed here, and which class backs a name may change.

    Every adapter is built the same way, so the two arguments here are the two
    arguments for all of them: which agent, and where its binary sits. Anything
    that varies between runs — prompt, repository, model — is an argument to
    `run` instead.

    Args:
        name: Registry key of the agent, such as `"claude-code"`.
        executable: Path to the binary, for machines where the agent sits off
            PATH. `None` looks up the adapter's default name on PATH.

    Returns:
        A ready-to-use agent. Nothing has been started yet — work begins at the
        first `run` call.

    Raises:
        UnknownAgentError: No agent is registered under `name`.
        AgentNotInstalledError: The agent's binary was not found.
    """
    # Imported here, not at the top: the error type lives with the pipeline,
    # whose package imports this one to build agents. At call time both
    # packages are fully initialized and the cycle has no hold.
    from acc.pipeline.errors import UnknownAgentError

    if name not in _ADAPTERS:
        raise UnknownAgentError(name, _ADAPTERS)
    return _ADAPTERS[name](executable)
