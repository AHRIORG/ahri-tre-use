#!/bin/bash
# Read the installed single-host Server console, not a workstation target profile.
set -euo pipefail
usage() {
  echo 'Usage: server-status.sh [--check-ssh | --batch | --json] [--expect-release TAG] USER@HOST PREFIX DEPLOYMENT_UUID' >&2
  exit 2
}
mode=interactive
case ${1:-} in
  --check-ssh) mode=check; shift ;;
  --batch) mode=batch; shift ;;
  --json) mode=json; shift ;;
esac
expected=''
if [[ ${1:-} == --expect-release ]]; then
  [[ ${2:-} =~ ^v[0-9]+[.][0-9]+[.][0-9]+([-+][A-Za-z0-9.+-]+)?$ ]] || usage
  expected=$2
  shift 2
fi
[[ $# == 3 ]] || usage
destination=$1 prefix=$2 deployment=$3
[[ $destination =~ ^[A-Za-z0-9_][A-Za-z0-9_.-]*@[A-Za-z0-9][A-Za-z0-9_.-]*$ ]] || usage
[[ $prefix =~ ^(/[A-Za-z0-9_][A-Za-z0-9_.-]*)+$ ]] || usage
[[ $deployment =~ ^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$ ]] || usage
ssh_opts=(-o BatchMode=yes -o StrictHostKeyChecking=yes -o UpdateHostKeys=no
          -o ConnectTimeout=10 -o ForwardAgent=no -o ClearAllForwardings=yes
          -o ControlPath=none -o ForwardX11=no)
if [[ -n ${TRE_SSH_HOSTNAME:-} ]]; then
  [[ $TRE_SSH_HOSTNAME =~ ^[A-Za-z0-9][A-Za-z0-9_.-]*$ ]] || usage
  ssh_opts+=(-o "HostName=$TRE_SSH_HOSTNAME")
fi
if [[ $mode == check ]]; then
  ssh "${ssh_opts[@]}" -T "$destination" 'command -v bash >/dev/null && command -v sudo >/dev/null && jq -en true >/dev/null'
  echo 'SSH and remote prerequisites verified. No console or Deployment check performed.'
  exit 0
fi
if [[ $mode == interactive ]]; then
  [[ -t 0 && -t 1 ]] || { echo 'Use a private terminal for remote sudo, or choose --batch.' >&2; exit 2; }
  ssh_opts+=(-t)
else
  ssh_opts+=(-T)
fi
# Leave authentication and the full status document on the Server. Check the
# helper exit code before filtering: an unsuccessful command may still emit JSON.
remote=$(cat <<'REMOTE'
set -eu
prefix=$1 deployment=$2 mode=$3 expected=$4
if [[ $mode != interactive ]]; then set -- -n; else set --; fi
report=$(sudo "$@" -- "$prefix/.ahri-tre-admin/helper/ahri-tre-admin" console status)
printf '%s\n' "$report" | jq -ers --arg expected "$expected" --arg mode "$mode" --arg prefix "$prefix" --arg dep "$deployment" '
  if length != 1 then error("Expected one console report") else .[0] end |
  if .schema_version != "ahri-tre.server-console-status.v1" or
     .observation != "installed-owner" or .layout != "durable-single-host" or
     .role != "application" or .prefix != $prefix or .deployment_id != $dep
  then error("Console identity or ownership mismatch; stop")
  elif (has("active_job") | not) or (.installed_release.tag | type) != "string" or
       (.installed_release.tag | test("^v[0-9]+[.][0-9]+[.][0-9]+([-+][A-Za-z0-9.+-]+)?$") | not)
  then error("Incomplete or unsupported console report")
  elif $expected != "" and .installed_release.tag != $expected
  then error("Unexpected installed release; stop")
  elif $mode == "json" then
    {release:.installed_release.tag,role,observation,active_job:(.active_job != null),
     acceptance_history:(if .acceptance_collection == "collected" then "collected" else "not_confirmed" end)}
  else "Deployment \($dep); role application; release \(.installed_release.tag)",
       "Observation: installed-owner",
       (if .active_job == null then "Active job: none" else "Active job: present; review the original job" end),
       (if .acceptance_collection == "collected" then "Acceptance history: collected" else "Acceptance history: not confirmed" end)
  end'
REMOTE
)
# OpenSSH passes a single command through the remote login shell.
command=$(jq -nr --arg script "$remote" --arg prefix "$prefix" --arg id "$deployment" --arg mode "$mode" --arg expected "$expected" \
  '["bash", "-c", $script, "server-status", $prefix, $id, $mode, $expected] | @sh')
exec ssh "${ssh_opts[@]}" "$destination" "$command"
