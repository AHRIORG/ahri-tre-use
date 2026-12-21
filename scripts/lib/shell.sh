#!/bin/bash
# Start an interactive Client shell, never a login shell.
set -euo pipefail
scripts=$(cd "$(dirname "$0")/.." && pwd)
source "$scripts/lib/client-idle.sh"
if ! client_idle "$scripts/tre"; then
  echo 'Client not idle or status unavailable. Resolve existing login or daemon with its owner.' >&2
  exit 1
fi
umask 077
export TRE_DEPLOYMENT=$1
unset PROMPT_COMMAND BASH_ENV ENV
export HISTFILE=/dev/null INPUTRC=/dev/null
echo 'Use ahri-tre here. Close your Sessions, log out and stop your daemon before exit.' >&2
export TRE_SCRIPTS="$scripts"
rc=0
/bin/bash --noprofile --rcfile "$scripts/lib/shell.rc" -i || rc=$?
if ! client_idle "$scripts/tre"; then
  echo 'Client cleanup not confirmed. Check the login and daemon with the operator.' >&2
  exit 1
fi
exit "$rc"
