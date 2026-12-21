#!/bin/bash
# Run the full CLI and its remote filter with synthetic SSH and sudo only.
set -euo pipefail
cd "$(dirname "$0")/.."
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
export work HOME="$work/home with spaces" PATH="$work:$PATH"
entry="$HOME/.config/ahri-tre-use/deployments/trial"
mkdir -p "$entry"
file="$entry/deployment.json"
status() { ./scripts/tre-use status trial "$@"; }
cat >"$work/ssh" <<'SH'
#!/bin/bash
touch "$work/contacted"
exit 1
SH
chmod +x "$work/ssh"
refuse() {
  local rc=0
  status --format json >"$work/out" 2>"$work/err" || rc=$?
  [[ $rc == 1 && ! -s $work/err ]]
  jq -es --arg what "$1" 'length==1 and (.[0] | .ok==false and (has("data")|not) and (.error|contains($what)))' "$work/out" >/dev/null
  if grep -Eq 'PRIVATE|operator@|/srv/|aaaaaaaa' "$work/out"; then exit 1; fi
}
jq 'del(.server)' examples/deployment.example.json >"$file"
refuse 'Server'
[[ ! -e $work/contacted ]]
jq '.server.layout="durable-two-server"' examples/deployment.example.json >"$file"
refuse 'layout'
[[ ! -e $work/contacted ]]
# No Client installation or public bootstrap needed for status.
jq 'del(.client,.datastores)' examples/deployment.example.json >"$file"
export TRE_SSH_HOSTNAME=stale.invalid
cat >"$work/ssh" <<'SH'
#!/bin/bash
set -eu
[[ $* == *StrictHostKeyChecking=yes* && $* == *BatchMode=yes* && $* != *stale.invalid* ]]
if [[ ${interactive:-} == yes ]]; then
  [[ -t 0 && -t 1 && " $* " == *' -t operator@tre-example '* ]]
else
  [[ " $* " == *' -T operator@tre-example '* ]]
fi
touch "$work/contacted"
exec /bin/sh -c "${!#}"
SH
cat >"$work/sudo" <<'SH'
#!/bin/bash
set -eu
touch "$work/invoked"
if [[ ${interactive:-} == yes ]]; then
  [[ -t 0 && -t 2 ]]
  echo 'Simulated sudo prompt' >&2
else
  [[ $1 == -n ]]
  shift
fi
[[ $* == '-- /srv/ahri-tre/.ahri-tre-admin/helper/ahri-tre-admin console status' ]]
cat "$work/report"
exit "${helper_exit:-0}"
SH
chmod +x "$work/sudo"
status --check-ssh --format json | jq -e '. == {ok:true,data:{name:"trial",ssh:"verified",console:null}}' >/dev/null
[[ -e $work/contacted && ! -e $work/invoked ]]
[[ $(status --check-ssh) == *'No console'* ]]
cat >"$work/valid" <<'JSON'
{"schema_version":"ahri-tre.server-console-status.v1","deployment_id":"aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa",
 "role":"application","layout":"durable-single-host","observation":"installed-owner",
 "prefix":"/srv/ahri-tre","installed_release":{"tag":"v0.18.0-rc.3"},"active_job":null,
 "acceptance_collection":"collected","inventory":{"private":"PRIVATE"}}
JSON
cp "$work/valid" "$work/report"
status --format json | jq -e '. == {ok:true,data:{name:"trial",ssh:"verified",console:{
  release:"v0.18.0-rc.3", role:"application", observation:"installed-owner",
  active_job:false, acceptance_history:"collected"}}}' >/dev/null
[[ -e $work/invoked && $(status --batch) == *'Active job: none'* ]]
# Linux util-linux script gives the interactive mode a private pseudo-terminal.
if [[ $(uname -s) == Linux ]] && command -v script >/dev/null; then
  interactive=yes SHELL=/bin/bash script -qec './scripts/tre-use status trial' /dev/null </dev/null >"$work/tty"
  grep -q 'Simulated sudo prompt' "$work/tty"
  grep -q 'Active job: none' "$work/tty"
fi
# Wrong release is a failure, even if the console identity is otherwise correct.
jq '.installed_release.tag="v0.18.2"' "$work/valid" >"$work/report"
refuse 'console'
if status --batch >"$work/out" 2>"$work/err"; then exit 1; fi
[[ ! -s $work/out ]] && grep -qi release "$work/err" || exit 1
for change in '.deployment_id="other"' '.prefix="/wrong"' '.role="database"' '.observation="pending"' '.,.'; do
  jq "$change" "$work/valid" >"$work/report"
  refuse 'console'
done
jq '.active_job={id:"PRIVATE"} | del(.acceptance_collection)' "$work/valid" >"$work/report"
status --batch --format json | jq -e '.ok and .data.console.active_job==true and .data.console.acceptance_history=="not_confirmed" and (tostring|contains("PRIVATE")|not)' >/dev/null
helper_exit=1 refuse 'console'
# SSH banners or non-report output must not enter automation results.
sed '/^exec /i\
echo PRIVATE' "$work/ssh" >"$work/badssh"
cat "$work/badssh" >"$work/ssh"
refuse 'console'
# Pinned preflight failures have no console result. Invalid arguments never connect.
echo 'exit 1' >"$work/ssh"
if status --check-ssh --format json >"$work/out" 2>"$work/err"; then exit 1; fi
jq -e '.ok==false and (.error|contains("SSH"))' "$work/out" >/dev/null
rm -f "$work/contacted"
for bad in '--check-ssh --batch' '--format invalid'; do
  rc=0
  status $bad >"$work/out" 2>"$work/err" || rc=$?
  [[ $rc == 2 && ! -s $work/out ]]
done
[[ ! -e $work/contacted ]]
echo 'Deployment status: inventory, pinning, console identity, release and JSON checks passed.'
