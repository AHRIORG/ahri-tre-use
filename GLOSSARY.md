# AHRI-TRE workstation

This repository automates work from outside AHRI-TRE. Use these names to distinguish where a command runs from which data it can access.

## Language

**Project workspace**:
A folder for work on a project or task. It can be used with more than one **Deployment**.

**Source provenance**:
Information identifying the code responsible for an operation, including its source revision when known.

**Lineage**:
The relationship between the input and output versions associated with a Transformation.

**Deployment**:
An AHRI-TRE installation with its own identity and trust configuration. A **Deployment** can serve several **Datastores**.

**Deployment inventory**:
A workstation's private record of known **Deployments** and their expected identities. An inventory entry does not establish live access or permission to use a **Datastore**.

**Deployment name**:
A local name for one **Deployment** in the **Deployment inventory**. It is distinct from a hostname, an **Administration target** alias and an **Execution profile**.

**Client**:
The workstation software that connects to a **Deployment** using its public `client.toml`. Its login is separate from a browser login.

**Datastore**:
A collection of metadata and data with a durable identity and its own access rules within a **Deployment**.

**Datastore name**:
The label a person sees for a **Datastore** in the TRE Browser. It need not match the **Datastore key**.

**Datastore key**:
The identifier configured for a **Datastore** within one **Deployment**. It is not the durable **Datastore UUID** or an **Execution profile**.

**Datastore UUID**:
The durable unique identifier of a particular **Datastore**.

**Datastore admission**:
The current authority to open a **Session** in one **Datastore**. Admission alone does not grant access to a Study or permission to create one.

**Deployment connection package**:
A private handoff of connection settings and expected **Datastore** identities for one **Deployment**. It does not confer **Datastore admission**.

**Execution profile**:
A named context defined by a **Deployment** that selects a **Datastore** when opening a **Session**. Its name is not the Datastore's identity.

**Session**:
A live connection authorized for one signed-in user and one **Datastore**. A friendly name can be reused; the exact Session reference identifies a particular opening.

**Administration target**:
A registered destination for installation and maintenance, identified by an alias bound to the host, user and installation path for each role. It does not select a **Datastore**.
