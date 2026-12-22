# Ubiquitous Language

Use these distinctions when writing workstation guidance. See also the [repository glossary](GLOSSARY.md).

## Workstation and Deployment

| Term | Definition | Aliases to avoid |
| --- | --- | --- |
| **Workstation** | The user's computer and local tools for working with AHRI-TRE. | Deployment, Server |
| **Project workspace** | A folder for the user’s project, independent of the tools and the chosen Deployment. | Tools checkout, installation directory |
| **Client** | The workstation software that connects to the Trusted runtime. | Workstation, account |
| **Deployment** | An AHRI-TRE environment with its own identity and trust settings. | Server, local installation |
| **Trusted runtime** | The service in a Deployment responsible for authentication and authorized Sessions. | Client daemon |
| **Deployment inventory** | A private record on a Workstation of the Deployments configured for use. | Installed software, access list |
| **Deployment connection package** | A private handoff of connection settings and expected Datastore identities for one Deployment. | Login, access grant, Client software package |
| **Deployment name** | A local label for a Deployment in one inventory. | Hostname, Administration target |
| **Client bootstrap configuration** | A Deployment's shareable connection and trust settings for Clients. | Server configuration, user profile |

## Access

| Term | Definition | Aliases to avoid |
| --- | --- | --- |
| **Runtime login** | A user's authenticated connection to one Deployment, independent of a particular Datastore. | Browser login, Session |
| **Datastore** | A collection of data and metadata with its own identity and access rules within a Deployment. | Deployment, profile |
| **Datastore name** | The label shown in the TRE Browser. Use it when asking a person to choose a Datastore. | Datastore key, UUID |
| **Datastore key** | The identifier in the Deployment configuration, used for identity checks and existing CLI selectors. | Datastore name, UUID, password |
| **Datastore admission** | Current authority to open a Session in a particular Datastore. | Browser login, Study access, Study creation permission |
| **Datastore UUID** | The durable unique identifier of a particular Datastore. | Datastore key |
| **Execution profile** | A named context in a Deployment that selects one Datastore for a Session. | Datastore key, permission |
| **Session** | A live connection for one authenticated user to one Datastore. | Login, shell |

## Relationships

- A **Workstation** may have entries for several **Deployments** without hosting any of them.
- One **Deployment** may serve many **Datastores** through the same **Client bootstrap configuration**.
- Several **Execution profiles** may select the same **Datastore**. Knowing a profile doesn't grant access.
- A **Runtime login** can have zero or more **Sessions**. Closing a Session is not logout.

## Example dialogue

> **Developer:** “If I add `example` to the inventory, have I installed a Deployment?”
>
> **Researcher:** “No, that's my local Deployment name. I want a Session for the Datastore named Research Data.”
>
> **Developer:** “Do I use Research Data as the Execution profile?”
>
> **Researcher:** “No. I open it with `research-standard`, then check the Datastore key `research` and the UUID.”

## Flagged ambiguities

- Use **Deployment** for what a user connects to. Reserve **Server** for a host, a role or the literal administration interface. Specify **Client installation** for local software.
- `client.toml` is the Client bootstrap configuration. `config.toml` is Application configuration and stays with the Deployment. `deployment.json` is a local inventory record, not either configuration.
- Upstream calls the key a *Datastore configuration ID*. The workstation and Session status call it the **Datastore key**. The profile's display information is not a reliable substitute for it or the **Datastore UUID**.
