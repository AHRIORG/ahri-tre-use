#!/bin/bash
# Exercise both platforms' shared gate without network, daemon or real bootstrap.
set -euo pipefail
cd "$(dirname "$0")/.."
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
export work CLIENT_CONFIG="$work/client.toml" PATH="$work:$PATH"
touch "$CLIENT_CONFIG"
cat >"$work/ahri-tre" <<'MOCK'
#!/bin/bash
set -eu
[[ $# == 9 && $1 == --config && $2 == "$CLIENT_CONFIG" && $3 == --non-interactive &&
   $4 == --session && $5 == test && $8 == --format && $9 == json ]] || exit 2
echo "$6 $7" >>"$work/events"
case "$6 $7" in
  'session status')
    jq -cn --arg state "$state" '{ok:true,data:{session:{availability:$state,
      session:{deployment_id:"site"},datastore_key:"store",datastore_id:"id"}}}'
    [[ $scenario != extra ]] || echo '{"ok":false}' ;;
  'datastore ping')
    if [[ $scenario == false ]]; then echo '{"ok":false}'; else echo '{"ok":true}'; fi
    [[ $scenario != nonzero ]] || exit 1 ;;
  'study list') echo '{"ok":true,"data":"PRIVATE"}'; [[ $scenario != list ]] || exit 1 ;;
  *) exit 2 ;;
esac
MOCK
chmod +x "$work/ahri-tre"
check() {
  export scenario=$1 state=$2
  : >"$work/events"
  rc=0
  ./scripts/check-session.sh test "$3" "$4" "$5" >"$work/out" 2>&1 || rc=$?
  if [[ $scenario == success ]]; then [[ $rc == 0 ]]; else [[ $rc != 0 ]]; fi
  [[ $(cat "$work/events") == "$6" ]]
  if grep -q PRIVATE "$work/out"; then exit 1; fi
}
status='session status'
ping="$status"$'\ndatastore ping'
list="$ping"$'\nstudy list'
check success live site store id "$list"
check offline closed site store id "$status"
check deployment live wrong store id "$status"
check key live site wrong id "$status"
check uuid live site store wrong "$status"
check extra live site store id "$status"
check false live site store id "$ping"
check nonzero live site store id "$ping"
check list live site store id "$list"
# The discovery workflow needs the exact Session and login IDs, not just a Deployment.
export scenario=success state=live
: >"$work/events"
if ./scripts/check-session.sh --list-studies test site store id >"$work/out" 2>&1; then exit 1; fi
[[ $(cat "$work/events") == "$status" ]]
echo 'Session gate: simulated identity, output suppression and failure checks passed.'
