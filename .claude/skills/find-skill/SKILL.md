---
name: find-skill
description: Search the skill library for guidance on Bicep, Terraform, Azure services, pipelines or testing. Use before starting any specialised task, or when you are missing know-how.
---
1. Run `python3 harness/skills.py find "<task in plain words>"`. Name the language and the Azure service if you know them.
2. Read the `SKILL.md` of each match that fits. Skip the rest. Open its reference files only when it tells you to.
3. If nothing fits, try once more with different words.
4. If there is still nothing, carry on using official documentation. If the know-how will be needed again, read `skill-library/authoring/write-a-skill/SKILL.md` and propose a new skill in its own pull request.
