"""Classify observable Atlas entry reads in one local CLI JSONL trace on stdin.

Reports the strongest evidence only. Never echoes the prompt, commands or output.
An absent command is not proof of a miss on hosts with other ways to load skills.
"""

import json
import re
import sys


def classify(events):
    evidence = "unseen"
    for event in events:
        item = event.get("item", {})
        if event.get("type") != "item.completed" or item.get("type") != "command_execution":
            continue
        command = item["command"].replace("\\", "/").lower()
        if not re.search(r"(?<![\w-])design-atlas/skill\.md(?![\w.-])", command):
            continue
        # A compound shell command can print the entry and then fail elsewhere.
        output = item["aggregated_output"]
        if re.search(r"(?m)^(?:\d+[:-])?\s*name: design-atlas\s*$", output):
            return "header"
        if any(marker in output for marker in (
            "# design-atlas", "references/problem-index.md", "init/validate DESIGN.md",
        )):
            evidence = "excerpt"
        elif evidence == "unseen":
            evidence = "attempt"
    return evidence


if __name__ == "__main__":
    print(classify(json.loads(line) for line in sys.stdin.buffer if line.strip()))
