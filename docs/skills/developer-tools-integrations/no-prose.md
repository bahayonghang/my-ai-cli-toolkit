# no-prose

> 此页由 `docs/scripts/sync_docs_catalog.py` 从 `SKILL.md` 自动生成。

## 用途概览

Audit unstructured agent-facing prose (AGENTS.md, CLAUDE.md, .cursor/rules, .claude/rules, .agents/skills, and architecture/spec docs), replace mechanically enforceable rules with executable code, types, lints, or tests, and prune surviving text via blinded three-arm ablation evals.

## 触发场景

- Audit unstructured agent-facing prose (AGENTS.md, CLAUDE.md, .cursor/rules, .claude/rules, .agents/skills, and architecture/spec docs), replace mechanically enforceable rules with executable code, types, lints, or tests, and prune surviving text via blinded three-arm ablation evals
- Use for /no-prose, "audit agent prose", "replace rules with lints or tests", "prune AGENTS.md", "ablate instructions", 审计 agent 提示词或规则散文, 把 AGENTS.md 或 CLAUDE.md 规则代码化为类型或 lint 或测试, 盲评消融精简规则文档
- Defaults to read-only audit unless editing is authorized

## 元数据

| 字段 | 值 |
| --- | --- |
| 名称 | `no-prose` |
| 分类 | `developer-tools-integrations` (开发者工具集成) |
| 版本 | `0.1.0` |
| 标签 | `no-prose`, `context-pruning`, `structural-encoding`, `agents-md`, `ablation-eval`, `audit`, `pstack` |

## 安装命令

```bash
npx skills add bahayonghang/my-claude-code-settings/skills --skill no-prose
```

## 目录内容

| 路径 | 类型 | 文件数 | 说明 |
| --- | --- | ---: | --- |
| `skills/developer-tools-integrations/no-prose/agents` | 目录 | 1 | 配套 agent |
| `skills/developer-tools-integrations/no-prose/evals` | 目录 | 2 | 评测样例 |
| `skills/developer-tools-integrations/no-prose/manifest.json` | 文件 | 1 | 顶层文件 |
| `skills/developer-tools-integrations/no-prose/README.md` | 文件 | 1 | 顶层文件 |
| `skills/developer-tools-integrations/no-prose/references` | 目录 | 3 | 引用资料 |
| `skills/developer-tools-integrations/no-prose/reports` | 目录 | 4 | 顶层目录 |
| `skills/developer-tools-integrations/no-prose/scripts` | 目录 | 1 | 可执行脚本 |
| `skills/developer-tools-integrations/no-prose/tests` | 目录 | 1 | 自动化测试 |

## 脚本、引用与测试资源

| 资源 | 路径 | 用途 |
| --- | --- | --- |
| agents | `skills/developer-tools-integrations/no-prose/agents` | 配套 agent |
| evals | `skills/developer-tools-integrations/no-prose/evals` | 评测样例 |
| references | `skills/developer-tools-integrations/no-prose/references` | 引用资料 |
| scripts | `skills/developer-tools-integrations/no-prose/scripts` | 可执行脚本 |
| tests | `skills/developer-tools-integrations/no-prose/tests` | 自动化测试 |

## 验证方式

```bash
just skills-check
just python-check
just ci
```

此 skill 没有检测到 `tests/*.mjs`；如新增 Node 测试，请让 `just node-test` 覆盖它。

## 源码路径

- `skills/developer-tools-integrations/no-prose/SKILL.md`
- `skills/developer-tools-integrations/no-prose`
