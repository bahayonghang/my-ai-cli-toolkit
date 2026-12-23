# verification-skill

> 此页由 `docs/scripts/sync_docs_catalog.py` 从 `SKILL.md` 自动生成。

## 用途概览

Generate or maintain project-local verification skills (verify-app or verify-area-formal) tailored to any repository, unifying behavioral user-path driving (UI, CLI/TUI, desktop, API, feature map) and formal invariant verification (TLA+, SMT/bounded verifiers, Lean 4, or property-based fallback for concurrency, retries, state machines, parsers, unsafe code).

## 触发场景

- Generate or maintain project-local verification skills (verify-app or verify-area-formal) tailored to any repository, unifying behavioral user-path driving (UI, CLI/TUI, desktop, API, feature map) and formal invariant verification (TLA+, SMT/bounded verifiers, Lean 4, or property-based fallback for concurrency, retries, state machines, parsers, unsafe code)
- Use for /verification-skill, /create-verification-skill, /create-formal-verification-skill, "make a control skill for this repo", "model-check this race", "prove this invariant", "audit the verify skill", "is the model still true to the code", 为项目生成验证 skill, 生成端到端驱动验证技能, 建立形式化验证或模型检测技能, 维护或同步验证技能与特性地图

## 元数据

| 字段 | 值 |
| --- | --- |
| 名称 | `verification-skill` |
| 分类 | `development-workflows` (开发工作流) |
| 版本 | `0.2.0` |
| 标签 | `verification`, `e2e-harness`, `formal-verification`, `tla-plus`, `feature-map`, `self-proof`, `pstack` |

## 安装命令

```bash
npx skills add bahayonghang/my-claude-code-settings/skills --skill verification-skill
```

## 目录内容

| 路径 | 类型 | 文件数 | 说明 |
| --- | --- | ---: | --- |
| `skills/development-workflows/verification-skill/agents` | 目录 | 1 | 配套 agent |
| `skills/development-workflows/verification-skill/evals` | 目录 | 2 | 评测样例 |
| `skills/development-workflows/verification-skill/manifest.json` | 文件 | 1 | 顶层文件 |
| `skills/development-workflows/verification-skill/README.md` | 文件 | 1 | 顶层文件 |
| `skills/development-workflows/verification-skill/references` | 目录 | 5 | 引用资料 |
| `skills/development-workflows/verification-skill/reports` | 目录 | 4 | 顶层目录 |
| `skills/development-workflows/verification-skill/scripts` | 目录 | 2 | 可执行脚本 |
| `skills/development-workflows/verification-skill/tests` | 目录 | 2 | 自动化测试 |

## 脚本、引用与测试资源

| 资源 | 路径 | 用途 |
| --- | --- | --- |
| agents | `skills/development-workflows/verification-skill/agents` | 配套 agent |
| evals | `skills/development-workflows/verification-skill/evals` | 评测样例 |
| references | `skills/development-workflows/verification-skill/references` | 引用资料 |
| scripts | `skills/development-workflows/verification-skill/scripts` | 可执行脚本 |
| tests | `skills/development-workflows/verification-skill/tests` | 自动化测试 |

## 验证方式

```bash
just skills-check
just python-check
just ci
```

此 skill 没有检测到 `tests/*.mjs`；如新增 Node 测试，请让 `just node-test` 覆盖它。

## 源码路径

- `skills/development-workflows/verification-skill/SKILL.md`
- `skills/development-workflows/verification-skill`
