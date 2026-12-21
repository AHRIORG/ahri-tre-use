#!/bin/bash
# Public run contract with synthetic packages; never use the host login.
set -euo pipefail
cd "$(dirname "$0")/.."
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
export HOME="$work/PRIVATE home"
site="$HOME/.config/ahri-tre-use/deployments/trial"
mkdir -p "$site"
example=examples/deployment.example.json
config="$site/deployment.json"
reject() {
  local expected=$1 reason=$2 rc=0; shift 2
  ./scripts/tre-use run "$@" </dev/null >"$work/out" 2>"$work/err" || rc=$?
  [[ $rc == "$expected" && ! -s $work/out ]]
  grep -q "$reason" "$work/err"
  if grep -Eq 'PRIVATE|operator@|aaaaaaaa' "$work/err"; then exit 1; fi
}
jq 'del(.client)' "$example" >"$config"
reject 2 Usage
reject 2 Usage trial
reject 2 Usage trial --
reject 2 Usage trial -- ''
reject 2 Usage trial ahri-tre version
reject 2 Usage trial --format json -- true
reject 1 'unknown Deployment' missing -- true
reject 1 'Client not configured' trial -- true
cp "$example" "$config"
reject 1 'missing bootstrap' trial -- echo not-run
client="$work/PRIVATE Client"
mkdir -p "$client/bin"
echo 'deployment_id = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"' >"$site/client.toml"
if [[ $(uname -s) == Linux ]]; then sha=$(sha256sum <"$site/client.toml"); else sha=$(shasum -a 256 <"$site/client.toml"); fi
jq --arg root "$client" --arg hash "${sha%% *}" '.client.root=$root | .client.bootstrap_sha256=$hash' "$example" >"$config"
cat >"$client/bin/ahri-tre" <<'MOCK'
#!/bin/bash
set -eu
[[ $1 == --config && -f $2 && $0 == "$AHRI_TRE_PREFIX/bin/ahri-tre" ]]
shift 2
target=x86_64-linux-unix
if [[ $(uname -s) == Darwin ]]; then target=aarch64-macos-unix; fi
case "$*" in
  '--non-interactive version --format json')
    jq -cn --arg target "$target" '{ok:true,data:{program:"ahri-tre",target_platform:$target,version:"0.18.0-rc.3"}}' ;;
  '--non-interactive doctor --strict --format json')
    echo '{"ok":true,"data":{"strict_mode":true,"runtime_context":"local_only","overall_status":"ok"}}' ;;
  'daemon status --format json')
    if [[ -e $AHRI_TRE_PREFIX/busy || -e $HOME/started ]]; then echo '{"ok":true,"data":{"running":true,"status":"running"}}'
    else echo '{"ok":true,"data":{"running":false,"status":"stopped"}}'; fi ;;
  'version --format json')
    [[ $TRE_DEPLOYMENT == trial && $CLIENT_CONFIG != /wrong ]]; echo '{"ok":true,"data":{"program":"selected"}}' ;;
  *) echo unexpected-operation >&2; exit 2 ;;
esac
MOCK
chmod +x "$client/bin/ahri-tre"
ln -s "$(type -P false)" "$client/bin/ahri-tred"
if [[ $(uname -s) != Linux ]]; then echo 'Run selection passed; isolated execution tests require Linux.'; exit; fi
export CLIENT_CONFIG=/wrong AHRI_TRE_PREFIX=/wrong TRE_DEPLOYMENT=other
runner=(env)
run() { "${runner[@]}" ./scripts/tre-use run trial -- "$@"; }
run ahri-tre version --format json >"$work/out" 2>"$work/err"
[[ ! -s $work/err && $(cat "$work/out") == '{"ok":true,"data":{"program":"selected"}}' ]]
# stdin, arguments (including empty and shell syntax), streams and status are the child's.
streams() {
  local rc=0
  run /bin/bash -c 'read -r line; printf "%s\n" "$TRE_DEPLOYMENT" "$line" "$@"; echo diagnostic >&2; exit 23' \
    child '' 'two words' '*' '$(false)' --format json <<<input >"$work/out" 2>"$work/err" || rc=$?
  [[ $rc == 23 && $(cat "$work/err") == diagnostic ]]
  diff -u <(printf '%s\n' trial input '' 'two words' '*' '$(false)' --format json) "$work/out"
}
streams
# A script calling the native CLI by name must use the same bootstrap.
run /bin/bash -c 'ahri-tre version --format json' >"$work/out"
grep -q '"selected"' "$work/out"
reject 2 'bootstrap is fixed' trial -- ahri-tre --config /wrong version
reject 2 'bootstrap is fixed' trial -- ahri-tre version --config=/wrong
run ./scripts/tre version --format json >"$work/out"
grep -q '"selected"' "$work/out"
touch "$client/busy"
reject 1 'not idle' trial -- echo not-run
rm "$client/busy"
# Do not silently accept leftovers or clean up state of uncertain ownership.
reject 1 'cleanup not confirmed' trial -- /bin/bash -c 'touch "$HOME/started"'
reject 23 'cleanup not confirmed' trial -- /bin/bash -c 'touch "$HOME/started"; exit 23'
reject 127 'tre-use-no-such-command' trial -- tre-use-no-such-command
# Simulate Darwin inside a namespace with a private credential directory.
cat >"$work/uname" <<'MOCK'
#!/bin/bash
case $1 in -sm) echo Darwin arm64 ;; -s) echo Darwin ;; *) exit 2 ;; esac
MOCK
chmod +x "$work/uname"
export PATH="$work:$PATH"
mkdir -p "$client/share/ahri-tre" "$work/run/ahri-tre/client"
cat >"$client/share/ahri-tre/client-credential-directory.sh" <<'MOCK'
#!/bin/bash
[[ $1 == check && $2 == "$(id -un)" && $3 == "$AHRI_TRE_PREFIX" && ! -f $HOME/unregistered ]]
MOCK
runner=(bwrap --unshare-user --unshare-net --unshare-pid --ro-bind /usr /usr
  --symlink usr/bin /bin --symlink usr/lib /lib --symlink usr/lib64 /lib64
  --ro-bind /etc /etc --dev /dev --proc /proc --bind "$work" "$work" --bind "$work/run" /run
  --ro-bind "$PWD/scripts" /work/scripts --chdir /work)
lock="$HOME/.config/ahri-tre-use/.qualify.lock"
streams
[[ ! -e $lock ]]
run /bin/bash -c '[[ -d $HOME/.config/ahri-tre-use/.qualify.lock ]] && ahri-tre version --format json' >"$work/out"
grep -q '"selected"' "$work/out"
[[ ! -e $lock ]]
for marker in "$lock" "$work/run/ahri-tre/client/credential" "$HOME/unregistered"; do
  touch "$marker"
  if run echo not-run >"$work/out" 2>"$work/err"; then exit 1; fi
  [[ -f $marker && ! -s $work/out ]]
  grep -Eq 'not idle|registration|exclusive access' "$work/err"
  rm "$marker"
done
echo 'Deployment run selection, streams, isolation and cleanup tests passed.'
