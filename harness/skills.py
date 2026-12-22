"""Index and search the skill library.

    python3 harness/skills.py find "private endpoint for storage"
    python3 harness/skills.py index
"""
import argparse
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIBRARY = ROOT / "skill-library"
INDEX = LIBRARY / "index.json"
EVALS = ROOT / "evals" / "skill-search.json"

STOP_WORDS = set(
    "a an and are as at be by can do does for from how i in into is it its my need of on or our "
    "so that the this to up use using want we what when which with you your".split()
)
FIELD_WEIGHTS = {"name": 3, "tags": 3, "description": 1}


def read_frontmatter(path):
    """Read the `key: value` lines of a SKILL.md, and one nested level such as metadata."""
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        raise ValueError(f"{path}: no frontmatter")
    fields, parent = {}, None
    for line in lines[1 : lines.index("---", 1)]:
        if not line.strip():
            continue
        key, separator, value = line.partition(":")
        if not separator:
            raise ValueError(f"{path}: can't read frontmatter line {line!r}")
        key, value = key.strip(), value.strip()
        if line[0].isspace() and parent is not None:
            fields[parent][key] = value
        elif value:
            fields[key], parent = value, None
        else:
            fields[key], parent = {}, key
    return fields


def skill_problems(path, fields):
    name, description = fields.get("name", ""), fields.get("description", "")
    problems = []
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name) or len(name) > 64:
        problems.append(f"{path}: name must be lower-case words joined by hyphens, 64 characters at most")
    if name != path.parent.name:
        problems.append(f"{path}: name must match its folder, {path.parent.name}")
    if not description or len(description) > 1024:
        problems.append(f"{path}: description must have 1 to 1024 characters")
    return problems


def build_index(library=LIBRARY):
    """Return (entries, problems) for every skill in the library."""
    entries, problems, seen = [], [], set()
    for path in sorted(library.rglob("SKILL.md")):
        try:
            fields = read_frontmatter(path)
        except ValueError as error:
            problems.append(str(error))
            continue
        problems += skill_problems(path, fields)
        metadata = fields.get("metadata") or {}
        if not metadata.get("owner"):
            problems.append(f"{path}: metadata.owner is missing")
        name = fields.get("name", "")
        if name in seen:
            problems.append(f"{path}: the name {name} is already used")
        seen.add(name)
        entries.append(
            {
                "name": name,
                "description": fields.get("description", ""),
                "tags": [tag.strip() for tag in metadata.get("tags", "").split(",") if tag.strip()],
                "path": path.relative_to(library.parent).as_posix(),
            }
        )
    return entries, problems


def render_index(entries):
    return json.dumps(entries, indent=2) + "\n"


def words(text):
    found = []
    for word in re.findall(r"[a-z0-9]+", text.lower()):
        if word in STOP_WORDS:
            continue
        found.append(word[:-1] if len(word) > 3 and word.endswith("s") and not word.endswith("ss") else word)
    return found


def search(entries, query, limit=3):
    """Rank entries by the query words they contain. Rare words count for more."""
    fields = [
        {
            "name": set(words(entry["name"])),
            "tags": set(words(" ".join(entry["tags"]))),
            "description": set(words(entry["description"])),
        }
        for entry in entries
    ]
    scores = [0.0] * len(entries)
    for word in set(words(query)):
        matches = [i for i, field in enumerate(fields) if any(word in text for text in field.values())]
        if not matches:
            continue
        rarity = math.log(1 + len(entries) / len(matches))
        for i in matches:
            scores[i] += rarity * sum(w for name, w in FIELD_WEIGHTS.items() if word in fields[i][name])
    ranked = sorted((i for i in range(len(entries)) if scores[i]), key=lambda i: (-scores[i], entries[i]["name"]))
    return [entries[i] for i in ranked[:limit]]


def main():
    parser = argparse.ArgumentParser(description="Index and search the skill library.")
    commands = parser.add_subparsers(dest="command", required=True)
    find = commands.add_parser("find", help="show the best matches for a task")
    find.add_argument("query", nargs="+")
    find.add_argument("--limit", type=int, default=3)
    commands.add_parser("index", help="rebuild the index")
    args = parser.parse_args()

    if args.command == "index":
        entries, problems = build_index()
        if problems:
            sys.exit("\n".join(problems))
        INDEX.write_text(render_index(entries), encoding="utf-8")
        print(f"Indexed {len(entries)} skills")
        return

    entries = json.loads(INDEX.read_text(encoding="utf-8"))
    matches = search(entries, " ".join(args.query), args.limit)
    if not matches:
        print("No matching skill. Try other words.")
    for match in matches:
        print(f"{match['name']}: {match['description']}\n  {match['path']}")


if __name__ == "__main__":
    main()
