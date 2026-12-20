# academic-diagram-prompt

> 此页由 `docs/scripts/sync_docs_catalog.py` 从 `SKILL.md` 自动生成。

## 用途概览

Compile top-venue academic architecture, method framework, mechanism, comparison, closed-loop system, token-flow, survey taxonomy, and graphical abstract prompts from structured Diagram Blueprints, with capability-aware native AI draft generation or web-ready copy delivery (Gemini / Nano Banana, GPT-image) in four modes: construct, diagnose, revise, and from-reference.

## 触发场景

- Compile top-venue academic architecture, method framework, mechanism, comparison, closed-loop system, token-flow, survey taxonomy, and graphical abstract prompts from structured Diagram Blueprints, with capability-aware native AI draft generation or web-ready copy delivery (Gemini / Nano Banana, GPT-image) in four modes: construct, diagnose, revise, and from-reference
- Use for 学术架构图, 方法框架图, 模型架构图, 系统框架图, 概念图, 图形摘要, 综述分类图, 架构图提示词, 生图提示词, 参考图风格提取, 诊断提示词, 修改架构图, or 只写 prompt
- Auto-selects empirical Visual Grammar Presets, runs zero-API deterministic lint (or manual checklist fallback), and applies bounded Four-Axis Veto Audit
- Numeric data charts route to academic-figure

## 元数据

| 字段 | 值 |
| --- | --- |
| 名称 | `academic-diagram-prompt` |
| 分类 | `academic-research-tools` (学术研究工具) |
| 版本 | `1.0.0` |
| 标签 | `academic-diagrams`, `prompt-compiler`, `architecture-diagram`, `graphical-abstract`, `visual-grammar`, `image-generation`, `top-venue`, `dual-mode`, `veto-audit` |

## 安装命令

```bash
npx skills add bahayonghang/my-claude-code-settings/skills --skill academic-diagram-prompt
```

## 目录内容

| 路径 | 类型 | 文件数 | 说明 |
| --- | --- | ---: | --- |
| `skills/academic-research-tools/academic-diagram-prompt/agents` | 目录 | 1 | 配套 agent |
| `skills/academic-research-tools/academic-diagram-prompt/evals` | 目录 | 2 | 评测样例 |
| `skills/academic-research-tools/academic-diagram-prompt/README.md` | 文件 | 1 | 顶层文件 |
| `skills/academic-research-tools/academic-diagram-prompt/references` | 目录 | 8 | 引用资料 |
| `skills/academic-research-tools/academic-diagram-prompt/reports` | 目录 | 4 | 顶层目录 |
| `skills/academic-research-tools/academic-diagram-prompt/scripts` | 目录 | 1 | 可执行脚本 |
| `skills/academic-research-tools/academic-diagram-prompt/tests` | 目录 | 14 | 自动化测试 |

## 脚本、引用与测试资源

| 资源 | 路径 | 用途 |
| --- | --- | --- |
| agents | `skills/academic-research-tools/academic-diagram-prompt/agents` | 配套 agent |
| evals | `skills/academic-research-tools/academic-diagram-prompt/evals` | 评测样例 |
| references | `skills/academic-research-tools/academic-diagram-prompt/references` | 引用资料 |
| scripts | `skills/academic-research-tools/academic-diagram-prompt/scripts` | 可执行脚本 |
| tests | `skills/academic-research-tools/academic-diagram-prompt/tests` | 自动化测试 |

## 验证方式

```bash
just skills-check
just python-check
just ci
```

此 skill 没有检测到 `tests/*.mjs`；如新增 Node 测试，请让 `just node-test` 覆盖它。

## 源码路径

- `skills/academic-research-tools/academic-diagram-prompt/SKILL.md`
- `skills/academic-research-tools/academic-diagram-prompt`
