#!/bin/bash
# Run one trusted command with the selected Client. Never parse a command string.
set -euo pipefail
export TRE_DEPLOYMENT=$1
shift
scripts=$(cd "$(dirname "$0")/.." && pwd)
source "$scripts/lib/client-idle.sh"
if ! client_idle "$scripts/tre" </dev/null; then
  echo "Client not idle or status unavailable. Check with its owner." >&2
  exit 1
fi
umask 077
rc=0
(
  export PATH="$scripts/lib/bound-bin:$PATH"
  exec -- "$@"
) || rc=$?
if ! client_idle "$scripts/tre" </dev/null; then
  echo 'Client cleanup not confirmed. Check the login and daemon with the operator.' >&2
  if [[ $rc == 0 ]]; then rc=1; fi
fi
exit "$rc"
