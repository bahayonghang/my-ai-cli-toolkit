# cross-review

> 此页由 `docs/scripts/sync_docs_catalog.py` 从 `SKILL.md` 自动生成。

## 用途概览

Use when the user asks to review code: uncommitted changes, the whole repo, a commit, a branch baseline or a GitHub PR (审查一下我的改动、帮我审查这个 PR).

## 触发场景

- the user asks to review code: uncommitted changes, the whole repo, a commit, a branch baseline or a GitHub PR (审查一下我的改动、帮我审查这个 PR)
- Without a named reviewer the current agent is the internal reviewer and calls no external CLI
- A named reviewer runs its local CLI: GPT or Codex, Claude Code (claude-code), Grok Build, Antigravity (agy), Pi, OMP, OpenCode or Droid (使用 GPT 审查、让 Claude Code 审查)
- ask first when a brand name could mean several CLIs

## 元数据

| 字段 | 值 |
| --- | --- |
| 名称 | `cross-review` |
| 分类 | `development-workflows` (开发工作流) |
| 版本 | `0.4.0` |
| 标签 | `code-review`, `git`, `pull-request`, `multi-agent`, `agent-cli` |

## 安装命令

```bash
npx skills add bahayonghang/my-claude-code-settings/skills --skill cross-review
```

## 目录内容

| 路径 | 类型 | 文件数 | 说明 |
| --- | --- | ---: | --- |
| `skills/development-workflows/cross-review/agents` | 目录 | 1 | 配套 agent |
| `skills/development-workflows/cross-review/evals` | 目录 | 2 | 评测样例 |
| `skills/development-workflows/cross-review/manifest.json` | 文件 | 1 | 顶层文件 |
| `skills/development-workflows/cross-review/planning` | 目录 | 5 | 顶层目录 |
| `skills/development-workflows/cross-review/README.md` | 文件 | 1 | 顶层文件 |
| `skills/development-workflows/cross-review/references` | 目录 | 2 | 引用资料 |
| `skills/development-workflows/cross-review/reports` | 目录 | 15 | 顶层目录 |
| `skills/development-workflows/cross-review/scripts` | 目录 | 26 | 可执行脚本 |
| `skills/development-workflows/cross-review/tests` | 目录 | 24 | 自动化测试 |

## 脚本、引用与测试资源

| 资源 | 路径 | 用途 |
| --- | --- | --- |
| agents | `skills/development-workflows/cross-review/agents` | 配套 agent |
| evals | `skills/development-workflows/cross-review/evals` | 评测样例 |
| references | `skills/development-workflows/cross-review/references` | 引用资料 |
| scripts | `skills/development-workflows/cross-review/scripts` | 可执行脚本 |
| tests | `skills/development-workflows/cross-review/tests` | 自动化测试 |

## 后端能力表

由 `docs/scripts/sync_docs_catalog.py` 读取 `scripts/backends/` 中的后端记录生成；`backends --json` 读取同一份记录，本表各项与其静态字段一致。是否已安装与 CLI 版本只在运行时由 `backends` 探测，不写入本表。

