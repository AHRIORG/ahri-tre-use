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
def valid_datastores:
  type == "array" and
  all(.[]; only(["key","id","execution_profiles"]) and (.key | selector) and (.id | uuid) and
      (.execution_profiles | type == "array" and length > 0 and all(.[]; selector))) and
  (map(.key) | distinct) and (map(.id) | distinct) and
  ([.[].execution_profiles[]] | distinct);

def problem($what): {error: ($name + ": " + $what)};
if length != 1 then error("expected one document") else .[0] end |
if .schema_version != 1 then problem("unsupported schema_version")
elif (only(["schema_version","description","deployment_id","client","server","datastores"]) and
      (.deployment_id | uuid) and ((has("description") | not) or (.description | type == "string"))) | not
  then problem("invalid deployment.json")
elif (has("client") or has("server")) | not then problem("expected client or server")
elif has("client") and (.client | valid_client | not) then problem("invalid client")
elif has("server") and (.server | valid_server | not) then problem("invalid server")
elif has("datastores") and (.datastores | valid_datastores | not) then problem("invalid datastores")
elif $selected == $name then {name:$name, deployment_id, client, server, datastores}
else {name:$name, deployment_id, client_version:.client.version, server_version:.server.version,
      datastore_count:(.datastores | length)} end
