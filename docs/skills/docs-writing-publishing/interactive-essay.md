# interactive-essay

> 此页由 `docs/scripts/sync_docs_catalog.py` 从 `SKILL.md` 自动生成。

## 用途概览

Plan, build, and audit interactive or visual technical blog posts, explorable explanations, and embedded learning widgets in three modes: plan, build, and audit.

## 触发场景

- Plan, build, and audit interactive or visual technical blog posts, explorable explanations, and embedded learning widgets in three modes: plan, build, and audit
- Use for 交互式博客, 可视化文章, 交互教程, 探索式解释, embedded interactive widgets, Essay Blueprint, Widget State Contract, Rendering Medium Ladder, Zero-Shift Control Floor, or IE01-IE14 web performance, Canvas DPR/resize, touch-action, setPointerCapture, colorblind/accessibility-tree, and paint-flashing audits
- Defaults to zero-heavy-library Web-native primitives (HTML/CSS, persistent inline SVG + CSS/WAAPI, on-demand HiDPI Canvas, Web Workers/OffscreenCanvas) across standalone HTML, Vite/TS SPAs, and MDX/Astro/Next.js hosts
- Excludes offline review reports or BI dashboards (html-artifact), product UI design contracts and standalone artwork/3D scenes (design-atlas), programmatic video exports (code-video), Typst slides (touying), statistical plots (academic-figure), and pure prose rewriting (renhua)

## 元数据

| 字段 | 值 |
| --- | --- |
| 名称 | `interactive-essay` |
| 分类 | `docs-writing-publishing` (文档写作与发布) |
| 版本 | `1.0.0` |
| 标签 | `interactive-essay`, `explorable-explanation`, `web-performance`, `svg`, `canvas`, `accessibility`, `zero-library` |

## 安装命令

```bash
npx skills add bahayonghang/my-claude-code-settings/skills --skill interactive-essay
```

## 目录内容

| 路径 | 类型 | 文件数 | 说明 |
| --- | --- | ---: | --- |
| `skills/docs-writing-publishing/interactive-essay/agents` | 目录 | 1 | 配套 agent |
| `skills/docs-writing-publishing/interactive-essay/evals` | 目录 | 2 | 评测样例 |
| `skills/docs-writing-publishing/interactive-essay/manifest.json` | 文件 | 1 | 顶层文件 |
| `skills/docs-writing-publishing/interactive-essay/README.md` | 文件 | 1 | 顶层文件 |
| `skills/docs-writing-publishing/interactive-essay/references` | 目录 | 6 | 引用资料 |
| `skills/docs-writing-publishing/interactive-essay/reports` | 目录 | 4 | 顶层目录 |
| `skills/docs-writing-publishing/interactive-essay/scripts` | 目录 | 1 | 可执行脚本 |
| `skills/docs-writing-publishing/interactive-essay/tests` | 目录 | 1 | 自动化测试 |

## 脚本、引用与测试资源

| 资源 | 路径 | 用途 |
| --- | --- | --- |
| agents | `skills/docs-writing-publishing/interactive-essay/agents` | 配套 agent |
| evals | `skills/docs-writing-publishing/interactive-essay/evals` | 评测样例 |
| references | `skills/docs-writing-publishing/interactive-essay/references` | 引用资料 |
| scripts | `skills/docs-writing-publishing/interactive-essay/scripts` | 可执行脚本 |
| tests | `skills/docs-writing-publishing/interactive-essay/tests` | 自动化测试 |

## 验证方式

```bash
just skills-check
just python-check
just ci
```

此 skill 没有检测到 `tests/*.mjs`；如新增 Node 测试，请让 `just node-test` 覆盖它。

## 源码路径

- `skills/docs-writing-publishing/interactive-essay/SKILL.md`
- `skills/docs-writing-publishing/interactive-essay`
