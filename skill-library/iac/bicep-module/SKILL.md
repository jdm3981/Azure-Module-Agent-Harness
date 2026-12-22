---
name: bicep-module
description: Write and check a Bicep module: layout, parameters, linting and what-if. Use when building or fixing the Bicep half of a use case.
metadata:
  owner: jdm3981
  tags: bicep, build, lint, what-if, parameters, authoring
---
**Layout:** `main.bicep`, `README.md`, and `tests/<scenario>/main.test.bicep` for each scenario, starting with `defaults`.

**Conventions**
- Give every parameter and output a `@description`. Use `@allowed`, `@minLength` and similar only for limits Azure really has.
- Mark secrets with `@secure()`. Never output one.
- Prefer user-defined types to `object`, so callers get errors before deployment.
- Refer to resources by symbolic name rather than building ids or adding `dependsOn`.

**Checks, cheapest first**
1. `bicep format` and `bicep lint`, with warnings treated as failures.
2. `bicep build` on the module and each test.
3. `az deployment group validate`, then `az deployment group what-if`. Both need Azure sign-in.
4. Deploy, then run `what-if` again. It should show no change. What-if can report noise for some properties, so confirm a reported change is real before chasing it, and record noise in the evidence.
