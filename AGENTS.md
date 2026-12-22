# Working in this repository

This harness turns an idea into a pair of Azure modules, one Bicep and one Terraform, that meet a spec an engineer has approved.

## Rules

- Start with little context. Search for a skill when a task needs one, and do not read `skill-library/` wholesale.
- Every use case ships in both Bicep and Terraform, from the same spec.
- Check Azure Verified Modules before writing a resource by hand.
- Never record an engineer's approval on your own initiative. Propose it in a pull request; merging it is the approval.
- Never weaken a success criterion or a test to make a check pass. If a criterion is wrong, reopen the spec gate and say why.
- After three failed attempts at the same gate, stop and ask an engineer.
- This repository is public. Keep customer names, subscription and tenant ids, secrets and private designs out of it.
- Deploy only to the test subscription, and destroy what you create.

## Finding a skill

```
python3 harness/skills.py find "what you are about to do"
```

It prints the best matches and their paths. Read only those that fit.

## Gates

| Gate | Decided by | Needs |
| --- | --- | --- |
| brief | Engineer | `brief.md` |
| spec | Engineer | `spec.md` and `criteria.json`, which are then locked |
| build | Checks | Both modules |
| prove | Checks | Passing evidence for every criterion, in both languages |
| release | Engineer | A version number |

`python3 harness/gate.py status <use-case>` shows where a use case stands. The `run-gate` skill explains how to move it on.

## Where things live

- `use-cases/<id>/`: brief, spec, criteria, gate state and evidence. Resume work from here, not from an earlier conversation.
- `modules/<id>/bicep/` and `modules/<id>/terraform/`: the modules.
- `skill-library/`: skills found by search.
- `harness/`: the scripts. Python standard library only.
- `setup/`: one-time steps an engineer runs in Azure.
- `docs/decisions/`: why things are the way they are.

## Subagents

Give a subagent the use case's path and one job. It finds its own skills. It returns a summary of under 200 words with paths to its evidence, not file contents.

## Before you open a pull request

```
python3 harness/check.py
```
