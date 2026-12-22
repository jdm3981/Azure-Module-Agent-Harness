# 2. Skills are found by search

Agents list the description of every installed skill in their starting context. A library of a hundred skills would fill it before work began.

Only three core skills are installed, in `.claude/skills/`. The rest sit in `skill-library/`, and `harness/skills.py find` returns the best few. `harness/check.py` fails if our own starting context passes 5,000 estimated tokens.

Cost: a skill that search misses is never used. Each one therefore needs a test task in `evals/skill-search.json`.
