# Azure Module Agent Harness

An agent harness for turning an idea into tested Bicep and Terraform modules for Azure, through a gated process that engineers control.

Agents start with a short set of rules and search for the skills a task needs, so their starting context stays small.

## How a use case moves

1. **Brief:** an engineer and an agent agree the problem and scope.
2. **Spec:** they agree inputs, outputs and success criteria. Approval locks them.
3. **Build:** the agent writes a Bicep and a Terraform module.
4. **Prove:** both are deployed to a test subscription and checked against every criterion.
5. **Release:** a separate agent reviews, then an engineer approves.

Engineers approve the brief, spec and release by merging a pull request.

## Try it

You need Python 3.12 or later, and nothing else.

```
python3 harness/skills.py find "stop storage being public"
python3 harness/gate.py new my-idea "My idea"
python3 harness/gate.py status my-idea
python3 harness/check.py
```

## What works today

Skill search, gate tracking, the locked spec and the starting context limit are in place and run on every pull request.

Read-only sign-in to Azure needs the one-time steps in `setup/README.md`.

Still to come: module linting and live tests, a check that the two modules' interfaces match, and Azure DevOps Pipelines. Until live tests run in a pipeline, evidence for the prove gate is written by an agent, so an engineer should check it before release.

`AGENTS.md` holds the rules agents follow. `docs/decisions/` explains the main choices.
