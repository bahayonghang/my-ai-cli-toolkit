#!/usr/bin/env python3
"""Release 1.0.0 Library-tier hygiene, routing, evals, reports, and zero-exemption privacy tests (Seam B, #163)."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

from _helpers import SKILL_DIR, parse_frontmatter

REPO_ROOT = SKILL_DIR.parents[2]
SKILLS_ROOT = REPO_ROOT / "skills"

# Zero-exemption privacy & credential scan patterns (applied to every file under SKILL_DIR)
USER_PATH_PATTERNS = (
    re.compile(r"(?<![A-Za-z0-9_])[A-Za-z]:[/\\]Users[/\\][^/\\\s\"'<>|]+", re.IGNORECASE),
    re.compile(r"(?<![A-Za-z0-9_:/])/Users/[A-Za-z0-9._-]+(?:/|[\s\"'<>]|$)"),
    re.compile(r"(?<![A-Za-z0-9_:/])/home/[A-Za-z0-9._-]+(?:/|[\s\"'<>]|$)"),
)
SECRET_LITERAL_PATTERNS = (
    re.compile(r"\bsk-(?:proj-|live|test)?[A-Za-z0-9_-]{20,}\b"),
    re.compile(r"\bghp_[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\bAIza[0-9A-Za-z_-]{30,}\b"),
    re.compile(r"\bxox[baprs]-[0-9A-Za-z-]{15,}\b"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
)

NEIGHBOR_SKILLS = {
    "touying": SKILLS_ROOT / "docs-writing-publishing" / "touying" / "SKILL.md",
    "html-artifact": SKILLS_ROOT / "development-workflows" / "html-artifact" / "SKILL.md",
    "academic-figure": SKILLS_ROOT / "academic-research-tools" / "academic-figure" / "SKILL.md",
    "academic-diagram-prompt": SKILLS_ROOT / "academic-research-tools" / "academic-diagram-prompt" / "SKILL.md",
}


class TestRelease100Contract(unittest.TestCase):
    def test_single_root_skill_md_all_markdown_links_and_skill_dir_script_hygiene(self) -> None:
        # 1. Exactly one SKILL.md at package root (no nested SKILL.md polluting discovery)
        skill_mds = [p for p in SKILL_DIR.rglob("SKILL.md") if p.is_file()]
        self.assertEqual(skill_mds, [SKILL_DIR / "SKILL.md"], f"Unexpected nested SKILL.md: {skill_mds}")

        # 2. Check all Markdown files for reachable local links and <skill-dir> script conventions
        md_files = sorted(p for p in SKILL_DIR.rglob("*.md") if p.is_file())
        self.assertGreaterEqual(len(md_files), 14, "Expected SKILL.md, README.md, references, and reports")

        broken_links: list[str] = []
        bad_script_calls: list[str] = []
        md_link_re = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
        backtick_rel_re = re.compile(
            r"(?:^|[\s\"'(])(?:<skill-dir>/)?((?:README\.md|(?:references|scripts|assets|evals|agents|reports)/[^\s\"'`),]+))"
        )

        for md_path in md_files:
            rel_doc = md_path.relative_to(SKILL_DIR).as_posix()
            text = md_path.read_text(encoding="utf-8")
            without_fences = re.sub(r"````[\s\S]*?````|```[\s\S]*?```", "", text)

            # Reject $SKILL_DIR or bare relative `python scripts/...` in docs
            if "$SKILL_DIR" in text:
                bad_script_calls.append(f"{rel_doc}: contains unexpanded $SKILL_DIR")
            if re.search(r"(?:python|python3|py\s+-3)\s+[\"']?scripts/", text):
                bad_script_calls.append(f"{rel_doc}: invokes bare relative scripts/ path")

            # Verify standard Markdown [label](target) local links
            for m in md_link_re.finditer(without_fences):
                target = m.group(1).strip().split("#", 1)[0].strip()
                if not target or target.startswith(("http://", "https://", "mailto:")):
                    continue
                resolved = (md_path.parent / target).resolve()
                if not resolved.exists():
                    broken_links.append(f"{rel_doc} -> {target}")

            # Verify backticked skill-relative file references (skip glob placeholders like *.md)
            for span in re.finditer(r"`([^`\n]+)`", without_fences):
                for m in backtick_rel_re.finditer(span.group(1)):
                    rel = m.group(1).rstrip(".,;:")
                    if "*" in rel or "<" in rel:
                        continue
                    if not (SKILL_DIR / rel).exists():
                        broken_links.append(f"{rel_doc} -> `{rel}`")

        self.assertEqual(bad_script_calls, [], f"Script path convention violations: {bad_script_calls}")
        self.assertEqual(broken_links, [], f"Broken local Markdown links: {broken_links}")

    def test_zero_exemption_full_package_privacy_path_and_credential_scan(self) -> None:
        hits: list[str] = []
        scanned = 0
        for path in sorted(SKILL_DIR.rglob("*")):
            if not path.is_file() or "__pycache__" in path.parts or path.suffix == ".pyc":
                continue
            scanned += 1
            rel = path.relative_to(SKILL_DIR).as_posix()
            try:
                content = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            for pat in USER_PATH_PATTERNS:
                for m in pat.finditer(content):
                    hits.append(f"{rel}: host user path match {m.group(0)!r}")
            for pat in SECRET_LITERAL_PATTERNS:
                for m in pat.finditer(content):
                    hits.append(f"{rel}: secret literal match")
        self.assertGreaterEqual(scanned, 25, "Expected full package files to be scanned")
        self.assertEqual(hits, [], f"Zero-exemption privacy/path scan failed:\n" + "\n".join(hits))

    def test_readme_product_page_complete_and_honest(self) -> None:
        readme = SKILL_DIR / "README.md"
        self.assertTrue(readme.is_file(), "README.md missing")
        text = readme.read_text(encoding="utf-8")
        for required in (
            "code-video",
            "plan",
            "build",
            "prompt",
            "review",
            "Metal",
            "Vulkan",
            "WebGL2",
            "Canvas 2D",
            "astra",
            "neon",
            "opus",
            "generic",
            "no_python_exec",
            "manual checklist only",
            "no_local_render_toolchain",
            "5 GB",
            "10 GB",
            "20 GB",
            "31 GB",
            "Troubleshooting",
            "missing evidence",
            "<skill-dir>/scripts/code_video_cli.py",
        ):
            self.assertIn(required, text, f"README.md missing required token '{required}'")

    def test_evals_and_trigger_cases_complete_and_neighbor_routes_valid(self) -> None:
        evals_payload = json.loads((SKILL_DIR / "evals" / "evals.json").read_text(encoding="utf-8"))
        self.assertEqual(evals_payload["skill_name"], "code-video")
        evals = evals_payload["evals"]
        self.assertGreaterEqual(len(evals), 18, "Expected comprehensive eval suite (>= 18 cases)")

        all_text = json.dumps(evals, ensure_ascii=False)
        for token in (
            "plan",
            "build",
            "prompt",
            "review",
            "Metal",
            "Vulkan",
            "WebGL2",
            "Canvas 2D",
            "ui_reconstruct",
            "scripted_capture",
            "astra",
            "neon",
            "opus",
            "generic",
            "pure_code",
            "hybrid",
            "no_python_exec",
            "manual checklist only",
            "no_local_render_toolchain",
            "-c:v copy",
            "5 GB",
            "10 GB",
            "20 GB",
            "31 GB",
            "touying",
            "html-artifact",
            "academic-figure",
            "academic-diagram-prompt",
            "Sora",
        ):
            self.assertIn(token, all_text, f"evals/evals.json missing coverage for '{token}'")

        # At least 5 distinct near-neighbor negative routing cases
        neighbor_hits = 0
        for kw in ("touying", "html-artifact", "academic-figure", "academic-diagram-prompt", "Sora"):
            if any(kw in (item["expected_output"] + " " + " ".join(item["assertions"])) for item in evals):
                neighbor_hits += 1
        self.assertGreaterEqual(neighbor_hits, 5, "Expected >= 5 near-neighbor negative routing eval cases")

        # trigger_cases.json schema check (zero external qiaomu-meta dependency)
        tc_path = SKILL_DIR / "evals" / "trigger_cases.json"
        self.assertTrue(tc_path.is_file(), "evals/trigger_cases.json missing")
        tc = json.loads(tc_path.read_text(encoding="utf-8"))
        for key in ("recommended_threshold", "description_required_concepts", "positive_concepts", "negative_patterns"):
            self.assertIn(key, tc, f"trigger_cases.json missing '{key}'")
        for bucket in ("should_trigger", "should_not_trigger", "near_neighbor"):
            self.assertTrue(isinstance(tc.get(bucket), list) and len(tc[bucket]) >= 4, f"trigger_cases.{bucket} too small")

        # Neighbor targets actually exist in repo and SKILL.md declares all 4 routes
        _, skill_body = parse_frontmatter(SKILL_DIR / "SKILL.md")
        for slug, target_skill_md in NEIGHBOR_SKILLS.items():
            self.assertTrue(target_skill_md.is_file(), f"Neighbor skill target missing: {slug}")
            self.assertIn(slug, skill_body, f"code-video SKILL.md missing route to neighbor '{slug}'")

    def test_library_reports_bundle_posix_skill_ir_and_evidence_honesty(self) -> None:
        reports_dir = SKILL_DIR / "reports"
        prior_art = reports_dir / "prior-art-research.md"
        skill_ir = reports_dir / "skill-ir.json"
        trigger_eval = reports_dir / "trigger-eval.json"
        handoff = reports_dir / "creation-handoff.md"

        for path in (prior_art, skill_ir, trigger_eval, handoff):
            self.assertTrue(path.is_file(), f"Missing Library report: reports/{path.name}")

        # 1. prior-art-research.md
        pa_text = prior_art.read_text(encoding="utf-8")
        for token in (
            "heygen-com/hyperframes",
            "remotion-dev/skills",
            "Barty-Bart/motion-graphics",
            "getopenscreen/openscreen",
            "2026-12-20",
            "rating evidence unavailable",
            "NiceKate AI",
            "0WK0ApniB3o",
            "2026-12-14",
            "source",
            "未验证",
            "Keep",
            "Adapt",
            "Reject",
            "Invent",
            "missing evidence",
        ):
            self.assertIn(token, pa_text, f"prior-art-research.md missing '{token}'")

        # 2. skill-ir.json: POSIX '/' relative paths only (zero backslashes) + package.version == "1.0.0"
        ir_raw = skill_ir.read_text(encoding="utf-8")
        ir = json.loads(ir_raw)
        self.assertEqual(ir["package"]["name"], "code-video")
        self.assertEqual(ir["package"]["version"], "1.0.0", "skill-ir.json package.version must align with SKILL.md 1.0.0")
        self.assertEqual(ir["evidence_boundary"]["missing_external_or_human_evidence_label"], "missing evidence")
        for bucket, entries in ir.get("resources", {}).items():
            self.assertIsInstance(entries, list, f"skill-ir resources.{bucket} must be a list")
            for entry in entries:
                self.assertNotIn("\\", str(entry), f"Windows backslash found in skill-ir resources.{bucket}: {entry!r}")

        # 3. trigger-eval.json
        te = json.loads(trigger_eval.read_text(encoding="utf-8"))
        self.assertTrue(te["ok"], f"trigger-eval.json failed: {te.get('failures')}")
        self.assertEqual(te["summary"]["false_positive"], 0)
        self.assertEqual(te["summary"]["false_negative"], 0)
        self.assertEqual(te["missing_description_concepts"], [])
        self.assertGreaterEqual(te["summary"]["total"], 18)

        # 4. creation-handoff.md
        ho_text = handoff.read_text(encoding="utf-8")
        for label in ("design advantage", "validated advantage", "hypothesis", "missing evidence"):
            self.assertIn(label, ho_text.lower(), f"creation-handoff.md missing '{label}'")


if __name__ == "__main__":
    unittest.main()
