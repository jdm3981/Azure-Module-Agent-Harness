---
name: storage-account
description: Secure settings and common traps for an Azure Storage account. Use when a use case includes blob, file, queue or table storage.
metadata:
  owner: jdm3981
  tags: storage, blob, file share, shared key, encryption
---
**Set explicitly, rather than trusting provider defaults**
- Minimum TLS version 1.2 and HTTPS only
- Public blob access off
- Shared key access off, with Entra ID roles instead
- Public network access off when private endpoints are used
- Blob and container soft delete on, with the retention stated in the spec

**Traps**
- Names are global, 3 to 24 characters, lower-case letters and digits only. Generate a unique suffix in tests.
- With shared keys off, Terraform's `azurerm` provider needs `storage_use_azuread = true`, and the identity needs a data role such as Storage Blob Data Contributor. Subscription Owner does not grant data access.
- New role assignments can take several minutes to work. Retry the data check, rather than sleeping for a fixed time.
- With public access off, a hosted runner can't create containers through the data endpoint. Create them through Azure Resource Manager.
