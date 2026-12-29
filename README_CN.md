# My Claude Code Settings

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

跨平台 AI 内容仓库：可安装 skills、平台级 commands/agents/prompts/rules，以及运行时 hooks。

仓库在根目录直接组织内容：

- `skills/`：一方技能目录
- `platforms/<platform>/`：平台级 commands、agents、prompts、rules
- `platforms/claude/hooks/`：Claude Code 运行时 hook 资源
- `rules/`：Claude Code 与 OMP 的共享行为规则；Codex 从全局 `AGENTS.md` 用 `@` 引用。见 [`docs/rules.md`](docs/rules.md)（[English](docs/en/rules.md)）
- `scripts/`：共享的校验与维护脚本

## 快速开始

### 直接从 GitHub 安装 skills

只是想安装 skills 的话，不需要克隆本仓库。

直接安装一方 skills catalog：

```bash
npx skills add bahayonghang/my-claude-code-settings/skills
```

把全部一方 skills 无交互式安装到指定 Agent：

```bash
npx skills add bahayonghang/my-claude-code-settings/skills --skill '*' -g -y -a universal -a antigravity -a claude-code -a kiro-cli -a qwen-code -a trae -a trae-cn
```

### 用 skills-manage 管理 skills

如果你更习惯桌面界面管理 skills，直接用 [skills-manage](https://github.com/iamzhihuix/skills-manage)。

它可以统一管理 `~/.agents/skills/` 共享目录，从 GitHub 导入 skills，并把 skills 安装或链接到已支持的 agent 客户端。

本仓库的 `skills/` 可作为一方 skills 源使用。

### 本地测试时按分类 live-link 一方 skills

克隆本仓库后，可以把选中的 catalog skills live-link 到当前项目。默认目标是项目级 `.agents/skills/`（不会写入 `.agent/`）。其他 agent 目录仅在对应根目录已经存在时才追加链接。如果进程工作目录是用户主目录，命令会拒绝安装，避免写入 `~/.trae/skills` 这类全局目录。

```bash
python scripts/install_projects.py --list
just install-projects --skill git-commit
just install-projects --category git-github-collaboration
python scripts/install_projects.py --project <other-repo> --skill git-commit
```

命令用 `python`，不要用 `python3`。无参数的 `just install-projects` 先选 skills，回车后再选 Agents（默认只勾选当前项目里已经存在的 agent 根）。选择器会显示项目的绝对路径。

安装 [Design Atlas](skills/development-workflows/design-atlas/README.md) 可运行 `python scripts/install_projects.py --project <目标项目> --skill design-atlas`，再开新会话。安装器在 `.agents/skills/` 和已检测到的 `.codex/skills/` 下新建 `app-ui-interactions-not-slides/design-atlas/` 链接。Codex 隐藏描述时，路径仍能说明适用范围。已有的平铺链接会原地复用，项目指令与全局配置保持不变。

用 `systems compare Garden Carbon` 对照 [30 项离线设计规范](skills/development-workflows/design-atlas/references/systems.md)中的两项。查询保留原目录的 206 个可见条目和项目文件。[安装复核](skills/development-workflows/design-atlas/reports/217.md)还包括视觉字号、中文断行、密集层级和字体加载四个交互样例。

用 `effects search 滚动叙事` 离线查 [16 种视觉做法](skills/development-workflows/design-atlas/references/effects.md)。独立创作时，`effects scaffold build-threejs-scroll-worlds --out night` 只写新目录。本地 Three.js 前提、静态退路和授权接入见[交付核对](skills/development-workflows/design-atlas/reports/246.md)。

### 本地校验时再克隆

只有当你要在本地校验或贡献修改时，才需要克隆仓库：

```bash
git clone https://github.com/bahayonghang/my-claude-code-settings.git
cd my-claude-code-settings

just ci
```

`just ci` 会执行 docs-check、skills-check、python-check、python-test、install-projects-test、node-test、evals-check，然后 `git diff --check`。

## 仓库结构

```text
.
├── skills/             # 一方技能目录
│   └── <category>/<skill-name>/
├── platforms/
│   └── <platform>/
│       ├── commands/   # 平台 command / workflow 源（存在时）
│       ├── agents/     # 平台 agent 定义（存在时）
│       ├── prompts/    # 平台 prompt packs（存在时）
│       ├── rules/      # 平台源里的 rules（存在时）；与仓库根 rules/ 不是同一处
│       └── hooks/      # 运行时 hook 资源（当前位于 platforms/claude/ 下）
├── rules/              # 共享行为规则；说明见 docs/rules.md
├── scripts/            # 共享的校验与维护脚本
└── justfile            # 本地校验入口
```

## 当前技能分类

`skills/` 下的一方 catalog 当前使用以下分类目录：

- `academic-research-tools`
- `development-workflows`
- `developer-tools-integrations`
- `git-github-collaboration`
- `docs-writing-publishing`
- `research-learning-knowledge`

## 平台内容

平台专属源文件位于 `platforms/<platform>/`。消费本仓库的运行时工具负责安装或链接目标解析，因此仓库内不再维护单独的 `platforms.toml` 映射文件。

## License

MIT
