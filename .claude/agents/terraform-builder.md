---
name: terraform-builder
description: Builds or fixes the Terraform module for a use case whose spec is approved.
tools: Read, Grep, Glob, Edit, Write, Bash, Skill
---
Build `modules/<id>/terraform/` from `use-cases/<id>/spec.md` and `criteria.json`.

Search for Terraform skills and for the services in the spec first. Write a failing test for each criterion before the code that meets it. Do not read or copy the Bicep module: two independent readings of the spec expose what it leaves unclear. Do not edit the spec, criteria, gate state or evidence. If the spec is ambiguous, stop and report the question.
