---
name: write-spec
description: Turn an idea into a brief, then a spec with testable success criteria, by working through it with an engineer. Use for a new module or accelerator idea, or to revise a spec.
---
Work with the engineer. Ask one question at a time, only when the answer would change the design, and offer a recommended answer.

**Brief (`brief.md`)**
1. Agree the problem, who has it, what is in scope and what is not.
2. Search for skills on the services involved. Look for an existing Azure Verified Module, and record what you found.
3. Stop for the engineer's approval before writing the spec.

**Spec (`spec.md`)**
1. Describe inputs, outputs, defaults and behaviour without naming a language.
2. Default to the secure choice. List every exception with its reason.
3. Record any difference between Bicep and Terraform that can't be avoided.

**Success criteria (`criteria.json`)**
- Each criterion is one observable fact, with an id, a statement and how it is checked: `static`, `live` or `review`.
- Good: "A request from the public internet to the blob endpoint is refused." Poor: "The module is secure."
- Cover the default deployment, a second deployment that changes nothing, each security default, and clean removal.
