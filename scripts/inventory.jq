# Input: exactly one Deployment document (jq --slurp). Never echo field values
# in errors. The caller drops the ID after checking for duplicate Deployments.
def only($fields): type == "object" and (keys - $fields == []);
def matches($pattern): type == "string" and test("^" + $pattern + "\\z");
def uuid: matches("[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}");
def version($prefix): matches($prefix + "[0-9]+[.][0-9]+[.][0-9]+(-[A-Za-z0-9.-]+)?");
def valid_client:
  only(["version","root","bootstrap_sha256"]) and
  (.version | version("")) and (.root | matches("/[^[:cntrl:]]+")) and
  (.bootstrap_sha256 | matches("[0-9a-f]{64}"));
def valid_server:
  only(["version","layout","ssh_destination","prefix"]) and
  (.version | version("v")) and (.layout | matches("[a-z0-9][a-z0-9-]*")) and
  (.ssh_destination | matches("[A-Za-z0-9_][A-Za-z0-9_.-]*@[A-Za-z0-9][A-Za-z0-9_.-]*")) and
  (.prefix | matches("(/[A-Za-z0-9_][A-Za-z0-9_.-]*)+"));

def distinct: length == (unique | length);
def selector: matches("[^[:space:][:cntrl:]]+");
def signed_uuid: uuid and . != "00000000-0000-0000-0000-000000000000";
def valid_signed:
  (.deployment_id | signed_uuid) and (.client.version | matches("[0-9]+[.][0-9]+[.][0-9]+")) and
  (.datastores | length > 0 and length <= 128) and
  (.issuer | matches("https://[a-z0-9.\\[\\]:-]+")) and
  (.revision | type == "number" and . > 0 and . <= 9007199254740991 and floor == .) and
  (.signer | matches("[A-Za-z0-9+/]{43}=")) and
  (.bindings | type == "object" and length > 0 and
    all(to_entries[]; (.key | matches("[0-9a-f]{64}")) and (.value | signed_uuid))) and
  (.revision_bindings | type == "object" and
    all(to_entries[]; (.key | signed_uuid) and (.value | matches("[0-9a-f]{64}")))) and
  (.revision_bindings as $seen | all(.datastores[]; $seen[.id] != null));

def valid_datastores($v):
  type == "array" and
  all(.[]; only(["key","id","execution_profiles"] + (if $v == 2 then ["display_name"] else [] end)) and
      (.key | selector) and (.id | uuid) and
      ($v == 1 or ((.display_name | type == "string" and test("[^[:space:]]") and (test("[[:cntrl:]]") | not)) and
                   (.key | startswith("-") | not) and all(.execution_profiles[]; startswith("-") | not))) and
      (.execution_profiles | type == "array" and length > 0 and all(.[]; selector))) and
  (map(.key) | distinct) and (map(.id) | distinct) and
  ([.[].execution_profiles[]] | distinct);

def problem($what): {error: ($name + ": " + $what)};
if length != 1 then error("expected one document") else .[0] end |
.schema_version as $v |
if $v != 1 and ($v != 2 or (has("issuer") | not)) then problem("unsupported schema_version")
elif (only(["schema_version","description","deployment_id","client","server","datastores"] +
           (if $v == 2 then ["issuer","revision","signer","bindings","revision_bindings"] else [] end)) and
      (.deployment_id | uuid) and ((has("description") | not) or (.description | type == "string"))) | not
  then problem("invalid deployment.json")
elif $v == 2 and (valid_signed | not)
  then problem("invalid signed inventory")
elif (has("client") or has("server")) | not then problem("expected client or server")
elif has("client") and (.client | valid_client | not) then problem("invalid client")
elif has("server") and (.server | valid_server | not) then problem("invalid server")
elif has("datastores") and (.datastores | valid_datastores($v) | not) then problem("invalid datastores")
elif $selected == $name then {name:$name, deployment_id, client, server, datastores}
else {name:$name, deployment_id, client_version:.client.version, server_version:.server.version,
      datastore_count:(.datastores | length)} end
