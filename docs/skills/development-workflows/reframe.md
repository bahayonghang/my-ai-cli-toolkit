# reframe

> 此页由 `docs/scripts/sync_docs_catalog.py` 从 `SKILL.md` 自动生成。

## 用途概览

Teach the expert vocabulary for what the user is building, borrow isomorphic terms from neighboring fields (with where each analogy breaks), surface omitted concerns, and rewrite the user's description with those terms so downstream prompts and plans land in the right literature.

## 触发场景

- the user invokes /reframe or cannot name the real technical concept behind a feature, bug, or architecture problem ("name this", 不知道这东西专业叫什么、帮我换一套专业术语重写描述、找行业标准叫法和跨领域同构方案、描述一直打不到点子上)

## 元数据

| 字段 | 值 |
| --- | --- |
| 名称 | `reframe` |
| 分类 | `development-workflows` (开发工作流) |
| 版本 | `0.1.0` |
| 标签 | `reframing`, `terminology`, `domain-vocabulary`, `problem-framing`, `cross-domain`, `pstack` |

## 安装命令

```bash
npx skills add bahayonghang/my-claude-code-settings/skills --skill reframe
```

## 目录内容

| 路径 | 类型 | 文件数 | 说明 |
| --- | --- | ---: | --- |
| `skills/development-workflows/reframe/agents` | 目录 | 1 | 配套 agent |
| `skills/development-workflows/reframe/evals` | 目录 | 2 | 评测样例 |
| `skills/development-workflows/reframe/manifest.json` | 文件 | 1 | 顶层文件 |
| `skills/development-workflows/reframe/README.md` | 文件 | 1 | 顶层文件 |
| `skills/development-workflows/reframe/references` | 目录 | 1 | 引用资料 |
| `skills/development-workflows/reframe/reports` | 目录 | 4 | 顶层目录 |
| `skills/development-workflows/reframe/scripts` | 目录 | 1 | 可执行脚本 |
| `skills/development-workflows/reframe/tests` | 目录 | 1 | 自动化测试 |

## 脚本、引用与测试资源

| 资源 | 路径 | 用途 |
| --- | --- | --- |
| agents | `skills/development-workflows/reframe/agents` | 配套 agent |
| evals | `skills/development-workflows/reframe/evals` | 评测样例 |
| references | `skills/development-workflows/reframe/references` | 引用资料 |
| scripts | `skills/development-workflows/reframe/scripts` | 可执行脚本 |
| tests | `skills/development-workflows/reframe/tests` | 自动化测试 |

## 验证方式

```bash
just skills-check
just python-check
just ci
```

此 skill 没有检测到 `tests/*.mjs`；如新增 Node 测试，请让 `just node-test` 覆盖它。

## 源码路径

- `skills/development-workflows/reframe/SKILL.md`
- `skills/development-workflows/reframe`
