# Sourced by tre-use. Emit one public result; native authentication stays interactive.
authenticated_workflow() {
  jq -e '.client' >/dev/null <<<"$result" || check_error 'Client not configured'
  local target
  target=$(jq -ce --arg key "$store" '.datastores[]? | select(.key == $key)' <<<"$result") ||
    check_error 'Datastore not configured'
  if [[ -z $profile ]]; then
    profile=$(jq -er '.execution_profiles | select(length == 1) | .[0]' <<<"$target") ||
      check_error 'multiple approved profiles; specify --execution-profile'
  fi
  [[ $profile != -* ]] && jq -e --arg p "$profile" '.execution_profiles | index($p) != null' >/dev/null <<<"$target" ||
    check_error 'execution profile not approved for this Datastore'
  local checked
  checked=$(check_local client-only)
  if ! jq -e .ok >/dev/null <<<"$checked"; then printf "%s\n" "$checked"; return; fi
  [[ -t 0 && -t 2 ]] || check_error "a private terminal is required for login"
  local deployment id
  deployment=$(jq -r .deployment_id <<<"$result")
  id=$(jq -r .id <<<"$target")
  if [[ $operation == workflow ]]; then
    local studies
    studies=$(client_workflow check-datastores.sh --list-studies "$deployment" "$profile" "$store" "$id") ||
      check_error 'Study discovery failed; confirm exclusive Client access, login and Session cleanup'
    jq -es --arg name "$selected" --arg key "$store" --arg profile "$profile" '
      select(length == 1 and (.[0] | type == "array")) |
      {ok:true,data:{name:$name,datastore:$key,execution_profile:$profile,
        studies:.[0],cleanup:"passed"}}' <<<"$studies" || check_error 'invalid Study result'
    return
  fi
  client_workflow check-datastores.sh --qualify "$deployment" "$profile" "$store" "$id" >/dev/null ||
    check_error 'qualification failed; confirm exclusive Client access, login and Session cleanup'
  jq -n --arg name "$selected" --arg key "$store" --arg profile "$profile" '
    {ok:true,data:{name:$name,datastore:$key,execution_profile:$profile,
      session:"closed",ping:"passed",study_list:"passed",cleanup:"passed"}}'
}
