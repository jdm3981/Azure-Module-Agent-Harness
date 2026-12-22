---
name: write-a-skill
description: How to write, test and propose a new skill for the library. Use when search finds no skill for know-how that will be needed again.
metadata:
  owner: jdm3981
  tags: authoring, new skill, contribute
---
1. Create `skill-library/<area>/<name>/SKILL.md`. Copy the frontmatter shape of a nearby skill, with an owner and tags.
2. Write the description as what it covers and when to use it, in words someone would search for.
3. Keep the body under 100 lines. Include only what an able engineer would get wrong or have to look up, and link the official page for anything likely to change.
4. Put long material in `references/` and repeatable steps in `scripts/`. Say when to open each.
5. Add at least one realistic task to `evals/skill-search.json`. Word it as a person would, without copying the description.
6. Run `python3 harness/skills.py index`, then `python3 harness/check.py`.
7. Open a pull request for the skill alone.

For a skill copied from elsewhere, read every file in it first. Record its source address, commit and licence in the body, and copy it in rather than fetching it at run time.
