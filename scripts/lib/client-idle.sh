# Check for a clean Client context without reading credentials or starting a daemon.
client_idle() {
  local dir=/run/ahri-tre/client
  [[ -d $dir && -O $dir && -x $dir && ! -e $dir/credential && ! -L $dir/credential ]] &&
    daemon_stopped "$1"
}

daemon_stopped() {
  "$1" daemon status --format json 2>/dev/null |
    jq -es 'length == 1 and (.[0] | .ok == true and .data.running == false and
      .data.status == "stopped")' >/dev/null 2>&1
}
