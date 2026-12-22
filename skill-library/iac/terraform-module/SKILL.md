---
name: terraform-module
description: Write and check a Terraform module: layout, variables, providers, plan and terraform test. Use when building or fixing the Terraform half of a use case.
metadata:
  owner: jdm3981
  tags: terraform, azurerm, azapi, tflint, plan, hcl, authoring
---
**Layout:** `main.tf`, `variables.tf`, `outputs.tf`, `terraform.tf` for version limits, `README.md`, `examples/<scenario>/`, and `tests/`.

**Conventions**
- A reusable module declares `required_providers` but has no `provider` block and no backend.
- Give every variable a type and description. Use `validation` for limits Azure really has, and `nullable = false` where null makes no sense.
- Mark secrets `sensitive = true`. They are still written to state, so avoid creating them where a managed identity will do.
- Use `for_each` with stable keys rather than `count` for collections.

**Checks, cheapest first**
1. `terraform fmt -check -recursive`, `terraform validate`, `tflint`.
2. `terraform test` with `mock_provider`, which needs no Azure sign-in.
3. Apply each example, then run `terraform plan -detailed-exitcode`. Exit code 0 means no change; 2 means the module is not idempotent.
4. `terraform destroy`.

Microsoft's `avm` command line runs these for Terraform. See https://github.com/Azure/azure-verified-modules-tools.
