# design-atlas

> 此页由 `docs/scripts/sync_docs_catalog.py` 从 `SKILL.md` 自动生成。

## 用途概览

Use when users diagnose, audit, review, build or restyle product UI or websites, compare design systems or create standalone artwork.

## 触发场景

- users diagnose, audit, review, build or restyle product UI or websites, compare design systems or create standalone artwork
- Read-only submenu closure, switch save states, streaming chat after cancel. 查设计规范，独立复核，诊断 AI 模板味、子菜单关闭、开关保存状态与回滚、会话流式跳动、取消后仍更新。网站首屏按任务选 first action。新建、改稿保留原风格。Look up visual effects, draw SVG icons, technical cutaways, posters, generative art, animate web logos, edit shaders or interactive 3D web scenes. 视觉效果、独立插图、图标、技术剖面、海报、生成艺术、网页动标、着色器、交互式三维网页。Skip slides, presentations, prose, theory, exact clones, font creation, paper prompts, general modelling, games, film, audio, video and backend. 排除幻灯片、论文生图提示、通用建模、音视频。Generate brand color palette, offline preview, read-only color audit / 品牌配色、只读配色体检。206 designs (71 styles), AI slop, init/validate DESIGN.md (Design Contract) / 校验设计契约、漂移检查。Web, GPUI, Tauri, Swift/AppKit, NSH
- BI workbench sidebar, hierarchy, mixed typography, motion / 工作台侧边栏、混排、动效。Scandinavian/北欧, Flexoki/纸墨, airy-glass/轻盈毛玻璃, native-glass, air-bloom/柔雾渐变。

## 元数据

| 字段 | 值 |
| --- | --- |
| 名称 | `design-atlas` |
| 分类 | `development-workflows` (开发工作流) |
| 版本 | `1.0.0` |
| 标签 | `design-system`, `design-md`, `frontend`, `ui`, `design-tokens`, `accessibility`, `anti-ai-slop` |

## 安装命令

```bash
npx skills add bahayonghang/my-claude-code-settings/skills --skill design-atlas
```

## 目录内容

| 路径 | 类型 | 文件数 | 说明 |
| --- | --- | ---: | --- |
| `skills/development-workflows/design-atlas/agents` | 目录 | 1 | 配套 agent |
| `skills/development-workflows/design-atlas/assets` | 目录 | 268 | 素材资源 |
| `skills/development-workflows/design-atlas/evals` | 目录 | 3 | 评测样例 |
| `skills/development-workflows/design-atlas/README.md` | 文件 | 1 | 顶层文件 |
| `skills/development-workflows/design-atlas/references` | 目录 | 31 | 引用资料 |
| `skills/development-workflows/design-atlas/reports` | 目录 | 46 | 顶层目录 |
| `skills/development-workflows/design-atlas/scripts` | 目录 | 14 | 可执行脚本 |
| `skills/development-workflows/design-atlas/tests` | 目录 | 251 | 自动化测试 |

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
