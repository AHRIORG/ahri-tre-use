# Workstation handbook: a first project without developer assistance

Status: needs-triage

Local companion drafts. Coordinate with `ahri-tre-rs` (RS) and `ahri-tre-web`
(WEB, [Browser #31](https://github.com/AHRIORG/ahri-tre-web/issues/31)) under
`docs/issues/researcher-onboarding/PRD.md` in each checkout. USE identifiers
are local planning references, not published issue numbers.

## Outcome

Make the [workstation handbook](../../book/src/SUMMARY.md) the researcher's
starting point. A new researcher can start from the handbook or Browser Profile,
identify the right tools, obtain the right settings and establish a Session.
A returning researcher can check an installation, update settings or recover
without losing an existing configuration. A blocked user knows who can help
and what **not** to send. No undocumented commands, developer account, private
repository access, pre-existing inventory or shared login required.

## Reading order and tickets

| Part | Reader's question | Work |
| --- | --- | --- |
| Get started | Can I browse, work offline or connect now? | [USE-1](issues/01-navigation.md) |
| Prepare | Is this computer supported and is the Client genuine? | [USE-2](issues/02-software.md) |
| Obtain access | Who approves my request and where do I check it? | [USE-3](issues/03-access.md) |
| Connect | Did the site supply manual settings or a signed file? | [USE-4](issues/04-settings.md) |
| Work | How do I authenticate, verify access, work and sign out? | USE-4 and [USE-6](issues/06-documentation.md) |
| Maintain | Can I safely refresh, repair or recover? | [USE-5](issues/05-recovery.md) |

USE-1/2/3 can start together. Agree stable chapter anchors with Web early.
USE-4 needs USE-1/2; USE-5 needs USE-4. USE-6 consolidates after the first five
and WEB-1–4. Preserve useful chapters and inbound links. Keep commands here,
Browser controls in Web and detailed platform, CLI/C and trust procedures in Rust.

## Support and safety

Stable describes published and approved combinations only. For the v0.19.0
baseline, the first signed catalogue lists Linux 0.19.0, not Apple Silicon;
settings come from an administrator. Label conditional signed downloads and
unqualified platform routes in Development. Never infer support from an example,
a newer version or the mere presence of an executable. Do not turn a signed
file into permission, Client installation, login or a manual-entry migration.

Use synthetic documentation examples only. The [release agreement](../../contracts/releases-v1/README.md)
and [connection agreement](../../contracts/connection-v1/README.md) define
verification and consent, not permission to publish or activate a site. No
new installer, trust source, Client policy or automatic conversion is in scope.

## Done

A clean user can follow each supported route to a checked configuration,
separate authentication, permitted work and cleanup without coaching. Negative
cases stop safely with a next step. Record independent platform and site outcomes
for RS-2. Documentation tests alone do not establish native or live support.
