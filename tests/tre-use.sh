#!/bin/bash
# Only synthetic inventories in a temporary home; no live Client or SSH needed.
set -euo pipefail
cd "$(dirname "$0")/.."
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
export HOME="$work/home with spaces"
root="$HOME/.config/ahri-tre-use/deployments"
[[ $(env -u HOME ./scripts/tre-use --version) == "tre-use $(<VERSION)" ]]
if ./scripts/tre-use --version extra 2>/dev/null; then exit 1; fi
# Offline project install: no inventory, home folder or existing skill required.
command=$PWD/scripts/tre-use
source_skill=$PWD/scripts/skills/ahri-tre/SKILL.md
mkdir -p "$work/project folder" "$work/linked" "$work/other"
(
  cd "$work/project folder"
  if "$command" install-skill extra 2>/dev/null; then exit 1; fi
  [[ ! -e .agents ]]
  env -u HOME "$command" install-skill
  skill=.agents/skills/ahri-tre/SKILL.md
  cmp "$source_skill" "$skill"
  echo customized > "$skill"
  if "$command" install-skill 2>/dev/null; then exit 1; fi
  [[ $(<"$skill") == customized ]]
  cd "$work/linked"
  ln -s "$work/other" .agents
  if "$command" install-skill 2>/dev/null; then exit 1; fi
  [[ ! -e "$work/other/skills" ]]
)
list() { ./scripts/tre-use list "$@"; }
list --format json | jq -e '. == {ok:true,data:{deployments:[]}}' >/dev/null
[[ ! -e $root ]]

# Separate capabilities and multiple Execution profiles for one Datastore.
entry() {
  mkdir -p "$root/$1"
  cat >"$root/$1/deployment.json"
}
entry research <<'JSON'
{"schema_version":1,"deployment_id":"11111111-1111-4111-8111-111111111111",
 "description":"PRIVATE","client":{"version":"0.18.0-rc.3","root":"/PRIVATE/client path",
 "bootstrap_sha256":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"},
 "datastores":[{"key":"dev","id":"22222222-2222-4222-8222-222222222222",
 "execution_profiles":["read","write"]}]}
JSON
entry admin <<'JSON'
{"schema_version":1,"deployment_id":"33333333-3333-4333-8333-333333333333",
 "server":{"version":"v0.18.2","prefix":"/srv/tre","layout":"durable-single-host",
 "ssh_destination":"operator@PRIVATE"}}
JSON
list --format json | jq -e '. == {ok:true,data:{deployments:[
  {name:"admin",client_version:null,server_version:"v0.18.2",datastore_count:0},
  {name:"research",client_version:"0.18.0-rc.3",server_version:null,datastore_count:1}
]}}' >/dev/null

summary=$(list)
[[ $summary == *DEPLOYMENT*CLIENT*SERVER*DATASTORES* && $summary == *admin*v0.18.2*research*0.18.0-rc.3* ]]
[[ $summary != *PRIVATE* && $summary != *11111111* ]]
[[ $(list --format text) == "$summary" ]]

reject() {
  if list --format json >"$work/out" 2>"$work/err"; then
    echo "Unexpected success: $1" >&2
    exit 1
  fi
  jq -es --arg issue "$1" 'length == 1 and (.[0] | .ok == false and (has("data")|not) and (.error | contains($issue)))' "$work/out" >/dev/null
  ! grep -Eq 'PRIVATE|11111111|/home|/Users' "$work/out" "$work/err" || exit 1
}
entry broken <<<'{"PRIVATE":'
reject broken
jq '.schema_version=2' "$root/admin/deployment.json" | entry broken
reject 'unsupported schema_version'
cat "$root/admin/deployment.json" | entry broken
reject 'duplicate Deployment ID'

# An entry without either capability must never appear usable.
jq 'del(.server) | .deployment_id="44444444-4444-4444-8444-444444444444"' "$root/admin/deployment.json" | entry broken
reject 'broken'

# Invalid fields must not reach output, including in a supposedly public version.
invalid() {
  jq '.deployment_id="44444444-4444-4444-8444-444444444444" | '"$2" "$root/$1/deployment.json" | entry broken
  reject 'broken'
}
invalid research '.client.version="PRIVATE"'
invalid admin '.server.version="v0.18.2\nPRIVATE"'
invalid research '.client.root="relative"'
invalid research '.client.bootstrap_sha256="wrong"'
invalid research '.client.token="PRIVATE"'
invalid admin '.server.ssh_destination="user:PRIVATE@host"'
invalid admin '.server.prefix="/etc/../boot"'
invalid admin 'del(.server.layout)'
invalid admin '.deployment_id="not-a-uuid"'
invalid admin '.server=null'
invalid admin '.password="PRIVATE"'
invalid research '.datastores[0].execution_profiles=[]'
invalid research '.datastores[0].execution_profiles=["dev","dev"]'
invalid research '.datastores[0].id="bad-uuid"'
invalid research '.datastores[0].key=""'
invalid research '.datastores += .datastores'
entry broken </dev/null
reject broken
cat "$root/admin/deployment.json" "$root/research/deployment.json" | entry broken
reject broken
rm "$root/broken/deployment.json"
reject broken
if list >"$work/out" 2>"$work/err"; then exit 1; fi
[[ ! -s $work/out ]] && grep -q 'broken' "$work/err" || exit 1
rmdir "$root/broken"

# Only valid Deployment names can appear on a terminal, even in errors.
entry 'PRIVATE invalid' <<<'{}'
reject 'invalid Deployment name'
rm -r "$root/PRIVATE invalid"
ln -s "$work/nonexistent" "$root/broken"
reject broken
rm "$root/broken"

# Check the combined example on a PATH without a Client, daemon or SSH.
entry example <examples/deployment.example.json
mkdir "$work/path"
for tool in dirname jq; do ln -s "$(command -v "$tool")" "$work/path/$tool"; done
PATH="$work/path" list --format json | jq -e '.data.deployments[1] == {
  name:"example", client_version:"0.18.0-rc.3", server_version:"v0.18.0-rc.3", datastore_count:1
}' >/dev/null
for arg in other '--format' '--format xml' '--format json extra'; do
  rc=0
  list $arg >"$work/out" 2>"$work/err" || rc=$?
  [[ $rc == 2 && ! -s $work/out ]] && grep -q Usage "$work/err" || exit 1
done
echo 'tre-use inventory tests passed'
