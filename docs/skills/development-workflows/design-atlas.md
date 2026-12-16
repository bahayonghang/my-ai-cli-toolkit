# design-atlas

> 此页由 `docs/scripts/sync_docs_catalog.py` 从 `SKILL.md` 自动生成。

## 用途概览

Offline UI catalog of 205 design languages (84 brands, 70 styles, 50 material themes, 1 business scene).

## 触发场景

- Offline UI catalog of 205 design languages (84 brands, 70 styles, 50 material themes, 1 business scene)
- Picks one automatically if unset, scaffolds/validates DESIGN.md (1+5 modules & drift checks), implements or restyles production UI (web, GPUI, Tauri, Swift/AppKit), and checks anti-AI-slop gates
- Use to build or restyle a page, component, or desktop 设置页, list/compare styles or themes, design like Linear, Vercel, Stripe, or Apple, use minimal, Scandinavian / 北欧, 纸墨 / Flexoki, editorial, riso, newsprint, terminal, glassmorphism / 轻盈毛玻璃, native-glass / 原生玻璃 (Mica, Acrylic, HyperGlass), or brutalism, build a BI / 经营分析 / 数据看板 workbench, init/validate DESIGN.md, 4px Gestalt spacing triage, audit AI slop, or restyle while keeping its look / 自动选主题、生成或校验 DESIGN.md、脚手架、漂移检查、4px 格式塔间距、微调前先查间距、按 DESIGN.md 实施 UI、页面去 AI 模板味、审查 AI 味、改稿保留原风格
- Not for prose de-AI (use write), HTML reports/plans/slides (use html-artifact), screenshot/mockup recreation (use image-to-ui-skill), 3D/SVG assets, animation/video, or backend

## 元数据

| 字段 | 值 |
| --- | --- |
| 名称 | `design-atlas` |
| 分类 | `development-workflows` (开发工作流) |
| 版本 | `0.14.0` |
| 标签 | `design-system`, `design-md`, `frontend`, `ui`, `design-tokens`, `accessibility`, `anti-ai-slop` |

## 安装命令

```bash
npx skills add bahayonghang/my-claude-code-settings/skills --skill design-atlas
```

## 目录内容

| 路径 | 类型 | 文件数 | 说明 |
| --- | --- | ---: | --- |
| `skills/development-workflows/design-atlas/agents` | 目录 | 1 | 配套 agent |
| `skills/development-workflows/design-atlas/assets` | 目录 | 231 | 素材资源 |
| `skills/development-workflows/design-atlas/evals` | 目录 | 2 | 评测样例 |
| `skills/development-workflows/design-atlas/README.md` | 文件 | 1 | 顶层文件 |
| `skills/development-workflows/design-atlas/references` | 目录 | 18 | 引用资料 |
| `skills/development-workflows/design-atlas/scripts` | 目录 | 5 | 可执行脚本 |
| `skills/development-workflows/design-atlas/tests` | 目录 | 74 | 自动化测试 |

## 脚本、引用与测试资源

| 资源 | 路径 | 用途 |
| --- | --- | --- |
| agents | `skills/development-workflows/design-atlas/agents` | 配套 agent |
| assets | `skills/development-workflows/design-atlas/assets` | 素材资源 |
| evals | `skills/development-workflows/design-atlas/evals` | 评测样例 |
| references | `skills/development-workflows/design-atlas/references` | 引用资料 |
| scripts | `skills/development-workflows/design-atlas/scripts` | 可执行脚本 |
| tests | `skills/development-workflows/design-atlas/tests` | 自动化测试 |

## 验证方式

```bash
just skills-check
just python-check
just node-test
just ci
```

## 源码路径

- `skills/development-workflows/design-atlas/SKILL.md`
- `skills/development-workflows/design-atlas`