| 后端 | 结构化输出 | 隔离控制缺口 | 默认 model / effort | 证据级别 |
| --- | --- | --- | --- | --- |
| **Antigravity** `antigravity`<br>别名 `agy`<br>可执行文件 `agy` | `native-schema`<br>回包 `stdout` | · 1.5.20 帮助未列出临时会话开关：每次运行都会以 conversation_id 保存在本机会话记录中（可用 `agy conversations clean` 清理），CLI 日志写入用户目录<br>· 帮助未列出关闭用户级 MCP 服务器、插件、hooks 与全局规则的开关：它们仍会加载，MCP 调用被 deny 规则拦截，hooks 脚本仍可能运行<br>· 帮助未列出移除内置工具的开关：模型仍能看到工具清单，调用由 strict 与 deny 规则拒绝<br>· `--sandbox` 在本机不支持终端沙箱时不生效（官方参考：v1.4.4+ 无沙箱时无效果） | model CLI 默认<br>effort `high`（可选 low、medium、high、xhigh、max）<br>检索 2026-11-29：[antigravity.google/docs/cli/headless](https://antigravity.google/docs/cli/headless/)、[antigravity.google/docs/cli/commands/effort](https://antigravity.google/docs/cli/commands/effort/)、[antigravity.google/docs/models](https://antigravity.google/docs/models/)<br>说明：默认 model 为 None（沿用 CLI 默认）：官方文档没有针对代码审查的模型推荐，模型页推荐的日常开发默认 Orchestrator 使用固定推理预算、不接受 effort，且默认模型随账户计划不同。 | `live` · 2026-11-29<br>CLI `1.5.20` · 夹具 `double-plus-two-v1`<br>model CLI 默认 · effort `high`<br>命中目标行 |
| **Claude Code** `claude`<br>别名 `claude-code`<br>可执行文件 `claude` | `native-schema`<br>回包 `stdout` | · 管理员托管（policy）设置与受管插件的 hooks 在 `--safe-mode` 下仍会生效<br>· 用户 settings.json 仍会加载（认证、env、权限、模型设置），未用 `--restricted` / `--setting-sources`，以免丢失其中的认证与提供方配置，服务商检测只读其 env 块且只报告变量名，管理员托管设置与项目设置的 env 不在检测范围内<br>· 结构化输出依赖 Claude Code 自动加入的 StructuredOutput 工具，`--tools ""` 不移除它<br>· 安全分类器触发或管理员模型限制时，CLI 可能自行改用其他模型，以 CLI 输出中观测到的 model 为准<br>· 子进程继承调用方环境（含 ANTHROPIC_* / CLAUDE_CODE_* 网关、认证与宿主会话变量），适配器不清除 | model `opus`<br>effort `high`（可选 low、medium、high、xhigh、max）<br>检索 2026-11-29：[code.claude.com/docs/en/model-config#model-aliases](https://code.claude.com/docs/en/model-config#model-aliases)、[code.claude.com/docs/en/model-config#choose-an-effort-level](https://code.claude.com/docs/en/model-config#choose-an-effort-level) | `help-only` · 2026-11-29<br>CLI `2.1.332 (Claude Code)` · 夹具 `double-plus-two-v1`<br>原因：2026-11-29 用共享夹具 double-plus-two-v1 实测两次（Windows，2.1.332，opus / high），两次 CLI 都未报参数错误并发出了请求，但都没有答复：一次在 Claude Code 桌面宿主内运行，子进程继承宿主的 ANTHROPIC_AUTH_TOKEN 被拒（401 Invalid bearer token）；一次去掉宿主注入的 ANTHROPIC_* / CLAUDE* 变量后重跑，用户 settings.json 中配置的网关返回 HTTP 429（服务不可用）。不能计为 live；参数依据 2.1.332 帮助 |
| **Codex** `codex`<br>别名 `gpt`<br>可执行文件 `codex` | `native-schema`<br>回包 `file` | · 0.172.0 帮助未列出关闭技能发现的开关；用户级技能目录仍可能被列出，但 shell 已禁用，技能脚本无法执行<br>· 模型仍可使用 Codex 内置的只读文件查看能力，范围受只读沙箱与临时目录限制 | model `gpt-6.2-sol`<br>effort `high`（可选 low、medium、high、xhigh、max）<br>检索 2026-11-29：[learn.chatgpt.com/docs/whats-new/gpt-62-astra-sol](https://learn.chatgpt.com/docs/whats-new/gpt-62-astra-sol)、[learn.chatgpt.com/docs/models](https://learn.chatgpt.com/docs/models) | `live` · 2026-11-29<br>CLI `codex-cli 0.172.0` · 夹具 `double-plus-two-v1`<br>model `gpt-6.2-sol` · effort `high`<br>命中目标行 |
| **Droid** `droid`<br>可执行文件 `droid` | `prompt-constrained`<br>回包 `stdout` | · 厂商文档列出的 `--disable-builtin-skills`、`--only-tools`（及 `--add-tools` / `--remove-tools`）不在本机 0.101.0 帮助中，未采用；只能用 `--disabled-tools` 停用 Skill 工具，内置技能本身未被移除<br>· Task 子代理工具只在配置了自定义 droid 时注册，而 `--disabled-tools` 遇到未注册的工具名会令整次运行失败，故未停用；本机有自定义 droid 时评审者仍可能派出子代理<br>· 帮助没有忽略用户配置的参数：`~/.factory/settings.json`（默认模型、customModels、权限规则）、自定义 droid、用户技能与 `mcp.json` 中的 MCP 服务器仍会加载（MCP 工具未逐一停用）；`--settings` 只叠加不替换<br>· 帮助没有不保存会话的参数：2026-11-29 实测，即使运行以认证失败结束，droid exec 也在 `~/.factory/sessions/<按临时目录路径命名的子目录>/` 写入会话 jsonl 与 settings.json，临时目录删除后仍保留；`cloudSessionSync: false` 是否生效无法从 `-o json` 输出核实<br>· 没有操作系统级只读沙箱：只读依赖默认自治级别与停用工具，droid 进程以当前用户权限运行<br>· 组织托管设置（最高自治级别、托管 hooks、模型策略）可覆盖以上控制 | model CLI 默认<br>effort `medium`（可选 low、medium、high、xhigh、max）<br>检索 2026-11-29：[docs.factory.com/automations/code-review-ci](https://docs.factory.com/automations/code-review-ci)、[docs.factory.com/droid-exec/overview](https://docs.factory.com/droid-exec/overview)<br>说明：文档 deep 预设的别名 `openai-latest-balanced` 不在本机 0.101.0 帮助的模型列表中，2026-11-29 用共享夹具实测时 `droid exec -m openai-latest-balanced` 在认证之前即以模型被拒退出（退出码 1），故默认模型改为 CLI 默认（0.101.0 帮助为 claude-opus-4-6，可被 Factory 设置覆盖）；effort 仍取该预设的 medium | `help-only` · 2026-11-29<br>CLI `0.101.0` · 夹具 `double-plus-two-v1`<br>原因：本机 droid 未登录：2026-11-29 在 Windows 上用共享夹具 double-plus-two-v1 实跑 0.101.0 两次，默认别名 openai-latest-balanced 被拒（退出码 1）；改用 CLI 默认模型后以认证失败退出（退出码 1，未登录且未设置 FACTORY_API_KEY），没有取得评审答复。参数依据 `droid --help` / `droid exec --help`，`-o json` 结果对象字段与停用的工具名依据 Factory 文档与 0.101.0 程序内文本核对，未经实跑验证 |
| **Grok Build** `grok`<br>可执行文件 `grok` | `native-schema`<br>回包 `stdout` | · 1.0.94 帮助未列出忽略用户配置或停用 MCP 服务器 / 插件 / hooks / 技能的开关：`~/.grok/config.toml` 与 `~/.claude/settings.json` 中的 MCP 服务器、插件和 hooks 仍会加载（MCP 调用已被 deny 规则拒绝），技能仍可被列出<br>· 帮助未列出不保存会话的开关：本次会话转录仍写入 `~/.grok/sessions`<br>· Windows 上没有 grok 沙箱机制（同版本文档只列 Linux Landlock 与 macOS Seatbelt）：`--sandbox strict` 在 Windows 不限制文件与网络访问，只读边界依赖工具白名单、deny 规则与 dontAsk<br>· 组织下发的 requirements.toml 或托管配置可覆盖以上参数 | model `grok-4.7`<br>effort `high`（可选 low、medium、high、xhigh）<br>检索 2026-11-29：[docs.x.ai/developers/grok-4-7](https://docs.x.ai/developers/grok-4-7)、[docs.x.ai/developers/model-capabilities/text/reasoning](https://docs.x.ai/developers/model-capabilities/text/reasoning)<br>说明：1.0.94 随附的用户指南仍写新会话默认 grok-4.5；按 xAI 在线文档取 grok-4.7 | `live` · 2026-11-29<br>CLI `grok 1.0.94 (49fbe53cca3a)` · 夹具 `double-plus-two-v1`<br>model `grok-4.7` · effort `high`<br>命中目标行 |
| **OMP** `omp`<br>可执行文件 `omp` | `prompt-constrained`<br>回包 `stdout` | · 未使用 profile（不传 `--profile`，未设 OMP_PROFILE）：沿用默认 profile 的登录与设置；`--profile` 的空隔离 profile 会同时隔离认证、断开现有登录，故不默认切换<br>· OMP 没有只读沙箱参数；只读依赖禁用工具，OMP 进程本身仍以当前用户权限运行<br>· 帮助没有禁用 MCP 的参数：本机 19.0.1 的 `--no-tools` 只禁内置工具，用户配置（含 OMP 从其他 agent 配置中发现）的 MCP 服务器仍会启动，其工具可能对模型可用；`--offline` 也不拦 MCP 外连（上游 CHANGELOG 记载 19.2.0 起 `--no-tools` 同时停用 MCP）<br>· 无法用参数忽略用户设置：默认模型、`retry.fallbackChains`（默认为空，配置后可能在报错时换用其他模型）、advisor 与记忆后端等仍按用户设置生效；实际 model / provider 按事件流最终助手消息记录（来源：CLI 输出）；名单指定 model= 而事件流报告的模型名不含所请求的模型时，该评审者失败（模型被拒），不采用回落模型的答复 | model CLI 默认<br>effort `high`（可选 low、medium、high、xhigh、max）<br>检索 2026-11-29：[github.com/can1357/oh-my-pi/blob/main/docs/cli-reference.md](https://github.com/can1357/oh-my-pi/blob/main/docs/cli-reference.md)、[github.com/can1357/oh-my-pi/blob/main/docs/models.md](https://github.com/can1357/oh-my-pi/blob/main/docs/models.md)、[github.com/can1357/oh-my-pi/blob/main/docs/settings.md](https://github.com/can1357/oh-my-pi/blob/main/docs/settings.md)<br>说明：OMP 是多服务商 CLI，帮助与文档没有面向代码审查的模型推荐：model 沿用 OMP 配置；effort 取 high，与规格默认值初稿及 OMP 自身默认思考级别一致（来源：本机帮助，2026-11-29），并显式传入，不受用户改过的默认级别影响 | `live` · 2026-11-29<br>CLI `omp/19.0.1` · 夹具 `double-plus-two-v1`<br>model `grok-4.7` · effort `high`<br>命中目标行 |
| **OpenCode** `opencode`<br>可执行文件 `opencode` | `prompt-constrained`<br>回包 `stdout` | · OpenCode 没有只读沙箱或移除工具的参数：只读依赖上述 deny 与 policy 规则，模型可能仍看到工具清单（调用被拒），OpenCode 进程以当前用户权限运行<br>· 无法忽略用户级配置：系统与全局 `~/.config/opencode` 配置、上级目录与 `~/.opencode` 中的配置、用户级 AGENTS.md 等指令文件、`~/.claude` / `~/.agents` 目录内容与插件仍会加载；插件代码不受 policy 沙箱约束（未用 `plugin.use` 拒绝，以免停用内置服务商插件）；更高权威配置中显式的 allow 策略可解除本次的 deny<br>· 会话无法设为临时：每批在 OpenCode 数据库保存一个归档会话（`opencode session list` 仍会列出，可用 `opencode session delete <id>` 删除）<br>· 单批超时由公共执行器停止本次 run 的进程树（含私有服务）；已发往服务商的请求无法撤回，超时提示不区分卡住原因 | model CLI 默认<br>effort 不施加（可选 low、medium、high、xhigh、max）<br>检索 2026-11-29：[opencode.ai/docs/models](https://opencode.ai/docs/models/)、[opencode.ai/docs/cli/commands](https://opencode.ai/docs/cli/commands)<br>说明：OpenCode 是多服务商 CLI，文档没有面向代码审查的模型推荐：model 沿用 OpenCode 配置；effort 只能以 `#variant` 附在显式模型上且可用 variant 随模型而异，故默认不施加（与 cross-review 规格的默认值初稿一致） | `help-only` · 2026-11-29<br>CLI `opencode v2.4.2` · 夹具 `double-plus-two-v1`<br>原因：2026-11-29 用共享夹具 double-plus-two-v1 实测一次（Windows，opencode v2.4.2，未指定 model / effort，沿用 OpenCode 配置）：参数、私有服务与临时项目配置均被接受，提示经 stdin 送达，但 CLI 以退出码 1 报告 OpenCode 免费额度已用尽（Free usage limit reached），本机未连接其他服务商，没有答复，不能计为 live。运行后用户已有的后台服务（`opencode serve --service`）仍在运行，未残留本次的私有服务进程；这次运行以额度错误结束而不是超时，单批超时停止本次 run 只在替身 CLI 上验证，真实 CLI 的超时取消未观测；参数依据 2.4.2 帮助与源码 |
| **Pi** `pi`<br>可执行文件 `pi` | `prompt-constrained`<br>回包 `stdout` | · Pi 没有只读沙箱参数；只读依赖禁用全部工具（模型没有可调用的工具），Pi 进程本身仍以当前用户权限运行<br>· 无法忽略用户级配置：settings.json 的默认提供方 / 模型 / 思考级别、models.json、SYSTEM.md 与 APPEND_SYSTEM.md 仍生效；`--agent-dir` 会同时切走 auth.json 与登录，故不使用 | model CLI 默认<br>effort `high`（可选 low、medium、high、xhigh、max）<br>检索 2026-11-29：[github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/cli.md](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/cli.md)、[github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/settings.md](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/settings.md)<br>说明：Pi 是多服务商 CLI，文档没有面向代码审查的模型或思考级别推荐：model 沿用 Pi 配置；effort 取 high，与 cross-review 规格的默认值初稿一致（需要复核的多步审查） | `live` · 2026-11-29<br>CLI `1.7.0` · 夹具 `double-plus-two-v1`<br>model `gpt-6.2-astra` · effort `high`<br>命中目标行 |

### 可用性（运行时由 `backends` 探测）

- `not-installed`：PATH 中找不到该后端的可执行文件
- `installed`：PATH 中找到可执行文件，版本由 `--version` 探测，不代表已登录或额度可用
- `unsupported`：已安装，但后端记录写明该 CLI 无法无人值守评审，并给出原因

### 证据级别

- `live`：用共享回归夹具真实运行并取得有效答复，记录日期、CLI 版本、夹具标识、model、effort 与是否命中目标行
- `help-only`：参数只依据 CLI 帮助与厂商文档核对，没有取得有效的真实运行，并写明原因，帮助探测不会把级别提升为 live
- `none`：既没有真实运行，也没有帮助核对，并写明原因

### 结构化输出方式

- `native-schema`：CLI 按结果 JSON Schema 约束最终答复，再经共享校验
- `prompt-constrained`：schema 内嵌在提示中，从答复严格提取唯一 JSON 对象（不做修复），再经共享校验

### 服务商披露

- `disclose-only`：报告写明每名评审者的证据发往哪个服务商及来源（适配器固定、显式指定、环境变量或 CLI 输出）；后端名不等于服务商，服务商只披露，不拦截发送
- `unknown`：适配器规则、显式 model、环境变量与 CLI 输出都无法核实服务商；用户已点名该后端，unknown 不阻止发送

### 默认 model / effort

- `precedence`：名单中用户指定的值 &gt; 后端记录中按厂商文档检索的默认值（带来源与检索日期）&gt; CLI 自身默认
- `stale`：厂商更新模型后默认值会过时：打开记录中的来源链接复核声明，过时则用名单的 `model=` / `effort=` 覆盖，并更新后端记录的默认值、来源与检索日期；CLI 拒绝模型时该评审者失败，不会换用其他模型

## 验证方式

```bash
just skills-check
just python-check
just ci
```

此 skill 没有检测到 `tests/*.mjs`；如新增 Node 测试，请让 `just node-test` 覆盖它。

## 源码路径

- `skills/development-workflows/cross-review/SKILL.md`
- `skills/development-workflows/cross-review`
