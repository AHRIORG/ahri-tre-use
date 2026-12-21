#!/bin/bash
# Exercise the public shell command without real credentials or network access.
set -euo pipefail
cd "$(dirname "$0")/.."
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
export HOME="$work/PRIVATE home"
entry="$HOME/.config/ahri-tre-use/deployments/trial"
mkdir -p "$entry"
example=examples/deployment.example.json
config="$entry/deployment.json"
reject() {
  local rc=0 expected=$1 reason=$2; shift 2
  ./scripts/tre-use shell "$@" </dev/null >"$work/out" 2>"$work/error" || rc=$?
  [[ $rc == "$expected" && ! -s $work/out ]]
  grep -q "$reason" "$work/error"
  if grep -Eq 'PRIVATE|operator@|aaaaaaaa' "$work/error"; then exit 1; fi
}
reject 2 Usage
reject 2 Usage trial --format json
jq 'del(.client)' "$example" >"$config"
reject 1 "unknown Deployment" unknown
reject 1 Client trial
cp "$example" "$config"
reject 1 'missing bootstrap' trial
client="$work/PRIVATE Client"
mkdir -p "$client/bin"
echo 'deployment_id = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"' >"$entry/client.toml"
if [[ $(uname -s) == Linux ]]; then sha=$(sha256sum <"$entry/client.toml"); else sha=$(shasum -a 256 <"$entry/client.toml"); fi
jq --arg root "$client" --arg hash "${sha%% *}" '.client.root=$root|.client.bootstrap_sha256=$hash' "$example" >"$config"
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
    if [[ -f $AHRI_TRE_PREFIX/busy || -f $HOME/running ]]; then
      echo '{"ok":true,"data":{"running":true,"status":"running"}}'
    else
      echo '{"ok":true,"data":{"running":false,"status":"stopped"}}'
    fi ;;
  'daemon start') touch "$HOME/running" ;;
  'daemon stop') rm "$HOME/running" ;;
  'version') [[ $CLIENT_CONFIG != /wrong && $TRE_DEPLOYMENT == trial ]]; echo selected-package ;;
  *) echo unexpected-operation >&2; exit 2 ;;
esac
MOCK
ln -s "$(type -P false)" "$client/bin/ahri-tred"
chmod +x "$client/bin/ahri-tre"
reject 1 'terminal' trial
if [[ $(uname -s) != Linux ]]; then echo 'Shell selection passed; PTY suite requires Linux.'; exit; fi
export CLIENT_CONFIG=/wrong AHRI_TRE_PREFIX=/wrong CLIENT_ROOT=/wrong
export PROMPT_COMMAND='echo unexpected-startup'
echo 'echo unexpected-startup' >"$HOME/.bashrc"
runner=(env)
terminal() {
  local rc=0
  SHELL=/bin/bash "${runner[@]}" timeout 8 script -qfec './scripts/tre-use shell trial' /dev/null >"$work/tty" 2>&1 || rc=$?
  [[ $rc == "$1" ]] || { cat "$work/tty"; exit 1; }
  if grep -Eq 'unexpected-|PRIVATE|operator@|aaaaaaaa' "$work/tty"; then exit 1; fi
}
terminal 0 <<'COMMANDS'
ahri-tre version
exit 0
COMMANDS
grep -q selected-package "$work/tty"
grep -Fq '[tre-use:trial]' "$work/tty"
terminal 7 <<'COMMANDS'
ahri-tre --config /wrong version
ahri-tre version --config=/wrong
exit 7
COMMANDS
[[ $(grep -c 'bootstrap is fixed' "$work/tty") == 2 ]]
touch "$client/busy"
terminal 1 <<'COMMANDS'
ahri-tre version
exit 0
COMMANDS
grep -q 'not idle' "$work/tty"
if grep -q selected-package "$work/tty"; then exit 1; fi
rm "$client/busy"
# Feed each decision only when the terminal is ready, as a human would.
wait_for() {
  local i
  for ((i=0;i<100;i++)); do
    if [[ $(grep -Fc "$1" "$work/tty" 2>/dev/null) -ge ${2:-1} ]]; then return; fi
    sleep 0.04
  done
  return 1
}
{
  echo 'ahri-tre daemon start'
  echo 'exit 0'
  wait_for 'manual cleanup' && echo n
} | terminal 1
grep -q 'cleanup not confirmed' "$work/tty"
: >"$work/tty"
{
  echo 'ahri-tre daemon start'
  echo exit
  wait_for 'manual cleanup' && echo y
  wait_for '[tre-use:trial]' 3 && printf '%s\n' 'ahri-tre daemon stop' 'exit 0'
} | terminal 0
# Simulate a registered Mac prefix, separated from the workstation's /run.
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
terminal 0 <<'COMMANDS'
[[ -d $HOME/.config/ahri-tre-use/.qualify.lock ]] && ahri-tre version
exit 0
COMMANDS
grep -q selected-package "$work/tty"
[[ ! -e $lock && ! -e $HOME/.bash_history ]]
for marker in "$lock" "$work/run/ahri-tre/client/credential" "$HOME/unregistered"; do
  touch "$marker"
  terminal 1 <<'COMMANDS'
ahri-tre version
exit 0
COMMANDS
  [[ -f $marker ]] && ! grep -q selected-package "$work/tty" || exit 1
  grep -Eq 'not idle|registration|exclusive access' "$work/tty"
  rm "$marker"
done
echo 'Interactive shell selection, isolation and manual cleanup tests passed.'
