# 3. Keep agent-specific files thin

Status: proposed. Claude Code is the recommended agent, and the owner has not confirmed it yet.

Rules live in `AGENTS.md`, and gates and search are plain Python scripts that any agent can run. GitHub Copilot also reads skills from `.claude/skills/`. Moving to it would mean rewriting only `CLAUDE.md` and `.claude/agents/`.
