# Workstation changelog

Versions cover the workstation tools and handbook, not the native Client or Deployment.

## Unreleased

- Add experimental registered-host `connect`, `session status`, `exec` and `disconnect` with a shared researcher and agent Session. No live target is qualified by the local tests.

- Add `tre-use install-skill` to install optional AHRI-TRE agent instructions in a project workspace.

- Clarify WSL2 prerequisites, Profile handoff, permitted Study work and
  sign-out, including the v0.19.0 and upcoming v0.19.1 download boundary.

- Document administrator settings, conditional signed import and refresh,
  first access and recovery after an interrupted settings change.

- Guide researchers from Browser discovery and requests to workstation setup,
  distinguishing verified installation from a checkout and existing software.

- Allow signed release catalogues to remain valid for up to 91 days instead of
  seven. Use the revised installer with its independently verified SHA-256.
- Allow independent Linux and Apple Silicon Client review and approval in the
  prototype catalogue. An absent platform is not approved.
- Add a prototype for verified `tre-use import` and `refresh` of
  signed Deployment settings. Manual inventory entries remain supported.
- Pin the catalogue verification public key in the installer. This does not
  publish a catalogue, release a Client or approve any Deployment connection.

## 0.1.0

- Check workstation readiness and Deployment settings offline with `doctor`, `list` and `check`.
- Verify Datastore access, open a shell and automate Client commands on WSL2 and Apple Silicon.
- Report the workstation version with `tre-use --version`.
- Publish separate Development and Production handbooks.

The signed catalogue installer is a prototype. This source release does not distribute a native Client or authorize any Client version.
