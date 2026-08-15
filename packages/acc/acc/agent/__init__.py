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


def Agent(name: str) -> BaseAgent:  # noqa: N802
    """Builds the agent registered under `name`.

    Named like a class rather than a function (N802) because that is what it is
    to a caller: `Agent("claude-code")` is the only way an agent is ever
    constructed here, and which class backs a name may change.

    Every adapter is built the same way — no arguments. Anything that varies
    between agents varies per run, and is an argument to `run`; anything that
    varies between machines, such as where a binary sits, is the environment's
    business, not the caller's.

    Args:
        name: Registry key of the agent, such as `"claude-code"`.

    Returns:
        A ready-to-use agent. Nothing has been started yet — work begins at the
        first `run` call.

    Raises:
        KeyError: No agent is registered under `name`.
    """
    try:
        adapter = _ADAPTERS[name]
    except KeyError:
        known = ", ".join(sorted(_ADAPTERS))
        raise KeyError(
            f"unknown agent {name!r}; known agents: {known}"
        ) from None
    return adapter()
