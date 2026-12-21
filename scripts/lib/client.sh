# Called only after Client verification. The workflow is a repository script,
# not a path or command supplied by the operator or the inventory.
client_workflow() {
  local workflow=$1
  shift
  export CLIENT_CONFIG="$root/$selected/client.toml"
  CLIENT_ROOT=$(jq -r .client.root <<<"$result")
  export CLIENT_ROOT
  unset TRE_HOSTS_FILE
  case $(jq -r .data.platform <<<"$checked") in
    'Linux x86_64') "$scripts/isolated-client" "scripts/$workflow" "$@" ;;
    'Darwin arm64') mac_workflow "$workflow" "$@" ;;
    *) return 1 ;;
  esac
}

# The lock coordinates our Mac invocations; operators must still serialize
# other uses of the native Client. Never attempt to displace an existing owner.
mac_workflow() (
  umask 077
  lock="$HOME/.config/ahri-tre-use/.qualify.lock"
  mkdir "$lock" 2>/dev/null || {
    echo 'Cannot obtain exclusive access. Check for another Mac Client workflow.' >&2
    exit 1
  }
  trap 'rmdir "$lock"' EXIT
  unset TRE_ISOLATED
  export AHRI_TRE_PREFIX="$CLIENT_ROOT" PATH="$CLIENT_ROOT/bin:$PATH"
  /bin/bash "$CLIENT_ROOT/share/ahri-tre/client-credential-directory.sh" \
    check "$(id -un)" "$CLIENT_ROOT" >/dev/null 2>&1 || {
    echo 'Cannot verify Mac Client registration. Check the selected prefix.' >&2
    exit 1
  }
  local workflow=$1
  shift
  "$scripts/$workflow" "$@"
)
