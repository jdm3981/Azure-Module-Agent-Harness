"""Track a use case through its gates.

    python3 harness/gate.py new storage-private "Storage account with private endpoint"
    python3 harness/gate.py status storage-private
    python3 harness/gate.py pass storage-private brief
    python3 harness/gate.py reopen storage-private spec
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GATES = ["brief", "spec", "build", "prove", "release"]
ENGINEER_GATES = {"brief", "spec", "release"}
LOCKED_FILES = ["spec.md", "criteria.json"]
LANGUAGES = {"bicep": "main.bicep", "terraform": "main.tf"}
CHECK_TYPES = {"static", "live", "review"}


class GateError(Exception):
    pass


def case_dir(root, case):
    return root / "use-cases" / case


def load_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise GateError(f"{path} is missing") from None
    except json.JSONDecodeError as error:
        raise GateError(f"{path} is not valid JSON: {error}") from None


def load_state(root, case):
    state = load_json(case_dir(root, case) / "state.json")
    passed = state.get("passed")
    if not isinstance(passed, list) or passed != GATES[: len(passed)]:
        raise GateError(f"{case}: gates must pass in order: {', '.join(GATES)}")
    return state


def save_state(root, case, state):
    path = case_dir(root, case) / "state.json"
    path.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")


def spec_hash(root, case):
    digest = hashlib.sha256()
    for name in LOCKED_FILES:
        path = case_dir(root, case) / name
        if not path.is_file():
            raise GateError(f"{path} is missing")
        # Compare text, so a checkout that changes line endings does not break the lock.
        digest.update(path.read_text(encoding="utf-8").encode("utf-8") + b"\0")
    return digest.hexdigest()


def modules_hash(root, case):
    """Fingerprint both modules, so evidence can't outlive the code it was gathered from."""
    digest = hashlib.sha256()
    folder = root / "modules" / case
    for path in sorted(p for p in folder.rglob("*") if p.is_file() and ".terraform" not in p.parts):
        digest.update(path.relative_to(folder).as_posix().encode("utf-8") + b"\0")
        digest.update(path.read_bytes().replace(b"\r\n", b"\n") + b"\0")
    return digest.hexdigest()


def empty_sections(path):
    """Return the headings in a document that have nothing under them."""
    if not path.is_file():
        raise GateError(f"{path} is missing")
    sections = re.split(r"^## +(.+)$", path.read_text(encoding="utf-8"), flags=re.MULTILINE)
    empty = []
    for heading, body in zip(sections[1::2], sections[2::2]):
        rows = [line for line in body.splitlines() if line.strip()]
        if not rows or (rows[0].startswith("|") and len(rows) < 3):
            empty.append(heading.strip())
    return empty


def check_document(path):
    empty = empty_sections(path)
    if empty:
        raise GateError(f"{path.name} has empty sections: {', '.join(empty)}")


def load_criteria(root, case):
    criteria = load_json(case_dir(root, case) / "criteria.json").get("criteria")
    if not criteria:
        raise GateError(f"{case}: criteria.json has no criteria")
    ids = [item.get("id") for item in criteria]
    if not all(ids) or len(set(ids)) != len(ids):
        raise GateError(f"{case}: every criterion needs its own id")
    for item in criteria:
        if not item.get("statement") or item.get("check") not in CHECK_TYPES:
            raise GateError(f"{case}: {item['id']} needs a statement and a check of {', '.join(sorted(CHECK_TYPES))}")
    return criteria


def check_brief(root, case, state):
    check_document(case_dir(root, case) / "brief.md")


def check_spec(root, case, state):
    check_document(case_dir(root, case) / "spec.md")
    load_criteria(root, case)
    if state.get("spec_hash") != spec_hash(root, case):
        raise GateError(f"{case}: the spec or criteria changed after approval. Reopen the spec gate.")


def check_build(root, case, state):
    for language, filename in LANGUAGES.items():
        path = root / "modules" / case / language / filename
        if not path.is_file():
            raise GateError(f"{case}: modules/{case}/{language}/{filename} is missing")


def check_prove(root, case, state):
    wanted = {item["id"] for item in load_criteria(root, case)}
    for language in LANGUAGES:
        results = load_json(case_dir(root, case) / "evidence" / f"{language}.json").get("results", {})
        failing = sorted(
            name
            for name in wanted
            if results.get(name, {}).get("result") != "pass" or not results[name].get("evidence")
        )
        if failing:
            raise GateError(f"{case}: {language} has no passing evidence for {', '.join(failing)}")
    if state.get("modules_hash") != modules_hash(root, case):
        raise GateError(f"{case}: the modules changed after they were tested. Reopen the build gate.")


def check_release(root, case, state):
    if not re.fullmatch(r"\d+\.\d+\.\d+", state.get("version") or ""):
        raise GateError(f"{case}: release needs a version such as 1.0.0")


