# design-atlas

> 此页由 `docs/scripts/sync_docs_catalog.py` 从 `SKILL.md` 自动生成。

## 用途概览

Offline catalog of 206 UI designs (84 brands, 71 styles, 50 themes, 1 scene).

## 触发场景

- Offline catalog of 206 UI designs (84 brands, 71 styles, 50 themes, 1 scene)
- Auto-picks, scaffolds/validates DESIGN.md (1+5 modules, drift, translucent contrast), builds/restyles UI (Web, GPUI, Tauri, Swift/AppKit, NSH/Native Shell), curates motion & typography, and audits AI slop
- Use for desktop 设置页, Linear/Vercel/Stripe/Apple, minimal, Scandinavian/北欧, 纸墨/Flexoki, editorial, riso, newsprint, terminal, glassmorphism/轻盈毛玻璃, native-glass/原生玻璃 (Mica, Acrylic, HyperGlass), air-bloom/柔雾渐变 (soft-mist gradients), brutalism, BI/经营分析/数据看板, init/validate DESIGN.md, 4px Gestalt spacing, information hierarchy/surface tiers/focal budget, workbench sidebar/translucent rail, motion libraries/micro-interactions, typography/modular scale / 自动选主题、校验 DESIGN.md、脚手架、漂移检查、半透明最差对比度、4px 格式塔间距、微调前先查间距、信息层级、KPI 卡、工作台层次、工作台侧边栏、毛玻璃侧栏、动效组件库、微交互、字体排版、模数比例、混排防孤字、桌面反 Web 惯性、窄接口封装、去 AI 模板味、审查 AI 味、改稿保留原风格
- Not for prose (write), slides (html-artifact), cloning (image-to-ui-skill), font creation, 3D/video, or backend

## 元数据

| 字段 | 值 |
| --- | --- |
| 名称 | `design-atlas` |
| 分类 | `development-workflows` (开发工作流) |
| 版本 | `0.21.0` |
| 标签 | `design-system`, `design-md`, `frontend`, `ui`, `design-tokens`, `accessibility`, `anti-ai-slop` |

## 安装命令

```bash
npx skills add bahayonghang/my-claude-code-settings/skills --skill design-atlas
```

## 目录内容

| 路径 | 类型 | 文件数 | 说明 |
| --- | --- | ---: | --- |
| `skills/development-workflows/design-atlas/agents` | 目录 | 1 | 配套 agent |
| `skills/development-workflows/design-atlas/assets` | 目录 | 234 | 素材资源 |
| `skills/development-workflows/design-atlas/evals` | 目录 | 2 | 评测样例 |
| `skills/development-workflows/design-atlas/README.md` | 文件 | 1 | 顶层文件 |
| `skills/development-workflows/design-atlas/references` | 目录 | 23 | 引用资料 |
| `skills/development-workflows/design-atlas/scripts` | 目录 | 5 | 可执行脚本 |
| `skills/development-workflows/design-atlas/tests` | 目录 | 103 | 自动化测试 |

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
