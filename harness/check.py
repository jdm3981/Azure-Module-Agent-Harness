"""Run every harness check. Used on a laptop and in both pipelines.

    python3 harness/check.py
    python3 harness/check.py --base origin/main
"""
import argparse
import json
import sys
import unittest

import gate
import skills

CONTEXT_LIMIT = 5000
SEARCH_TARGET = 0.9


def starting_context(root=skills.ROOT):
    """Estimate, at four characters a token, what our own files add before any work starts."""
    parts = {name: (root / name).read_text(encoding="utf-8") for name in ("CLAUDE.md", "AGENTS.md")}
    listed = sorted((root / ".claude" / "skills").glob("*/SKILL.md"))
    listed += sorted((root / ".claude" / "agents").glob("*.md"))
    for path in listed:
        fields = skills.read_frontmatter(path)
        parts[path.relative_to(root).as_posix()] = f"{fields['name']}: {fields['description']}"
    return {name: len(text) // 4 for name, text in parts.items()}


def check_context():
    sizes = starting_context()
    total = sum(sizes.values())
    print(f"Starting context: about {total} of {CONTEXT_LIMIT} tokens")
    if total > CONTEXT_LIMIT:
        largest = max(sizes, key=sizes.get)
        return [f"starting context is over its limit; the largest part is {largest}"]
    return []


def check_skills():
    entries, problems = skills.build_index()
    for path in sorted((skills.ROOT / ".claude" / "skills").glob("*/SKILL.md")):
        problems += skills.skill_problems(path, skills.read_frontmatter(path))
    if not skills.INDEX.is_file() or skills.INDEX.read_text(encoding="utf-8") != skills.render_index(entries):
        problems.append("the skill index is out of date; run python3 harness/skills.py index")

    tasks = json.loads(skills.EVALS.read_text(encoding="utf-8"))
    names = {entry["name"] for entry in entries}
    tested = {task["skill"] for task in tasks}
    problems += [f"{name} has no test task in evals/skill-search.json" for name in sorted(names - tested)]
    problems += [f"evals/skill-search.json names a missing skill, {name}" for name in sorted(tested - names)]

    missed = [t for t in tasks if t["skill"] not in [m["name"] for m in skills.search(entries, t["task"])]]
    found = len(tasks) - len(missed)
    print(f"Skill search: the right skill is in the top 3 for {found} of {len(tasks)} tasks")
    for task in missed:
        print(f"  missed {task['skill']}: {task['task']}")
    if found < SEARCH_TARGET * len(tasks):
        problems.append(f"skill search is below its target of {SEARCH_TARGET:.0%}")
    return problems


def check_gates(base):
    problems = []
    cases = gate.all_cases(gate.ROOT)
    for case in cases:
        try:
            state = gate.check_case(gate.ROOT, case)
            if base:
                gate.check_transition(case, gate.state_at(gate.ROOT, base, case), state)
        except gate.GateError as error:
            problems.append(str(error))
    print(f"Gates: {len(cases)} use cases checked")
    return problems


def main():
    parser = argparse.ArgumentParser(description="Run every harness check.")
    parser.add_argument("--base", help="approved revision to compare gates with, such as origin/main")
    args = parser.parse_args()

    problems = check_context() + check_skills() + check_gates(args.base)
    suite = unittest.defaultTestLoader.discover(str(skills.ROOT / "tests"))
    if not unittest.TextTestRunner(verbosity=1).run(suite).wasSuccessful():
        problems.append("unit tests failed")
    if problems:
        sys.exit("\nProblems:\n" + "\n".join(f"- {problem}" for problem in problems))
    print("All checks passed")


if __name__ == "__main__":
    main()
