#!/bin/sh
# A stand-in for any agent CLI. It echoes its argv and stdin back on stdout,
# so a test can see exactly what the adapter sent, and it obeys two
# environment variables so a test can stage a failure:
#   FAKE_AGENT_EXIT    exit status to finish with (default 0)
#   FAKE_AGENT_STDERR  a line to print on stderr before exiting
input=$(cat)
printf 'argv:%s stdin:%s\n' "$*" "$input"
if [ -n "$FAKE_AGENT_STDERR" ]; then
    printf '%s\n' "$FAKE_AGENT_STDERR" >&2
fi
exit "${FAKE_AGENT_EXIT:-0}"