CHECKS = {
    "brief": check_brief,
    "spec": check_spec,
    "build": check_build,
    "prove": check_prove,
    "release": check_release,
}


def check_case(root, case):
    """Raise GateError unless every gate recorded as passed still holds."""
    state = load_state(root, case)
    for gate in state["passed"]:
        CHECKS[gate](root, case, state)
    return state


def check_transition(case, before, after):
    """Compare a use case with the approved branch. `before` is None for a new one."""
    old = before["passed"] if before else []
    new = after["passed"]
    for gate in new[len(old) :]:
        position = GATES.index(gate)
        if gate in ENGINEER_GATES and position > len(old):
            raise GateError(f"{case}: {gate} needs its own pull request, after {GATES[position - 1]} is on main")
    if "spec" in old and "spec" in new and before["spec_hash"] != after["spec_hash"]:
        raise GateError(f"{case}: the approved spec changed. Reopen the spec gate, then approve it separately.")
    if "release" in old and "release" in new:
        if any(before[key] != after[key] for key in ("version", "modules_hash")):
            raise GateError(f"{case}: a released module changed. Reopen its gates, then release it separately.")


def state_at(root, revision, case):
    path = f"use-cases/{case}/state.json"
    listed = subprocess.run(
        ["git", "ls-tree", "--name-only", revision, "--", path], cwd=root, capture_output=True, text=True
    )
    if listed.returncode:
        raise GateError(f"can't read {revision}: {listed.stderr.strip()}")
    if not listed.stdout.strip():
        return None
    shown = subprocess.run(
        ["git", "show", f"{revision}:{path}"], cwd=root, capture_output=True, text=True, check=True
    )
    return json.loads(shown.stdout)


def all_cases(root):
    return sorted(p.name for p in (root / "use-cases").iterdir() if p.is_dir() and not p.name.startswith("_"))


def new_case(root, case, title):
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", case):
        raise GateError("the id must be lower-case words joined by hyphens")
    target = case_dir(root, case)
    if target.exists():
        raise GateError(f"{case} already exists")
    target.mkdir(parents=True)
    for source in sorted((root / "use-cases" / "_template").iterdir()):
        text = source.read_text(encoding="utf-8").replace("{title}", title)
        (target / source.name).write_text(text, encoding="utf-8")
    save_state(root, case, {"title": title, "passed": [], "spec_hash": None, "modules_hash": None, "version": None})


def pass_gate(root, case, gate, version=None):
    state = check_case(root, case)
    if len(state["passed"]) == len(GATES):
        raise GateError(f"{case} has passed every gate")
    expected = GATES[len(state["passed"])]
    if gate != expected:
        raise GateError(f"{case}: the next gate is {expected}, not {gate}")
    if gate == "spec":
        state["spec_hash"] = spec_hash(root, case)
    if gate == "prove":
        state["modules_hash"] = modules_hash(root, case)
    if gate == "release":
        state["version"] = version
    CHECKS[gate](root, case, state)
    state["passed"].append(gate)
    save_state(root, case, state)


def reopen_gate(root, case, gate):
    state = load_state(root, case)
    if gate not in state["passed"]:
        raise GateError(f"{case}: {gate} has not passed")
    state["passed"] = state["passed"][: GATES.index(gate)]
    if "spec" not in state["passed"]:
        state["spec_hash"] = None
    if "prove" not in state["passed"]:
        state["modules_hash"] = None
    state["version"] = None
    save_state(root, case, state)


def main():
    parser = argparse.ArgumentParser(description="Track a use case through its gates.")
    commands = parser.add_subparsers(dest="command", required=True)
    new = commands.add_parser("new", help="start a use case")
    new.add_argument("case")
    new.add_argument("title")
    status = commands.add_parser("status", help="show where a use case stands")
    status.add_argument("case")
    for name in ("pass", "reopen"):
        command = commands.add_parser(name)
        command.add_argument("case")
        command.add_argument("gate", choices=GATES)
        if name == "pass":
            command.add_argument("--version")
    args = parser.parse_args()

    try:
        if args.command == "new":
            new_case(ROOT, args.case, args.title)
            print(f"Created use-cases/{args.case}. Next: write brief.md.")
        elif args.command == "status":
            state = check_case(ROOT, args.case)
            for gate in GATES:
                owner = "engineer" if gate in ENGINEER_GATES else "checks"
                print(f"{'passed' if gate in state['passed'] else 'open':7} {gate} ({owner})")
        elif args.command == "pass":
            pass_gate(ROOT, args.case, args.gate, args.version)
            note = " It counts once an engineer merges it." if args.gate in ENGINEER_GATES else ""
            print(f"Recorded {args.gate} for {args.case}.{note}")
        else:
            reopen_gate(ROOT, args.case, args.gate)
            print(f"Reopened {args.gate} for {args.case}, and every gate after it.")
    except GateError as error:
        sys.exit(str(error))


if __name__ == "__main__":
    main()
