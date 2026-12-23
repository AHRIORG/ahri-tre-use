#!/bin/bash
# No network, live Client, credentials or Deployment required.
set -euo pipefail
if [[ $(uname -s) != Linux ]]; then
  echo 'SKIP: isolated Client tests require Linux namespaces and bubblewrap.'
  exit 0
fi
cd "$(dirname "$0")/.."
export CLIENT_ROOT=$(mktemp -d)
trap 'rm -rf -- "$CLIENT_ROOT"' EXIT
export CLIENT_CONFIG="$CLIENT_ROOT/client.toml"
touch "$CLIENT_CONFIG"
mkdir "$CLIENT_ROOT/bin"
ln -s /bin/true "$CLIENT_ROOT/bin/ahri-tred"
cat > "$CLIENT_ROOT/bin/ahri-tre" <<'MOCK'
#!/bin/bash
set -eu
[[ ! -e /run/ahri-tre/client/credential && $(stat -c %a /run/ahri-tre/client) == 700 ]]
case " $* " in
  *' daemon start '*) touch /tmp/started; echo '{"ok":true,"data":{"action":"started"}}'; exit ;;
  *' daemon status '*)
    running=false
    if [[ -e /tmp/started ]]; then running=true; fi
    jq -cn --argjson running "$running" '{ok:true,data:{running:$running,status:(if $running then "running" else "stopped" end)}}'; exit ;;
  *' execution-profile list '*)
    echo '{"ok":true,"data":{"execution_profiles":[{"identifier":"research"},{"identifier":"surveillance"}]}}'; exit ;;
  *' session open '*) echo "${@: -3:1}" >/tmp/profile ;;
  *' session status '*)
    jq -cn --arg s "$(cat /tmp/profile)" '{ok:true,data:{session:{availability:"live",
      datastore_key:$s,datastore_id:$s,session:{deployment_id:"site"}}}}'; exit ;;
  *' study list '*) echo "read $(cat /tmp/profile)" >&2 ;;
  *' session close '*) echo closed >&2 ;;
  *' auth logout '*) echo logout >&2 ;;
  *' daemon stop '*) rm /tmp/started; echo stopped >&2 ;;
  *' auth login '*|*' auth status '*|*' datastore ping '*) ;;
  *) exit 2 ;;
esac
echo '{"ok":true,"data":{}}'
MOCK
chmod +x "$CLIENT_ROOT/bin/ahri-tre"
check() {
  ./scripts/isolated-client scripts/check-datastores.sh site research research "$1" \
    surveillance surveillance surveillance 2>"$CLIENT_ROOT/events"
}
check research
diff -u <(printf '%s\n' 'read research' closed 'read surveillance' closed logout stopped) "$CLIENT_ROOT/events"
if check wrong-id; then exit 1; fi
grep -q 'identity mismatch' "$CLIENT_ROOT/events"
diff -u <(printf '%s\n' closed logout stopped) <(tail -n +2 "$CLIENT_ROOT/events")
