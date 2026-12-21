#!/bin/bash
# Run the real remote command against local SSH and sudo stand-ins. No Server needed.
set -euo pipefail
cd "$(dirname "$0")/.."
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
export PATH="$work:$PATH" work
unset TRE_SSH_HOSTNAME
cat >"$work/ssh" <<'MOCK'
#!/bin/bash
set -eu
[[ " $* " == *' StrictHostKeyChecking=yes '* && " $* " == *' BatchMode=yes '* ]]
[[ " $* " == *' -T operator@example.test '* ]]
touch "$work/contacted"
exec /bin/sh -c "${!#}"
MOCK
cat >"$work/sudo" <<'MOCK'
#!/bin/bash
set -eu
[[ $* == '-n -- /srv/tre/.ahri-tre-admin/helper/ahri-tre-admin console status' ]] || exit 3
touch "$work/invoked"
cat "$work/report"
exit "${helper_exit:-0}"
MOCK
chmod +x "$work/ssh" "$work/sudo"
id=11111111-2222-3333-4444-555555555555
args=(operator@example.test /srv/tre "$id")
script=./scripts/server-status.sh
"$script" --check-ssh "${args[@]}" >/dev/null
[[ -f $work/contacted && ! -f $work/invoked ]]
rm "$work/contacted"
for invalid in '-oProxyCommand=exit' 'operator@bad;exit'; do
  if "$script" --batch "$invalid" /srv/tre "$id" 2>/dev/null; then exit 1; fi
done
if "$script" --batch operator@example.test /srv/../other "$id" 2>/dev/null; then exit 1; fi
[[ ! -f $work/contacted ]]
cat >"$work/valid" <<JSON
{"schema_version":"ahri-tre.server-console-status.v1","deployment_id":"$id",
 "role":"application","layout":"durable-single-host","observation":"installed-owner",
 "prefix":"/srv/tre","installed_release":{"tag":"v0.18.0-rc.3"},"active_job":null,
 "acceptance_collection":"collected","inventory":{"private":"must-not-print"}}
JSON
run() { "$script" --batch "${args[@]}"; }
cp "$work/valid" "$work/report"
summary=$(run)
[[ -f $work/invoked && $summary == *"$id"* && $summary == *v0.18.0-rc.3* &&
   $summary == *'Active job: none'* && $summary == *'Acceptance history: collected'* &&
   $summary != *must-not-print* ]]
jq '.active_job={"id":"test"}' "$work/valid" >"$work/report"
[[ $(run) == *'Active job: present'* ]]
refuse() {
  if run >"$work/out" 2>"$work/err"; then echo 'Unexpected success' >&2; exit 1; fi
  [[ ! -s $work/out ]]
  if grep -q must-not-print "$work/err"; then exit 1; fi
}
for change in '.deployment_id="other"' '.role="database"' '.prefix="/other"' \
    '.observation="pending"' '.layout="durable-two-server"' 'del(.active_job)' \
    '.schema_version="unknown"' '.installed_release.tag="bad"' '.,.'; do
  jq "$change" "$work/valid" >"$work/report"
  refuse
done
: >"$work/report"
refuse
cp "$work/valid" "$work/report"
export helper_exit=1
refuse
echo 'Server status: transport, filtering, job detection and refusal checks passed.'
