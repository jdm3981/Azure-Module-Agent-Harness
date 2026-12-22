---
name: run-gate
description: Check or advance a use case's gate (brief, spec, build, prove, release). Use when starting a use case, finishing a stage, or when a gate check fails.
---
**Start a use case:** `python3 harness/gate.py new <id> "<title>"`. The id is lower-case words joined by hyphens.

**See where it stands:** `python3 harness/gate.py status <id>`.

**Move it on:** `python3 harness/gate.py pass <id> <gate>`. The command refuses if the gate's needs are not met. Fix the cause, not the check.

- `brief`, `spec` and `release` belong to an engineer. Run `pass` for them only when an engineer has asked you to propose the approval. Put it in a pull request; it counts once that is merged. Each one needs its own pull request, after the gate before it is on `main`.
- `build` and `prove` are decided by checks and can share a pull request.
- For `release`, add `--version 1.0.0`.

**Change an approved spec:** `python3 harness/gate.py reopen <id> spec`. This clears the spec gate and everything after it. Explain the reason in the pull request.

**Change a tested or released module:** `python3 harness/gate.py reopen <id> build`, then build and prove it again. A new release needs its own pull request after the reopened gates are on `main`.
