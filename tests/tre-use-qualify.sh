#!/bin/bash
# Synthetic inventory only. No real Client, login, SSH or Datastore.
set -euo pipefail
cd "$(dirname "$0")/.."
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
export HOME="$work/PRIVATE home"
site="$HOME/.config/ahri-tre-use/deployments/trial"
mkdir -p "$site"
file="$site/deployment.json"
command=(qualify trial)
qualify() { ./scripts/tre-use "${command[@]}" "$@" --format json; }
refuse() {
  local expected=$1 rc=0; shift
  qualify "$@" </dev/null >"$work/out" 2>"$work/err" || rc=$?
  [[ $rc == 1 && ! -s $work/err ]]
  jq -es --arg msg "$expected" 'length==1 and (.[0] | .ok==false and (has("data")|not) and (.error|contains($msg)))' "$work/out" >/dev/null
  if grep -Eq 'PRIVATE|operator@|/srv/|aaaaaaaa|bbbbbbbb' "$work/out"; then exit 1; fi
}
example=examples/deployment.example.json
jq 'del(.client)' "$example" >"$file"
refuse Client example-dev
cp "$example" "$file"
refuse Datastore unknown
refuse 'multiple' example-dev
refuse 'profile' example-dev --execution-profile other
refuse 'missing bootstrap' example-dev --execution-profile example-read
jq '.datastores[0].execution_profiles=["example-read"]' "$example" >"$file"
refuse 'missing bootstrap' example-dev
package="$work/PRIVATE Client"
mkdir -p "$package/bin" "$work/tools"
export PATH="$work/tools:$PATH"
printf '#!/bin/bash\nexit 1\n' >"$work/tools/ssh"
chmod +x "$work/tools/ssh"
echo 'deployment_id = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"' >"$site/client.toml"
if [[ $(uname -s) == Linux ]]; then sha=$(sha256sum <"$site/client.toml"); else sha=$(shasum -a 256 <"$site/client.toml"); fi
jq --arg root "$package" --arg sha "${sha%% *}" '.client.root=$root | .client.bootstrap_sha256=$sha' "$example" >"$work/multi"
jq '.datastores[0].execution_profiles=["example-read"]' "$work/multi" >"$file"
cat >"$package/bin/ahri-tre" <<'SH'
#!/bin/bash
set -eu
[[ $1 == --config && -f $2 ]]
shift 2
case $(uname -s) in
  Linux) [[ ${TRE_ISOLATED:-} == 1 ]]; target=x86_64-linux-unix ;;
  Darwin) [[ $AHRI_TRE_PREFIX/bin/ahri-tre == "$0" ]]; target=aarch64-macos-unix ;;
esac
case "$*" in
  '--non-interactive version --format json')
    jq -cn --arg target "$target" '{ok:true,data:{program:"ahri-tre",version:"0.18.0-rc.3",target_platform:$target}}'; exit ;;
  '--non-interactive doctor --strict --format json')
    echo '{"ok":true,"data":{"strict_mode":true,"overall_status":"ok","runtime_context":"local_only"}}'; exit ;;
