---
name: azure-federated-login
description: Sign in to Azure from GitHub Actions or Azure DevOps without a stored password, using workload identity federation (OIDC). Use when setting up or debugging pipeline access.
metadata:
  owner: jdm3981
  tags: oidc, github actions, azure devops, service connection, credential, secretless, authentication, login
---
Use two identities: one with Reader for previews, and one that can deploy to the test subscription only.

**GitHub Actions**
- The job needs `permissions: id-token: write`, then `azure/login` with the client, tenant and subscription ids.
- The credential's subject must match the token exactly. Repositories created since 15 July 2026 use an immutable format with ids in it: `repo:<owner>@<owner-id>/<repo>@<repo-id>:<context>`. Older guides show the format without ids, which fails here. See https://learn.microsoft.com/entra/workload-id/workload-identities-github-immutable-subjects.
- Tie the deploying identity to a GitHub environment that needs approval, not to a branch or to pull requests.
- For `AADSTS700213`, compare the subject in the error with the credential's subject, character by character.

**Azure DevOps**
- Create an Azure Resource Manager service connection that uses workload identity federation. Its issuer and subject come from the connection.
- Put the approval on the service connection or environment, where a pipeline author can't remove it.
