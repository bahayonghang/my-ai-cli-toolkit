# design-atlas

> 此页由 `docs/scripts/sync_docs_catalog.py` 从 `SKILL.md` 自动生成。

## 用途概览

Use when users diagnose, audit, review, build or restyle product UI or websites, or compare design systems.

## 触发场景

- users diagnose, audit, review, build or restyle product UI or websites, or compare design systems
- Plan the first action from content. 按任务设计网站首屏。 Include read-only questions on submenu dismissal, switch save states and rollback, streaming chat jitter or updates after cancel. 查设计规范，独立复核界面。只读诊断界面模板味、AI 感、子菜单误关、开关保存状态与失败回滚、会话流式输出跳动或取消后仍更新。Skip slides and presentations even with named styles. 排除幻灯片、PPT 美化。Exclude prose, theory, exact clones, font creation, 3D, video and backend. 排除纯文案、精确临摹、视频与后端。Web, GPUI, Tauri, Swift/AppKit, NSH/Native Shell UI. 新建、改稿保留原风格。Generate brand color palette from HEX, offline preview, read-only color audit / 品牌配色、浅深色预览、只读配色体检。Compare 206 designs (71 styles), remove AI slop, init/validate DESIGN.md (Design Contract) / 自动选主题、去 AI 模板味、校验设计契约、漂移检查。BI workbench sidebar, hierarchy, 4px spacing, mixed typography, motion, micro-interactions / 工作台侧边栏、设置页、信息层级、间距、混排防孤字、动效、微交互。Scandinavian/北欧, Flexoki/纸墨, airy-glass/轻盈毛玻璃, native-glass (Mica/Acrylic/HyperGlass), air-bloom/柔雾渐变。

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
| `skills/development-workflows/design-atlas/assets` | 目录 | 262 | 素材资源 |
| `skills/development-workflows/design-atlas/evals` | 目录 | 3 | 评测样例 |
| `skills/development-workflows/design-atlas/README.md` | 文件 | 1 | 顶层文件 |
| `skills/development-workflows/design-atlas/references` | 目录 | 29 | 引用资料 |
| `skills/development-workflows/design-atlas/reports` | 目录 | 43 | 顶层目录 |
| `skills/development-workflows/design-atlas/scripts` | 目录 | 12 | 可执行脚本 |
| `skills/development-workflows/design-atlas/tests` | 目录 | 235 | 自动化测试 |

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