esac
mode=$(cat "$AHRI_TRE_PREFIX/mode")
[[ $1 == auth && $2 == login ]] || echo PRIVATE >&2
case "$*" in
  'daemon status --format json')
    running=false
    if [[ -f $HOME/started || $mode == busy ]]; then running=true; fi
    status=stopped
    if [[ $running == true ]]; then status=running; fi
    jq -cn --argjson running "$running" --arg state "$status" '{ok:true,data:{running:$running,status:$state}}'; exit ;;
  'auth login --format json')
    [[ -t 2 && ! -e $HOME/started ]]
    echo SIGNIN >&2; touch "$HOME/login" ;;
  'auth status --format json') [[ -e $HOME/login ]] ;;
  'daemon start --format json')
    if [[ $mode == already-running ]]; then
      echo '{"ok":true,"data":{"action":"already_running","running":true}}'; exit
    fi
    touch "$HOME/started"; echo '{"ok":true,"data":{"action":"started","running":true}}'; exit ;;
  'execution-profile list --format json')
    echo '{"ok":true,"data":{"execution_profiles":[{"identifier":"example-read"},{"identifier":"example-restricted"}]}}'; exit ;;
  'session open check-'*' --execution-profile '*' --format json')
    [[ $5 == "$mode" || $mode == fail-* || $mode == empty ]]
    echo "$3" >"$HOME/session" ;;
  '--non-interactive --session '*' session status --format json')
    [[ $3 == "$(cat "$HOME/session")" ]]
    jq -cn --arg name "$3" '{ok:true,data:{session:{name:$name,availability:"live",datastore_key:"example-dev",datastore_id:"cccccccc-cccc-4ccc-8ccc-cccccccccccc",session:{deployment_id:"aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa",runtime_login_id:"bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb",session_id:"12345678-aaaa-4aaa-8aaa-aaaaaaaaaaaa"}}}}' | tee "$HOME/status"; exit ;;
  '--non-interactive --session '*' datastore ping --format json') touch "$HOME/ping" ;;
  '--non-interactive --session '*' study list --format json')
    [[ -f $HOME/ping && $3 == "$(cat "$HOME/session")" ]]
    touch "$HOME/read"
    jq -c --arg mode "$mode" '
      .data.studies = [{study:{name:"Example Study",description:"PRIVATE",study:{kind:"study",
        datastore_id:.data.session.datastore_id,id:"eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee"}},domains:[]}]
      | if $mode == "fail-session" then .data.session.session.session_id="other"
        elif $mode == "fail-login" then .data.session.session.runtime_login_id="other"
        elif $mode == "fail-store" then .data.studies[0].study.study.datastore_id="other"
        elif $mode == "fail-kind" then .data.studies[0].study.study.kind="domain"
        elif $mode == "fail-id" then .data.studies[0].study.study.id="malformed"
        elif $mode == "fail-row" then .data.studies += [{study:{name:"broken"}}]
        elif $mode == "fail-name" then .data.studies[0].study.name="bad\u001b[2J"
        elif $mode == "empty" then .data.studies=[]
        else . end' "$HOME/status"; exit ;;
  'session close check-'*' --format json') [[ $3 == "$(cat "$HOME/session")" ]]; rm "$HOME/session" ;;
  'auth logout --format json') [[ ! -f $HOME/session ]]; rm "$HOME/login" ;;
  'daemon stop --format json')
    touch "$HOME/stopped"
    [[ ! -f $HOME/login && $mode != fail-stop ]]
    rm "$HOME/started" ;;
  *) exit 2 ;;
esac
echo '{"ok":true,"data":{"private":"PRIVATE"}}'
SH
cp "$work/tools/ssh" "$package/bin/ahri-tred"
chmod +x "$package/bin/"*
refuse 'terminal' example-dev
# Workflow names are a fixed set, not arbitrary scripts. Require --datastore.
for args in 'unknown --datastore example-dev' '../list-studies --datastore example-dev' 'list-studies' 'list-studies example-dev' 'list-studies --datastore'; do
  rc=0
  ./scripts/tre-use workflow trial $args </dev/null >"$work/out" 2>"$work/err" || rc=$?
  [[ $rc == 2 && ! -s $work/out ]]
  grep -q Usage "$work/err"
done
command=(workflow trial list-studies --datastore)
refuse 'terminal' example-dev
refuse Datastore unknown
refuse profile example-dev --execution-profile other
cp "$work/multi" "$file"
refuse multiple example-dev
jq '.datastores[0].execution_profiles=["example-read"]' "$work/multi" >"$file"
# A synthetic private terminal: never invoke a native login on this workstation.
if [[ $(uname -s) != Linux ]]; then echo 'Selection passed; namespace tests require Linux.'; exit; fi
# Keep terminal and stdout separate. Client diagnostics, paths and catalogue
# responses never belong in either stream. Only the login prompt is interactive.
runner=(env)
invocation="qualify trial example-dev"
terminal() {
  local rc=0
  echo "$1" >"$package/mode"
  SHELL=/bin/bash "${runner[@]}" script -qec "./scripts/tre-use $invocation $2 >\"\$HOME/out\"" /dev/null </dev/null >"$work/tty" || rc=$?
  [[ $rc == "$3" ]]
  if grep -Eq 'PRIVATE|aaaaaaaa|bbbbbbbb|cccccccc|12345678' "$HOME/out" "$work/tty"; then exit 1; fi
}
terminal example-read '--format json' 0
grep -q SIGNIN "$work/tty"
jq -es 'length==1 and .[0]=={ok:true,data:{name:"trial",datastore:"example-dev",execution_profile:"example-read",session:"closed",ping:"passed",study_list:"passed",cleanup:"passed"}}' "$HOME/out" >/dev/null
terminal busy '--format json' 1
if grep -q SIGNIN "$work/tty"; then exit 1; fi
terminal fail-stop '--format json' 1
jq -e '.ok == false and (has("data")|not) and (.error|contains("cleanup"))' "$HOME/out" >/dev/null
jq 'del(.server)' "$work/multi" >"$file"
terminal example-restricted '--execution-profile example-restricted' 0
grep -q 'trial.*example-dev.*example-restricted.*Session closed' "$HOME/out"
invocation='workflow trial list-studies --datastore example-dev'
terminal example-read '--execution-profile example-read --format json' 0
grep -q SIGNIN "$work/tty"
jq -es 'length==1 and .[0]=={ok:true,data:{name:"trial",datastore:"example-dev",execution_profile:"example-read",studies:[{name:"Example Study",id:"eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee"}],cleanup:"passed"}}' "$HOME/out" >/dev/null
for mode in fail-stop fail-session fail-login fail-store fail-kind fail-id fail-row fail-name; do
  terminal "$mode" '--execution-profile example-read --format json' 1
  jq -es 'length==1 and (.[0] | .ok==false and (has("data")|not))' "$HOME/out" >/dev/null
  if grep -Eq 'Example Study|eeeeeeee' "$HOME/out" "$work/tty"; then exit 1; fi
