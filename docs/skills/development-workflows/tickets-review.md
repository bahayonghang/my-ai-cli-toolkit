# tickets-review

> 此页由 `docs/scripts/sync_docs_catalog.py` 从 `SKILL.md` 自动生成。

## 用途概览

Review GitHub Issues or local .scratch spec tickets against code, tests, dependencies and acceptance criteria.

## 触发场景

- Review GitHub Issues or local .scratch spec tickets against code, tests, dependencies and acceptance criteria. 审查远程 tickets、审阅父票与子票、核查票据可执行性。Default to the current agent
- Run explicitly named CLI or native reviewers with their requested model and effort
- The host verifies their findings and covers failed assignments
- Deliver one local report and a linted handoff, or revise the specified tickets and verify read-back when requested (审查并修订)

## 元数据

| 字段 | 值 |
| --- | --- |
| 名称 | `tickets-review` |
| 分类 | `development-workflows` (开发工作流) |
| 版本 | `0.2.0` |
| 标签 | `tickets`, `github-issues`, `spec-audit`, `review`, `acceptance-criteria`, `handoff` |

## 安装命令

```bash
npx skills add bahayonghang/my-claude-code-settings/skills --skill tickets-review
```

## 目录内容

| 路径 | 类型 | 文件数 | 说明 |
| --- | --- | ---: | --- |
| `skills/development-workflows/tickets-review/agents` | 目录 | 1 | 配套 agent |
| `skills/development-workflows/tickets-review/evals` | 目录 | 2 | 评测样例 |
| `skills/development-workflows/tickets-review/manifest.json` | 文件 | 1 | 顶层文件 |
| `skills/development-workflows/tickets-review/README.md` | 文件 | 1 | 顶层文件 |
| `skills/development-workflows/tickets-review/references` | 目录 | 7 | 引用资料 |
| `skills/development-workflows/tickets-review/reports` | 目录 | 4 | 顶层目录 |
| `skills/development-workflows/tickets-review/scripts` | 目录 | 5 | 可执行脚本 |
| `skills/development-workflows/tickets-review/tests` | 目录 | 2 | 自动化测试 |

## 脚本、引用与测试资源

| 资源 | 路径 | 用途 |
| --- | --- | --- |
| agents | `skills/development-workflows/tickets-review/agents` | 配套 agent |
| evals | `skills/development-workflows/tickets-review/evals` | 评测样例 |
| references | `skills/development-workflows/tickets-review/references` | 引用资料 |
| scripts | `skills/development-workflows/tickets-review/scripts` | 可执行脚本 |
| tests | `skills/development-workflows/tickets-review/tests` | 自动化测试 |

## 验证方式

```bash
just skills-check
just python-check
just ci
```

此 skill 没有检测到 `tests/*.mjs`；如新增 Node 测试，请让 `just node-test` 覆盖它。

## 源码路径

- `skills/development-workflows/tickets-review/SKILL.md`
- `skills/development-workflows/tickets-review`
