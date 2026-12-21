#!/bin/bash
# Run inside isolated-client or through the serialized Apple Silicon adapter.
set -euo pipefail
# Only the native sign-in prompt goes to the qualification terminal.
serialized=false
mode=manual
studies=''
progress() { if [[ $mode == manual ]]; then echo "$1"; fi; }
exec 3>&2
if [[ ${1:-} == --qualify || ${1:-} == --list-studies ]]; then
  mode=$1
  [[ $# == 5 ]] || exit 2
  [[ -t 0 && -t 2 ]] || exit 2
  shift
  exec 2>/dev/null
  if [[ $(uname -sm) == "Darwin arm64" ]]; then serialized=true; fi
fi
[[ ( ${TRE_ISOLATED:-} == 1 || $serialized == true ) && $# -ge 4 && $(( ($# - 1) % 3 )) == 0 ]] || {
  echo 'Use isolated-client scripts/check-datastores.sh DEPLOYMENT_ID PROFILE STORE STORE_ID [...]' >&2
  exit 2
}
deployment=$1
shift
tre="$(dirname "$0")/tre"
call() {
  "$tre" "$@" --format json | jq -ces 'select(length == 1 and .[0].ok == true) | .[0].data'
}
source "$(dirname "$0")/lib/client-idle.sh"
client_idle "$tre" || exit 2
session=''
started=false
cleanup() {
  local rc=$?
  trap - EXIT
  set +e
  if [[ -n $session ]]; then
    call session close "$session" >/dev/null || { echo 'Session cleanup failed.' >&2; rc=1; }
  fi
  call auth logout >/dev/null || { echo 'Logout failed; confirm revocation.' >&2; rc=1; }
  if [[ $started == true ]]; then
    call daemon stop >/dev/null || { echo 'Daemon shutdown failed.' >&2; rc=1; }
  fi
  client_idle "$tre" || { echo 'Confirm credential and daemon cleanup.' >&2; rc=1; }
  if [[ $rc == 0 && $mode == --list-studies ]]; then
    printf '%s\n' "$studies" || exit 1
  fi
  exit "$rc"
}
progress 'Complete the native login in the trusted browser. Keep the authorization URL private.'
call auth login >/dev/null 2>&3
trap cleanup EXIT
trap 'exit 130' INT TERM HUP
call auth status >/dev/null
call daemon start | jq -e '.action == "started"' >/dev/null
started=true
call daemon status | jq -e '.running == true' >/dev/null
profiles=$(call execution-profile list)
while (( $# )); do
  profile=$1 store=$2 expected=$3
  shift 3
  progress "Checking $store with profile $profile"
  jq -e --arg profile "$profile" 'any(.execution_profiles[]; .identifier == $profile)' \
    <<<"$profiles" >/dev/null || { echo 'Expected profile not published.' >&2; exit 1; }
  name="check-$RANDOM-$RANDOM"
  call session open "$name" --execution-profile "$profile" >/dev/null
  session=$name
  gate="$(dirname "$0")/check-session.sh"
  if [[ $mode == --list-studies ]]; then
    studies=$("$gate" --list-studies "$session" "$deployment" "$store" "$expected")
  else
    "$gate" "$session" "$deployment" "$store" "$expected"
  fi
  call session close "$session" >/dev/null
  session=''
  progress "$store: Session verified, ping and Study list succeeded; Session closed."
done
