# Glossary and further reading

## Your computer and the Deployment

| Term | Meaning |
| --- | --- |
| Workstation | The computer where you run the AHRI-TRE tools. |
| Client | The local software that connects to a Deployment. `ahri-tre` is the command line; `ahri-tred` is its background service (daemon). |
| Deployment | An AHRI-TRE environment with its own identity and trust settings. One Deployment may serve several Datastores. |
| Trusted runtime | The service in the Deployment that authenticates you and handles Sessions and authorized requests. |
| Deployment inventory | Your private list of configured Deployments, stored on the workstation. |
| Deployment name | A local label for an inventory entry, not necessarily the hostname. |
| Client bootstrap configuration | The connection and trust settings in `client.toml`. This is not a credential or the Deployment's Application configuration. |
| Administration target | A registered destination for installation and maintenance, not a Datastore selector. |

## Access to data

| Term | Meaning |
| --- | --- |
| Runtime login | Signing in to the Deployment through the Client. It is separate from a TRE Browser login and can exist without an open Session. |
| Datastore | A collection of data and metadata with its own identity and access rules within a Deployment. |
| Datastore name | The label in the TRE Browser. It can differ from the key used in workstation commands. |
| [Datastore key](inventory.md#what-is-a-datastore-key) | A short name, such as `research`, used to look up a Datastore within a Deployment. It is not a password. |
| Datastore UUID | The durable unique identifier of a particular Datastore, distinct from the key. |
| Execution profile | A named choice, such as `research-standard`, that selects one Datastore when you open a Session. |
| Session | A live connection for one signed-in user and Datastore. A name can be reused; an exact reference identifies one opening. |
| Study | An entry in the Datastore catalogue. Visibility does not grant access to every associated Dataset. |

## Projects and provenance

| Term | Meaning |
| --- | --- |
| [Workspace](workspace.md) | A project folder for your code and instructions. Its location does not select a Deployment. |
| Agent harness | The application that runs an AI agent and provides tools for working on your project. |
| Skill | Reusable instructions for an agent, not a permission to access data. |
| Study custodian | The person responsible for governance of a Study, including decisions about data classification. |
| [Low and High risk](disclosure.md) | Classification controls disclosure. Authorized Low content may reach a workstation or agent. High content stays in the Trusted runtime. |
| Dataset version | An identified version of a Dataset. Pinning it avoids silently switching to a more recent one. |
| [Transformation](transformation.md) | A recorded operation such as ingestion, derivation or export, with links to the relevant versions. |
| Source provenance | Information identifying the code responsible for an operation, such as its repository, commit and file path. |
| Lineage | The relationship between the input and output versions of an operation. |

## Further reading

- [AHRI-TRE stable product documentation](https://ahriorg.github.io/ahri-tre-rs/stable/book/): product concepts, native CLI manual and installation procedures. Match the documentation to your installed release.
- [AHRI-TRE development documentation](https://ahriorg.github.io/ahri-tre-rs/dev/book/): upcoming changes, not a promise of available features.
- [Workstation quick reference](commands.md): commands specific to this handbook.
