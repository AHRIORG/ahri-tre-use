#!/bin/bash
# Read only through a caller-owned Session. Never start or stop a Client here.
set -euo pipefail
list=false
if [[ ${1:-} == --list-studies ]]; then list=true; shift; fi
[[ $# == 4 && -n $1 && -n $2 && -n $3 && -n $4 ]] || {
  echo 'Usage: check-session.sh [--list-studies] SESSION DEPLOYMENT_ID DATASTORE_KEY DATASTORE_ID' >&2
  exit 2
}
tre="$(dirname "$0")/tre"
read_json() {
  "$tre" --non-interactive --session "$1" "$2" "$3" --format json |
    jq -ces 'select(length == 1 and .[0].ok == true) | .[0]'
}
verified=$(read_json "$1" session status | jq -ce --arg dep "$2" --arg key "$3" --arg id "$4" '
  .data.session | select(.availability == "live" and .session.deployment_id == $dep
    and .datastore_key == $key and .datastore_id == $id) | .session') || {
  echo 'Session unavailable or identity mismatch. Stopping before catalogue access.' >&2
  exit 1
}
if [[ $list == true ]]; then
  jq -e 'all(.session_id, .runtime_login_id; type == "string" and
    test("^[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}\\z"))' >/dev/null <<<"$verified" || {
    echo 'Incomplete Session reference. Stopping before catalogue access.' >&2
    exit 1
  }
fi
read_json "$1" datastore ping >/dev/null
if [[ $list == false ]]; then
  read_json "$1" study list >/dev/null
  exit 0
fi
# Compare the returned Session reference without putting login IDs in argv.
{
  printf '%s\n' "$verified"
  read_json "$1" study list
} | jq -ces --arg key "$3" --arg id "$4" '
  .[0] as $ref | select(length == 2) | .[1].data
  | select(.session.session == $ref and .session.availability == "live" and
      .session.datastore_key == $key and .session.datastore_id == $id)
  | .studies | select(type == "array")
  | select(all(.[]; .study |
      .study.kind == "study" and .study.datastore_id == $id and
      (.study.id | type == "string" and test("^[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}\\z")) and
      (.name | type == "string" and length > 0 and (test("[[:cntrl:]]") | not))))
  | map(.study | {name, id:.study.id})'
