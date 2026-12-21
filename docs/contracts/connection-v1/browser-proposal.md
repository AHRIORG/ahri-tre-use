# Download workstation configuration from the authenticated TRE Browser Profile

**Target:** `ahri-tre-web` · proposed GitHub issue. Related: Profile (#30).
**Dependencies:** the Profile entry point and the Rust workstation export
contract. This is separate from My Studies; do not block that feature on export.
**Contract:** `AHRIORG/ahri-tre-use`, `docs/contracts/connection-v1/` at the
same reviewed revision as the Rust producer.

## User outcome

After Study access or Study creation approval, I can configure a computer or
refresh an existing setup. I can return to Profile for another download without
finding an old notification. I do not need to know a Datastore key or to have
any Studies listed under My Studies.

## Interaction

1. Add **Workstation configuration** to the signed-in Profile. Keep it available
   without a selected Datastore. Explain that choices apply to this Deployment,
   not just the current Datastore. Do not change the current selection elsewhere.
2. On opening this section, load `GET /browser/workstation/datastores` using
   the existing same-origin session and negotiated protocol. Present the returned
   names as labelled, keyboard-accessible checkboxes, initially unchecked. Show
   the UUID alongside equal names. Do not derive choices from Discovery or
   permissions on the current Profile page.
3. Enable **Download workstation configuration** for 1–128 selected UUIDs.
   Send `POST /browser/workstation/connection` with only `datastore_ids`.
   Prevent duplicate submissions. Do not automatically retry issuance. Preserve
   the successful attachment bytes as `workstation.tre` without parsing and
   rebuilding the signed data. Check the expected response status, protocol,
   type, attachment and size before saving; never download an error response.
4. Display the current Browser HTTPS origin separately so the user can check
   it when importing. Explain: **Keep this file private. Import it within one
   hour of issue. Download a new copy here if it expires. You will still need
   to sign in on the workstation.** Do not imply installed settings expire.
5. Clear pending choices and discard late responses on sign-out, expiry,
   identity change or navigation away. Release temporary object URLs. Keep
   choices and file bytes out of persistent application storage, analytics,
   URLs, logs and error messages. Do not fetch trust metadata, verify a package
   in JavaScript, install software or initiate a Runtime login.

## Failure states and acceptance

- Distinguish loading, a successful empty list, denied selection and temporary
  outage. For 400/403, discard stale choices and offer to reload; for 401 use
  existing session-expiry handling. For 503 offer manual retry. Never report
  partial success or identify which permission changed.
- Exercise `cases.json` **offer** and **issue** with `choices.example.json`,
  `selection.example.json` and the exact `package.example.json` response.
  Assert downloaded bytes match the fixture. Test both admission routes,
  duplicate labels, selecting one versus both, no selected Datastore, no
  Studies, lost admission after selection, two visitors and a late response.
- Verify keyboard and screen-reader operation, mobile layout, safe cancellation,
  unsupported backend behaviour and independence from Profile's other sections.
  Update Browser help, error guidance and tests before enabling the action.
