# Workstation changelog

Versions cover the workstation tools and handbook, not the native Client or Deployment.

## Unreleased

- Allow independent Linux and Apple Silicon Client review and approval in the
  prototype catalogue. An absent platform is not approved.
- Add a disabled prototype for verified `tre-use import` and `refresh` of
  signed Deployment settings. Manual inventory entries remain supported.
  No production release key or Client distribution is enabled.

## 0.1.0

- Check workstation readiness and Deployment settings offline with `doctor`, `list` and `check`.
- Verify Datastore access, open a shell and automate Client commands on WSL2 and Apple Silicon.
- Report the workstation version with `tre-use --version`.
- Publish separate Development and Production handbooks.

The signed catalogue installer is a prototype. This source release does not distribute a native Client or authorize any Client version.
