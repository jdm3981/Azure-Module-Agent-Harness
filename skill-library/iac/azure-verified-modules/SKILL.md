---
name: azure-verified-modules
description: Find, choose and reuse Azure Verified Modules (AVM) for Bicep or Terraform. Use before writing any Azure resource by hand.
metadata:
  owner: jdm3981
  tags: avm, reuse, registry, existing module
---
Azure Verified Modules is Microsoft's own module library. Resource modules deploy one resource and its extensions. Pattern modules combine several.

1. Look in the module indexes at https://azure.github.io/Azure-Verified-Modules/indexes/. Check the status: a proposed module can't be used yet.
2. Read the module's own README for its current version, inputs and defaults. Do not rely on memory for any of these.
3. Record what you found in the brief, including modules you rejected and why.

Referencing one:

- Bicep: `br/public:avm/res/<provider>/<resource>:<version>`
- Terraform: `source = "Azure/avm-res-<provider>-<resource>/azurerm"` with an exact `version`

Pin exact versions. The Bicep and Terraform modules for one resource are separate projects, so their inputs and defaults can differ. Compare them against the spec rather than assuming they match.
