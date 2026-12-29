"""Estimate initial and route-specific reads for two unpacked Atlas versions.

Run with the legacy skill directory as the first argument and an optional
candidate skill directory as the second. No shell, network or project writes.
"""

import argparse
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def measure(root, task_routes, side):
    skill = (root / "SKILL.md").read_text(encoding="utf-8")
    interface = (root / "agents/interface.yaml").read_text(encoding="utf-8")
    _, frontmatter, body = skill.split("---\n", 2)

    def value(text, field):
        return json.loads(re.search(rf"^ *{field}: (.+)$", text, re.M)[1])

    dimensions = {
        "description": len(value(frontmatter, "description")),
        "body": len(body),
        "default_prompt": len(value(interface, "default_prompt")),
    }
    references = {}
    for family, route in task_routes.items():
        documents = {}
        for name in dict.fromkeys(route[side]):
            path = f"references/{name}.md"
            documents[path] = len((root / path).read_text(encoding="utf-8"))
        references[family] = {"files": documents, "characters": sum(documents.values())}
    return {"entry": dimensions, "estimated_references": references}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path, nargs="?", default=ROOT)
    args = parser.parse_args()
    fixtures = ROOT / "tests/fixtures/entry-tasks.json"
    task_routes = json.loads(fixtures.read_text(encoding="utf-8"))["routes"]
    results = {side: measure(root, task_routes, side) for side, root in vars(args).items()}
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
