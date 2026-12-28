"""Public review instructions and isolated inputs. Model judgments belong to #227."""
import json
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
GUIDE = (ROOT / "references/review-prompt.md").read_text(encoding="utf-8")
PROMPT = GUIDE.split("```text\n", 1)[1].split("\n```", 1)[0]


class Review(unittest.TestCase):
    def test_review_is_visible_before_reading_the_guide(self):
        entry = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        description = re.search(r"^description: (.+)$", entry, re.M)[1]
        self.assertRegex(description, r"\breview\b")
        self.assertIn("独立复核", description)
        interface = (ROOT / "agents/interface.yaml").read_text(encoding="utf-8")
        self.assertIn("independent review", interface.lower())

    def test_standalone_route_and_reviewer_handoff(self):
        entry = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        workflow = entry.split("## Workflow")[1].split("### Colour branch")[0]
        self.assertRegex(workflow, r"(?i)review.*review-prompt\.md.*read-only")
        inputs = PROMPT.split("Inputs\n", 1)[1].split("\n\n", 1)[0]
        for field in ("Original task", "Keep", "Platform", "Initial state", "Screenshots",
                      "Contract", "Page source", "Run"):
            self.assertIn(f"- {field}:", inputs)
        self.assertIn("anti-slop.md#read-only-diagnosis", GUIDE)
        self.assertIn("anti-slop.md#keep-list", GUIDE)

    def test_evidence_check_precedes_the_unchanged_verdict_protocol(self):
        preflight, answer = PROMPT.split("Answer format", 1)
        self.assertIn("Unverified:", preflight)
        self.assertIn("without a verdict", preflight)
        self.assertIn("First word: ship, fix, or rebuild.", answer)
        self.assertIn("Keep:", answer.split("For colour review")[0])
        self.assertIn("at most five issues", answer)
        self.assertIn("three review rounds", GUIDE)
        self.assertIn("自检，非独立复核", GUIDE.split("## Recording the result")[1])
        self.assertIn("approved structure", GUIDE.split("## How to run it")[1].split("## Prompt")[0])

    def test_same_work_is_reviewed_against_different_tasks(self):
        tasks = cases()
        self.assertIn("lookup", tasks)
        self.assertEqual(tasks["lookup"]["files"], tasks["lesson"]["files"])
        self.assertNotEqual(tasks["lookup"]["prompt"], tasks["lesson"]["prompt"])
        for name, page in (("lookup", "index"), ("lesson", "index"), ("workshop", "workshop")):
            row = tasks[name]
            self.assertCountEqual([Path(p).name for p in row["files"]],
                                  [page + ".html", "notebook.css", "DESIGN.md"])
        for row in tasks.values():
            sources = [(ROOT / f).read_text(encoding="utf-8") for f in row["files"]]
            packet = "\n".join([row["prompt"], *sources])
            self.assertNotRegex(packet, r"(?i)\b(ship|fix|rebuild|unverified|slop_check)\b|#226")


def cases():
    rows = json.loads((ROOT / "evals/evals.json").read_text(encoding="utf-8"))["evals"]
    return {row["expected_output"].split("]", 1)[0].split(":", 1)[1]: row
            for row in rows if row["expected_output"].startswith("[#226:")}


class Evidence(unittest.TestCase):
    def test_compare_missing_observations_without_a_runnable_copy(self):
        tasks = cases()
        self.assertIn("both", tasks)
        for key in ("both", "image", "trace"):
            self.assertEqual(tasks[key]["prompt"], tasks["lookup"]["prompt"])
            self.assertEqual([Path(f).name for f in tasks[key]["files"]], ["DESIGN.md"])
        self.assertEqual(tasks["local"]["files"], tasks["lookup"]["files"])
        self.assertNotEqual(tasks["local"]["prompt"], tasks["lookup"]["prompt"])

    def test_native_task_uses_the_actual_window_bounds_without_web_images(self):
        tasks = cases()
        self.assertIn("window", tasks)
        window = tasks["window"]
        self.assertEqual([Path(f).name for f in window["files"]], ["main.rs"])
        source = (ROOT / window["files"][0]).read_text(encoding="utf-8")
        for width, height in ((880, 600), (800, 560)):
            self.assertIn(f"size(px({width}.), px({height}.))", source)
            self.assertIn(f"{width} × {height}", window["prompt"])
        self.assertIn("Add question 11:", GUIDE)
        self.assertIn("window at default size, window at minimum width", GUIDE)
        self.assertEqual(list(map(int, re.findall(r"^(\d+)\. ", PROMPT, re.M))), list(range(1, 11)))