done
terminal example-restricted '--execution-profile example-restricted' 0
grep -q 'trial.*example-dev.*example-restricted' "$HOME/out"
grep -q 'eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee.*Example Study' "$HOME/out"
terminal empty '--execution-profile example-read' 0
grep -q 'No visible Studies' "$HOME/out"
invocation='qualify trial example-dev'
# Simulate Apple Silicon inside a networkless namespace with a disposable /run.
cat >"$work/tools/uname" <<'SH'
#!/bin/bash
case $1 in -sm) echo Darwin arm64 ;; -s) echo Darwin ;; *) exit 2 ;; esac
SH
chmod +x "$work/tools/uname"
mkdir -p "$package/share/ahri-tre" "$work/run/ahri-tre/client"
cat >"$package/share/ahri-tre/client-credential-directory.sh" <<'SH'
#!/bin/bash
[[ $1 == check && $2 == "$(id -un)" && $3 == "$AHRI_TRE_PREFIX" && ! -f $HOME/unregistered ]]
SH
runner=(bwrap --unshare-user --unshare-net --unshare-pid --ro-bind /usr /usr
  --symlink usr/bin /bin --symlink usr/lib /lib --symlink usr/lib64 /lib64
  --ro-bind /etc /etc --dev /dev --proc /proc --bind "$work" "$work" --bind "$work/run" /run
  --ro-bind "$PWD/scripts" /work/scripts --chdir /work)
mac_args='--execution-profile example-read --format json'
terminal example-read "$mac_args" 0
jq -e '.ok and .data.cleanup=="passed"' "$HOME/out" >/dev/null
[[ -f $HOME/read && -f $HOME/stopped && ! -e $HOME/session && ! -e $HOME/login ]]
rm "$HOME/read" "$HOME/ping" "$HOME/stopped"
terminal already-running "$mac_args" 1
[[ ! -e $HOME/stopped && ! -e $HOME/login ]]
# A workflow must use the shared Mac lock and release its own Session and login.
invocation='workflow trial list-studies --datastore example-dev'
terminal example-read "$mac_args" 0
jq -e '.ok and .data.cleanup=="passed" and .data.studies[0].name=="Example Study"' "$HOME/out" >/dev/null
[[ ! -e $HOME/.config/ahri-tre-use/.qualify.lock && -f $HOME/read && -f $HOME/stopped && ! -e $HOME/session && ! -e $HOME/login ]]
rm "$HOME/read" "$HOME/ping" "$HOME/stopped"
# Even a published profile must not grant a read through a mismatched Session.
jq '.datastores[0].id="dddddddd-dddd-4ddd-8ddd-dddddddddddd"' "$work/multi" >"$file"
for invocation in 'workflow trial list-studies --datastore example-dev' 'qualify trial example-dev'; do
  terminal example-read "$mac_args" 1
  [[ ! -e $HOME/ping && ! -e $HOME/read && ! -e $HOME/session && ! -e $HOME/login && -f $HOME/stopped ]]
  jq -e '.ok == false and (has("data")|not)' "$HOME/out" >/dev/null
  rm "$HOME/stopped"
done
cp "$work/multi" "$file"
invocation='qualify trial example-dev'
for marker in "$work/run/ahri-tre/client/credential" "$HOME/unregistered" "$HOME/.config/ahri-tre-use/.qualify.lock"; do
  touch "$marker"
  terminal example-read "$mac_args" 1
  [[ -f $marker ]] && ! grep -q SIGNIN "$work/tty" || exit 1
  rm "$marker"
done
echo 'Synthetic qualification and Study discovery checks passed.'
