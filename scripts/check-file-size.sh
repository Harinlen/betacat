#!/bin/bash
# Pre-commit hook: reject Python source files exceeding the line limit.
# Tests are excluded via the pre-commit config.
#
# Legacy files that predate this rule are listed below. They should be
# refactored over time — do NOT add new entries to this list.
MAX=400

LEGACY_ALLOWLIST=()

is_legacy() {
  local file="$1"
  for legacy in "${LEGACY_ALLOWLIST[@]}"; do
    # Glob match: file path ends with the legacy entry
    if [[ "$file" == *"$legacy" ]]; then
      return 0
    fi
  done
  return 1
}

fail=0
for f in "$@"; do
  lines=$(wc -l < "$f")
  if [ "$lines" -gt "$MAX" ] && ! is_legacy "$f"; then
    echo "ERROR: $f has $lines lines (max $MAX)"
    fail=1
  fi
done
exit $fail
