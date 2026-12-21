"""Deterministic contract and audit tests for reframe."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import unittest
from pathlib import Path

import yaml


SKILL_ROOT = Path(__file__).resolve().parents[1]
CHECKER = SKILL_ROOT / "scripts" / "check_reframe.py"


VALID_ZH_ONLINE = """
## 专家术语（按对构建方式的影响排序）

1. **`Dirty-State Tracking` / 脏状态追踪** — 在字段级区分已持久化的基线值与未提交草稿值，以判断哪些编辑尚未保存。
   - 对应你的描述：「有的字段改完立刻保存，有的要点提交才保存，用户经常丢编辑」。
   - 真实用例：[React Hook Form formState.dirtyFields](https://react-hook-form.com/docs/useform/formstate)
   - 可向 Agent 提的要求：「把 deferred 字段纳入 `dirtyFields` 追踪，并在离开页面前拦截未提交改动。」
2. **`Optimistic Concurrency Control (OCC)` / 乐观并发控制** — 用版本号或 ETag 标记每次写入，拒绝过期的覆盖请求。
   - 对应你的描述：即时保存与提交保存并发写入时静默覆盖对方。
   - 真实用例：[HTTP Conditional Requests RFC 9110](https://www.rfc-editor.org/rfc/rfc9110#section-13.1.1)
   - 可向 Agent 提的要求：「给设置文档加版本 ETag，所有 PATCH 与 Submit 请求携带 `If-Match`。」
3. **`Commit-Model Boundary` / 提交模型边界** — 明确区分立即生效的控件与批处理提交的表单分区，绝不在同一作用域混用。
   - 对应你的描述：同一设置页里部分字段立刻保存、部分要点提交。
   - 真实用例：[Apple Human Interface Guidelines Settings](https://developer.apple.com/design/human-interface-guidelines/settings)
   - 可向 Agent 提的要求：「在 UI 和状态层把即时提交区与批量提交区拆分为独立子表单。」
4. **`Optimistic UI` / 乐观更新** — 在请求返回前先本地呈现新状态，并在失败时显式回滚。
   - 对应你的描述：即时保存开关点击后用户以为已生效，但后台失败却无回滚。
   - 真实用例：[React useOptimistic](https://react.dev/reference/react/useOptimistic)
   - 可向 Agent 提的要求：「为即时保存字段实现乐观更新与失败回滚提示。」
5. **`Idempotent PATCH` / 幂等部分更新** — 只提交真正变更的字段子集，且重复发送产生相同终态。
   - 对应你的描述：整页提交把旧快照发回服务端，冲掉刚即时保存的字段。
   - 真实用例：[JSON Merge Patch RFC 7396](https://www.rfc-editor.org/rfc/rfc7396)
   - 可向 Agent 提的要求：「把保存接口改为只发 dirty 字段的幂等 PATCH。」
6. **`Unsaved-Changes Navigation Guard` / 未保存离开守卫** — 存在未提交草稿时阻止误关页或路由跳转。
   - 对应你的描述：用户切走页面导致未点提交的字段全部丢失。
   - 真实用例：[React Router useBlocker](https://reactrouter.com/api/hooks/useBlocker)
   - 可向 Agent 提的要求：「基于 `dirtyFields` 接入路由守卫与 `beforeunload`。」
7. **`Field-Level Debounced Autosave` / 字段级防抖自动保存** — 停止输入后延迟合并触发保存并显式展示保存状态。
   - 对应你的描述：希望减少手点提交，同时避免频繁抖动请求。
   - 真实用例：[Linear Docs Autosave Patterns](https://linear.app/docs)
   - 可向 Agent 提的要求：「对文本类字段统一采用防抖自动保存并展示 Saving/Saved/Failed 状态。」
8. **`Server-State Reconciliation` / 服务端状态对账** — 在服务端回写后安全合并远端最新字段与本地未提交草稿。
   - 对应你的描述：即时保存返回全量对象时把用户正在编辑的其他输入框重置清空。
   - 真实用例：[TanStack Query Optimistic Updates](https://tanstack.com/query/latest/docs/framework/react/guides/optimistic-updates)
   - 可向 Agent 提的要求：「即时保存成功后仅按返回字段做选择性合并，不得覆盖本地 dirty 草稿。」

## 邻近领域同构借词

1. **数据库事务与隔离（Database Transactions / MVCC）**
   - 可迁移部分：将一次批量提交视作显式 `Unit of Work`，用版本号避免 Lost Update。
   - 类比失效点：数据库事务通常在毫秒级内提交并可持有短锁，而前端表单草稿可能跨数小时、跨标签页且随时断网，不能照搬长锁阻塞。
   - 带回术语：`Lost Update`、`Unit of Work`、`Snapshot Isolation`。
2. **文本编辑器缓冲模型（Editor Buffer & Autosave）**
   - 可迁移部分：用清晰的 modified 指示灯区分干净基线与脏缓冲区，并支持本地草稿持久化。
   - 类比失效点：编辑器面对单一线性文档，而设置页存在跨字段校验与服务端副作用（如开关立刻触发 Webhook）。
   - 带回术语：`Modified Buffer`、`Write-Ahead Draft`。

## 未提及但应该关心的盲区

- **跨标签页并发编辑**：同一账号打开两个设置页标签，一端即时保存会令另一端状态过期。
- **失败态可见性与重试**：即时保存静默失败时，用户以为已保存却刷新后回退。
- **关联字段原子性**：若某即时开关与待提交输入框存在跨字段约束，拆分提交会产生非法中间态。

## 用新术语重写的描述

```text
当前设置页在同一状态容器内混用了即时提交与批量提交，缺乏清晰的 Commit-Model Boundary 与 Dirty-State Tracking：整页提交发送旧快照覆盖了刚即时保存的字段（Lost Update），且即时保存回包做全量重置时会冲掉未提交草稿。请在不修改业务代码的前提下，基于 Idempotent PATCH、Optimistic Concurrency Control (OCC)（ETag / If-Match）、Server-State Reconciliation 与 Unsaved-Changes Navigation Guard 重新设计设置页状态模型与接口契约。
```
""".strip()


VALID_EN_OFFLINE_AMBIGUOUS = """
## Disambiguation

Your description could name two different problems:
1. **Query-Plan / Index Cardinality Bottleneck** — Discriminating sign: slow latency happens even for exact-ID lookups with zero full-text scoring.
2. **Retrieval Recall & Ranking Mismatch** — Discriminating sign: queries return fast (< 100ms) but relevant records are missing from the top-K results.

**Picked**: **Retrieval Recall & Ranking Mismatch**, because you noted users keep missing relevant records even when records exist in the table.

## Ranked Expert Vocabulary

1. **`Inverted Index Tokenization`** — Breaks text into normalized searchable tokens at index and query time.
   - Maps to: users typing partial terms and missing matching rows.
   - Used in: [unverified-offline: Apache Lucene Analyzer documentation]
   - Lets you ask an agent: "Audit whether index-time and query-time analyzers use matching stemming and CJK tokenization."
2. **`BM25 Lexical Scoring`** — Ranks candidate documents by term frequency saturation and inverse document frequency.
   - Maps to: exact matches buried under noisy long descriptions.
   - Used in: [unverified-offline: Robertson & Zaragoza 2009 BM25 paper]
   - Lets you ask an agent: "Replace plain SQL ILIKE ranking with BM25 weighting title higher than body."
3. **`Recall vs. Precision Trade-off`** — Balances how many true matches are retrieved against how many irrelevant rows leak in.
   - Maps to: missing relevant items while keeping the result list usable.
   - Used in: [unverified-offline: Manning, Raghavan & Schuetze Introduction to Information Retrieval]
   - Lets you ask an agent: "Measure Recall@20 on a 30-query golden set before tuning filters."
4. **`Query Expansion & Synonyms`** — Broadens user queries with controlled aliases or abbreviations.
   - Maps to: users searching colloquial words instead of canonical schema names.
   - Used in: [unverified-offline: Elasticsearch synonym_graph token filter]
   - Lets you ask an agent: "Add a curated synonym graph for domain abbreviations at query time."
5. **`Two-Stage Retrieval & Reranking`** — Uses a cheap first-stage recall pass followed by a richer second-stage reranker.
   - Maps to: feeling slow when expensive scoring runs across the full dataset.
   - Used in: [unverified-offline: Vespa phased ranking architecture]
   - Lets you ask an agent: "Cap first-stage candidate generation to top 200 before applying business-score reranking."
6. **`Pre-Filtering vs. Post-Filtering`** — Controls whether permission/status filters run before or after candidate retrieval.
   - Maps to: top-K returning almost empty pages when tenant filters strip late results.
   - Used in: [unverified-offline: Qdrant filtered vector search guide]
   - Lets you ask an agent: "Move tenant and visibility predicates into pre-filtering so top-K stays full."
7. **`Zero-Result Fallback & Fuzzy Matching`** — Recovers from typos via bounded edit distance without polluting exact queries.
   - Maps to: small spelling errors yielding empty screens.
   - Used in: [unverified-offline: Meilisearch typo tolerance specification]
   - Lets you ask an agent: "Apply edit-distance-1 fuzzy fallback only when strict matches fall below 3 hits."
8. **`Index Freshness / Replication Lag`** — The delay between a database write and its visibility in the search index.
   - Maps to: newly created records appearing missing immediately after save.
   - Used in: [unverified-offline: OpenSearch near-real-time refresh interval docs]
   - Lets you ask an agent: "Expose index lag telemetry and trigger targeted refresh on read-your-writes paths."

## Neighboring Fields

1. **Library Science & Controlled Vocabularies**
   - What carries over: authority files and synonym rings map messy patron phrasing to canonical subjects.
   - Where the analogy breaks: librarians curate static catalogs slowly, whereas product schemas and user slang evolve weekly under live traffic.
   - Terms that come back: `Authority Control`, `Faceted Classification`.
2. **Compiler Frontends (Lexing & Normalization)**
   - What carries over: deterministic tokenization pipelines ensure both sides speak identical canonical forms.
   - Where the analogy breaks: compilers reject invalid syntax loudly, whereas search engines must gracefully recover partial intent from noisy queries.
   - Terms that come back: `Canonicalization`, `Token Stream`.

## What You Didn't Mention

- No offline relevance evaluation set (golden queries with expected hits) to prove changes actually improved recall.
- Multi-tenant permission filtering can silently collapse Recall@K if applied as post-filtering.

## Rewritten Description

```text
Our search pipeline suffers from Retrieval Recall & Ranking Mismatch and latency spikes: investigate Inverted Index Tokenization, switch from naive substring scans to Two-Stage Retrieval & Reranking with BM25 Lexical Scoring, move tenant predicates to Pre-Filtering vs. Post-Filtering, and verify Index Freshness against a small Recall@20 golden query set.
```

Verification note: missing link verification because this audit ran in an offline environment without web access.
""".strip()


def run_checker(args: list[str], *, stdin_text: str) -> subprocess.CompletedProcess[str]:
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONIOENCODING": "utf-8"}
    return subprocess.run(
        [sys.executable, str(CHECKER), *args],
        input=stdin_text,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=env,
        check=False,
    )


class ReframeCheckerTests(unittest.TestCase):
    def test_valid_online_zh_and_offline_ambiguous_en_pass(self) -> None:
        cases = (
            ("zh-online", [], VALID_ZH_ONLINE),
            ("en-offline-ambiguous", ["--ambiguous", "--offline"], VALID_EN_OFFLINE_AMBIGUOUS),
        )
        for label, extra_args, payload in cases:
            with self.subTest(case=label):
                proc = run_checker([*extra_args, "--format", "json", "-"], stdin_text=payload)
                self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
                parsed = json.loads(proc.stdout)
                self.assertTrue(parsed["ok"])
                self.assertEqual(parsed["error_count"], 0)
                self.assertGreaterEqual(parsed["metrics"]["term_count"], 8)
                self.assertGreaterEqual(parsed["metrics"]["adopted_term_count"], 3)

    def test_term_count_out_of_range_fails(self) -> None:
        too_few = re.sub(r"\n6\.\s+\*\*`Unsaved-Changes[\s\S]*?(?=\n## 邻近领域)", "\n", VALID_ZH_ONLINE)
        proc = run_checker(["--format", "json", "-"], stdin_text=too_few)
        self.assertEqual(proc.returncode, 1)
        codes = {item["code"] for item in json.loads(proc.stdout)["errors"]}
        self.assertIn("term_count_out_of_range", codes)

    def test_missing_analogy_breaks_fails(self) -> None:
        broken = VALID_ZH_ONLINE.replace("类比失效点", "补充说明")
        proc = run_checker(["--format", "json", "-"], stdin_text=broken)
        self.assertEqual(proc.returncode, 1)
        codes = {item["code"] for item in json.loads(proc.stdout)["errors"]}
        self.assertIn("missing_analogy_breaks", codes)

    def test_missing_disambiguation_fails_when_ambiguous_flag_set(self) -> None:
        proc = run_checker(["--ambiguous", "--format", "json", "-"], stdin_text=VALID_ZH_ONLINE)
        self.assertEqual(proc.returncode, 1)
        codes = {item["code"] for item in json.loads(proc.stdout)["errors"]}
        self.assertIn("missing_disambiguation", codes)

    def test_offline_mode_rejects_unverified_urls(self) -> None:
        proc = run_checker(["--offline", "--format", "json", "-"], stdin_text=VALID_ZH_ONLINE)
        self.assertEqual(proc.returncode, 1)
        codes = {item["code"] for item in json.loads(proc.stdout)["errors"]}
        self.assertIn("fabricated_offline_url", codes)

    def test_placeholder_links_and_missing_evidence_fail(self) -> None:
        with_fake_url = VALID_ZH_ONLINE.replace(
            "https://react-hook-form.com/docs/useform/formstate",
            "https://example.com/fake-docs",
        )
        proc_fake = run_checker(["--format", "json", "-"], stdin_text=with_fake_url)
        self.assertEqual(proc_fake.returncode, 1)
        self.assertIn(
            "unverified_or_placeholder_link",
            {item["code"] for item in json.loads(proc_fake.stdout)["errors"]},
        )

        no_evidence = re.sub(
            r"\[([^\]]+)\]\(https?://[^\s)]+\)",
            r"\1",
            VALID_ZH_ONLINE,
        )
        proc_no_ev = run_checker(["--format", "json", "-"], stdin_text=no_evidence)
        self.assertEqual(proc_no_ev.returncode, 1)
        no_ev_codes = {item["code"] for item in json.loads(proc_no_ev.stdout)["errors"]}
        self.assertEqual(no_ev_codes, {"missing_term_evidence"})

    def test_rewrite_without_term_adoption_fails(self) -> None:
        detached = re.sub(
            r"## 用新术语重写的描述[\s\S]*$",
            "## 用新术语重写的描述\n\n请把设置页面做得更好用，不要让用户的输入莫名其妙消失，整体交互体验顺滑一点。",
            VALID_ZH_ONLINE,
        )
        proc = run_checker(["--format", "json", "-"], stdin_text=detached)
        self.assertEqual(proc.returncode, 1)
        codes = {item["code"] for item in json.loads(proc.stdout)["errors"]}
        self.assertIn("rewrite_term_adoption_low", codes)

    def test_premature_execution_and_glossary_mutation_fail(self) -> None:
        with_diff = VALID_ZH_ONLINE + "\n\n```diff\ndiff --git a/settings.ts b/settings.ts\n@@ -1,2 +1,2 @@\n-a\n+b\n```"
        with_glossary_edit = VALID_ZH_ONLINE + "\n\n已更新 `GLOSSARY.md` 并写入全部新术语。"
        for label, payload in (("diff", with_diff), ("glossary-edit", with_glossary_edit)):
            with self.subTest(case=label):
                proc = run_checker(["--format", "json", "-"], stdin_text=payload)
                self.assertEqual(proc.returncode, 1)
                codes = {item["code"] for item in json.loads(proc.stdout)["errors"]}
                self.assertIn("premature_execution", codes)


class PackageContractTests(unittest.TestCase):
    def test_frontmatter_and_package_integrity(self) -> None:
        skill_text = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(skill_text.startswith("---\n"))
        parts = skill_text.split("---\n", 2)
        fm = yaml.safe_load(parts[1])
        self.assertEqual(fm["name"], "reframe")
        self.assertEqual(fm["category"], "development-workflows")
        self.assertEqual(fm["version"], "0.1.0")
        self.assertNotIn("<", fm["description"])
        self.assertNotIn(">", fm["description"])
        self.assertLessEqual(len(fm["description"].strip()), 1024)
        self.assertNotIn("disable-model-invocation", fm)
        self.assertNotIn("aliases", fm)
        self.assertIsInstance(fm["allowed-tools"], str)
        self.assertNotIn("Write", fm["allowed-tools"])
        self.assertNotIn("Edit", fm["allowed-tools"])
        self.assertNotIn("Bash", fm["allowed-tools"])

        for rel in re.findall(r"\]\(([^)]+\.md)\)", skill_text):
            self.assertTrue((SKILL_ROOT / rel).is_file(), f"Missing link target: {rel}")

        nested_skills = [p for p in SKILL_ROOT.rglob("SKILL.md") if p != SKILL_ROOT / "SKILL.md"]
        self.assertEqual(nested_skills, [])
        self.assertFalse((SKILL_ROOT / "agents" / "openai.yaml").exists())

        manifest = json.loads((SKILL_ROOT / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["name"], "reframe")
        self.assertEqual(manifest["version"], "0.1.0")
        self.assertEqual(manifest["maturity_tier"], "production")
        readme_text = (SKILL_ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn(manifest["upstream_inspiration"], readme_text)

        interface = yaml.safe_load((SKILL_ROOT / "agents" / "interface.yaml").read_text(encoding="utf-8"))
        self.assertEqual(
            set(interface["compatibility"]["adapter_targets"]),
            {"openai", "claude", "generic", "agent-skills-compatible"},
        )


if __name__ == "__main__":
    unittest.main()
