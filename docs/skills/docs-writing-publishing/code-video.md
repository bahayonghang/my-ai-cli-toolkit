# code-video

> 此页由 `docs/scripts/sync_docs_catalog.py` 从 `SKILL.md` 自动生成。

## 用途概览

Create deterministic, code-driven 3D animations, 2D explainers, and software/web/repo product motion videos across macOS, Windows, and Linux for multiple frontier models (GPT-6.3 Astra, Gemini 4 Neon, Claude Opus, generic) in four modes: plan, build, prompt, and review.

## 触发场景

- Create deterministic, code-driven 3D animations, 2D explainers, and software/web/repo product motion videos across macOS, Windows, and Linux for multiple frontier models (GPT-6.3 Astra, Gemini 4 Neon, Claude Opus, generic) in four modes: plan, build, prompt, and review
- Use for 纯代码视频, 代码做视频, 程序化视频, 产品演示视频, 动效短片, C++ Metal, Vulkan, WebGL2, Three.js, Canvas 2D, Video Blueprint, Beat Sheet, seek(t) 确定性渲染, Contact Sheet 抽帧验收, or 跨基模视频提示词
- Enforces Pure-Code Contract, decoupled zero-credential audio, tiered disk preflight, and transparent two-axis degradation
- Excludes Typst slides (touying), offline interactive HTML reports or dashboards (html-artifact), numeric data charts (academic-figure), academic diagram prompts (academic-diagram-prompt), and pure text-to-video diffusion generators (Sora, Veo, Kling)

## 元数据

| 字段 | 值 |
| --- | --- |
| 名称 | `code-video` |
| 分类 | `docs-writing-publishing` (文档写作与发布) |
| 版本 | `1.0.0` |
| 标签 | `programmatic-video`, `motion-graphics`, `code-video`, `multi-model`, `cross-platform`, `deterministic-rendering`, `product-demo` |

## 安装命令

```bash
npx skills add bahayonghang/my-claude-code-settings/skills --skill code-video
```

## 目录内容

| 路径 | 类型 | 文件数 | 说明 |
| --- | --- | ---: | --- |
| `skills/docs-writing-publishing/code-video/agents` | 目录 | 1 | 配套 agent |
| `skills/docs-writing-publishing/code-video/evals` | 目录 | 2 | 评测样例 |
| `skills/docs-writing-publishing/code-video/README.md` | 文件 | 1 | 顶层文件 |
| `skills/docs-writing-publishing/code-video/references` | 目录 | 12 | 引用资料 |
| `skills/docs-writing-publishing/code-video/reports` | 目录 | 4 | 顶层目录 |
| `skills/docs-writing-publishing/code-video/scripts` | 目录 | 1 | 可执行脚本 |
| `skills/docs-writing-publishing/code-video/tests` | 目录 | 15 | 自动化测试 |

## 脚本、引用与测试资源

| 资源 | 路径 | 用途 |
| --- | --- | --- |
| agents | `skills/docs-writing-publishing/code-video/agents` | 配套 agent |
| evals | `skills/docs-writing-publishing/code-video/evals` | 评测样例 |
| references | `skills/docs-writing-publishing/code-video/references` | 引用资料 |
| scripts | `skills/docs-writing-publishing/code-video/scripts` | 可执行脚本 |
| tests | `skills/docs-writing-publishing/code-video/tests` | 自动化测试 |

## 验证方式

```bash
just skills-check
just python-check
just ci
```

此 skill 没有检测到 `tests/*.mjs`；如新增 Node 测试，请让 `just node-test` 覆盖它。

## 源码路径

- `skills/docs-writing-publishing/code-video/SKILL.md`
- `skills/docs-writing-publishing/code-video`
