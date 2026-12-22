import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "harness"))

import azure_check
import gate
import skills


class SkillTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root)

    def add(self, folder, text):
        path = self.root / "skill-library" / folder / "SKILL.md"
        path.parent.mkdir(parents=True)
        path.write_text(text, encoding="utf-8")

    def test_reads_nested_metadata_and_colons_in_values(self):
        self.add("a", "---\nname: a\ndescription: Use: always\nmetadata:\n  owner: me\n  tags: x, y\n---\nBody")
        entries, problems = skills.build_index(self.root / "skill-library")
        self.assertEqual(problems, [])
        self.assertEqual(entries[0]["description"], "Use: always")
        self.assertEqual(entries[0]["tags"], ["x", "y"])

    def test_reports_a_name_that_does_not_match_and_a_missing_owner(self):
        self.add("a", "---\nname: b\ndescription: d\n---\n")
        _, problems = skills.build_index(self.root / "skill-library")
        self.assertEqual(len(problems), 2)

    def test_search_returns_nothing_when_no_word_matches(self):
        entries = [{"name": "a", "description": "storage", "tags": [], "path": "a"}]
        self.assertEqual(skills.search(entries, "kubernetes"), [])


class AzureCheckTests(unittest.TestCase):
    def test_reader_is_read_only(self):
        self.assertEqual(azure_check.write_actions([{"actions": ["*/read"], "dataActions": []}]), [])

    def test_anything_more_is_reported(self):
        permissions = [{"actions": ["*/read"]}, {"actions": ["*"], "dataActions": ["Microsoft.Storage/x/write"]}]
        self.assertEqual(azure_check.write_actions(permissions), ["*", "Microsoft.Storage/x/write"])


class GateTests(unittest.TestCase):
    case = "demo"

    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root)
        shutil.copytree(ROOT / "use-cases" / "_template", self.root / "use-cases" / "_template")
        gate.new_case(self.root, self.case, "Demo")
        self.dir = self.root / "use-cases" / self.case

    def fill(self, name):
        path = self.dir / name
        text = path.read_text(encoding="utf-8")
        text = text.replace("| --- |\n", "| --- |\n| x | x | x |\n")
        path.write_text("\n".join(f"{l}\nText" if l.startswith("## ") else l for l in text.split("\n")), "utf-8")

    def write(self, path, text="x"):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def evidence(self, language, result="pass", evidence="log"):
        results = {"C1": {"result": result, "evidence": evidence}}
        self.write(self.dir / "evidence" / f"{language}.json", json.dumps({"results": results}))

    def advance(self, *gates):
        for name in gates:
            if name == "brief":
                self.fill("brief.md")
            if name == "spec":
                self.fill("spec.md")
                criteria = [{"id": "C1", "statement": "It deploys", "check": "live"}]
                self.write(self.dir / "criteria.json", json.dumps({"criteria": criteria}))
            if name == "build":
                self.write(self.root / "modules/demo/bicep/main.bicep")
                self.write(self.root / "modules/demo/terraform/main.tf")
            if name == "prove":
                self.evidence("bicep")
                self.evidence("terraform")
            gate.pass_gate(self.root, self.case, name, "1.0.0")

    def state(self):
        return gate.load_state(self.root, self.case)

    def test_full_run(self):
        self.advance(*gate.GATES)
        self.assertEqual(gate.check_case(self.root, self.case)["passed"], gate.GATES)
        with self.assertRaisesRegex(gate.GateError, "every gate"):
            gate.pass_gate(self.root, self.case, "release", "1.0.1")

    def test_empty_brief_is_refused(self):
        with self.assertRaisesRegex(gate.GateError, "empty sections"):
            gate.pass_gate(self.root, self.case, "brief")

    def test_gates_cannot_be_skipped(self):
        self.advance("brief")
        with self.assertRaisesRegex(gate.GateError, "next gate is spec"):
            gate.pass_gate(self.root, self.case, "build")

    def test_changing_an_approved_criterion_is_caught(self):
        self.advance("brief", "spec")
        self.write(self.dir / "criteria.json", json.dumps(
            {"criteria": [{"id": "C1", "statement": "Weaker", "check": "review"}]}))
        with self.assertRaisesRegex(gate.GateError, "changed after approval"):
            gate.check_case(self.root, self.case)

    def test_one_language_is_not_enough(self):
        self.advance("brief", "spec")
        self.write(self.root / "modules/demo/bicep/main.bicep")
        with self.assertRaisesRegex(gate.GateError, "terraform/main.tf"):
            gate.pass_gate(self.root, self.case, "build")

    def test_untested_or_unevidenced_criteria_do_not_prove(self):
        self.advance("brief", "spec", "build")
        self.evidence("bicep")
        for result, evidence in (("not-run", "log"), ("pass", "")):
            self.evidence("terraform", result, evidence)
            with self.assertRaisesRegex(gate.GateError, "terraform has no passing evidence"):
                gate.pass_gate(self.root, self.case, "prove")

    def test_changing_a_tested_module_is_caught(self):
        self.advance("brief", "spec", "build", "prove")
        self.write(self.root / "modules/demo/terraform/main.tf", "changed")
        with self.assertRaisesRegex(gate.GateError, "changed after they were tested"):
            gate.check_case(self.root, self.case)

    def test_a_new_release_cannot_replace_an_old_one_in_one_step(self):
        before = {"passed": gate.GATES, "spec_hash": "a", "modules_hash": "a", "version": "1.0.0"}
        with self.assertRaisesRegex(gate.GateError, "released module changed"):
            gate.check_transition("demo", before, {**before, "modules_hash": "b", "version": "1.1.0"})

    def test_reopening_clears_later_gates(self):
        self.advance("brief", "spec", "build")
        gate.reopen_gate(self.root, self.case, "spec")
        self.assertEqual(self.state()["passed"], ["brief"])
        self.assertIsNone(self.state()["spec_hash"])

    def test_engineer_gates_need_their_own_pull_request(self):
        def state(*passed):
            return {"passed": list(passed), "spec_hash": "a"}

        gate.check_transition("demo", None, state("brief"))
        gate.check_transition("demo", state("brief", "spec"), state("brief", "spec", "build", "prove"))
        with self.assertRaisesRegex(gate.GateError, "spec needs its own"):
            gate.check_transition("demo", None, state("brief", "spec"))
        with self.assertRaisesRegex(gate.GateError, "release needs its own"):
            gate.check_transition("demo", state("brief", "spec", "build"), state(*gate.GATES))

    def test_relocking_a_changed_spec_is_caught(self):
        before = {"passed": ["brief", "spec"], "spec_hash": "a"}
        after = {"passed": ["brief", "spec"], "spec_hash": "b"}
        with self.assertRaisesRegex(gate.GateError, "approved spec changed"):
            gate.check_transition("demo", before, after)

    def test_state_is_read_from_a_revision(self):
        def git(*args):
            subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
                           cwd=self.root, check=True, capture_output=True)

        git("init")
        git("add", "use-cases/demo")
        git("-c", "commit.gpgsign=false", "commit", "-m", "x")
        self.advance("brief")
        self.assertEqual(gate.state_at(self.root, "HEAD", "demo")["passed"], [])
        self.assertIsNone(gate.state_at(self.root, "HEAD", "other"))
        with self.assertRaises(gate.GateError):
            gate.state_at(self.root, "no-such-revision", "demo")


if __name__ == "__main__":
    unittest.main()
