---
name: shared-pipeline-logic
description: Keep GitHub Actions and Azure DevOps Pipelines equivalent by putting the logic in shared scripts. Use when adding or changing a pipeline step in either system.
metadata:
  owner: jdm3981
  tags: ci, yaml, github actions, azure pipelines, workflow, parity
---
- Put build, test and deploy logic in a script under `harness/`. The YAML checks out the code, signs in, calls the script and publishes results.
- Pass inputs as arguments or environment variables with the same names in both systems. Scripts must not read `GITHUB_*` or `BUILD_*` variables.
- Exit non-zero on failure, and write results to a file rather than relying on log formats.
- Make each script runnable on a laptop with the same command.
- Pin outside actions to a commit, and tools to a version, in one place both systems read.
- When a step changes, change both YAML files in the same pull request.
- GitHub Actions runs on each pull request. Azure DevOps runs before a release, because its free plan has 1,800 minutes a month and 60 minutes a job.
