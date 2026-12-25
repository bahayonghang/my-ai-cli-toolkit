# cross-review

让当前 agent 或本机已安装的外部 agent CLI 审查同一份冻结的 Git 证据。每次运行都在目标仓库的 `reports/cross-review/` 留下同名的 UTF-8 Markdown 和离线 HTML。每名评审者一节，并排列出，不合并、不重排；两名及以上评审者命中同一 `path:line` 时另列“交叉对照”。另一位 agent 拿到路径即可查看比较版本、输入清单、发现和待复核事项。

评审者可以是当前 agent 自己（`internal`），也可以是八个外部后端：Codex、Claude Code、Grok Build、Antigravity、Pi、OMP、OpenCode、Droid。外部 CLI 只在用户点名后调用。本技能 0.2.0 由 `codex-review`（[#70](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/70)）改名扩展而来（[#76](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/76)）；旧报告留在 `reports/codex-review/`，只给范围的旧调用仍等同 Codex 评审。

[查看 0.1.0 真实 CLI 生成、已复核的示例报告](reports/example-review.md)

可维护性评审会追踪同一条约定的可达入口，给出导致结果分叉的输入和验证步骤。每次 `prepare` 将安装包内的[评审准则](references/review-criteria.md)冻结为 `prompt.md`。内部、叶子和具名外部评审者共用这份准则。更新技能后，原运行重试仍读取原件。

[查看合成书架 CLI 的实际内部评审、命令行复核和生成方式](reports/shelf-import-review.md)

性能评审沿正常入口推导读取、解析等操作随输入增长的次数，并说明哪些影响需要代表性负载实测。[路径索引器的评审和计数复核](reports/path-index-review.md)

异步响应或可重试写入涉及状态归属时，评审者会追踪一次具体的完成顺序，核对已有的版本和去重检查。[桌面预览乱序与索引中断后的重试实测](reports/state-recovery-review.md)

## 你可以直接这样说

| 请求 | 评审者 | 做法 |
| --- | --- | --- |
| 审查一下我还没提交的改动 / 帮我审查这个 PR | 当前 agent（`internal`） | prepare → 逐批 submit → finalize，不调用任何外部 CLI |
| 使用 GPT 审查整个仓库 / 让 Codex 审查这个 commit | `codex` | 本机 Codex CLI |
| 让 Claude Code 审查 PR #42 | `claude` | 本机 Claude Code，headless |
| 用 agy 审查当前分支相对 origin/main 的改动 | `antigravity` | 本机 Antigravity CLI |
| 用 Grok 审查这个提交，推理强度 xhigh | `grok,effort=xhigh` | 名单里写明 effort |
| 你和 Codex 交叉评审这次改动 | `internal` + `codex` | 同一份证据，报告末尾列交叉对照 |
| 交叉评审一下（没有点名外部评审者） | 先询问 | 运行 `backends` 列出已安装的后端，用户选定后才发送证据 |
| 让 Gemini 审查 | 先询问 | 品牌名可能对应多个 CLI，不猜 |

Pi、OMP、OpenCode、Droid 同样按名字点名。审查范围在请求中说明，未说明时为未提交改动：

| 范围 | 实际输入 |
| --- | --- |
| 未提交改动（默认） | 分别读取暂存 diff、未暂存 diff 和未被忽略的新文件 |
| 整个仓库 | 当前磁盘上 Git 已跟踪和未忽略的新文件，含未修改的源码 |
| 单个 commit | 该提交与第一父提交的差异，根提交与空树比较 |
| 分支基线 | 本地基线与 HEAD 的 merge-base 到 HEAD |
| GitHub PR 编号或 URL | GitHub 返回的固定版本，支持 fork PR |

命令、参数位置和 `--focus` 示例见 [SKILL.md](SKILL.md)。

## 评审者名单与分步运行

一次运行先用 `prepare` 冻结证据包与评审者名单，再由名单中的外部评审者各自 `run`、内部评审者逐批 `submit`，最后 `finalize` 渲染一份报告。名单写法为 `<backend>[:<label>][,model=<id>][,effort=<level>]`，别名 `gpt`、`claude-code`、`agy` 分别指 `codex`、`claude`、`antigravity`。证据包位于 `reports/cross-review/.runs/<run-id>/`，并为每个冻结文件、关注点和名单记录 SHA-256；任何改动都会让 `run` / `submit` / `finalize` 拒绝继续。一步式 `--reviewer <spec> <scope>` 只接受外部后端；名单含 `internal` 时只能分步。

共享回归夹具 `double-plus-two-v1`（`scripts/regression_fixture.py`）用于各后端的真实运行：它只包含一个合成的 `mathutil.py`，最后一次提交把 `double(n)` 改成 `n + 2`，目标行为 `mathutil.py:3`。

## 后端能力

各后端的结构化输出方式、隔离控制缺口、默认 model / effort 及来源与检索日期、证据级别及日期，连同可用性与证据级别的定义，见文档页的后端能力表：[中文](../../../docs/skills/development-workflows/cross-review.md#后端能力表) · [English](../../../docs/en/skills/development-workflows/cross-review.md#backend-capability-table)。这张表由 `docs/scripts/sync_docs_catalog.py` 从 `scripts/backends/` 的后端记录生成，与 `backends` 命令读取同一份记录，本文不另抄一份。本机是否安装、CLI 版本只在运行时探测：

```text
python "<skill-dir>/scripts/review.py" backends
python "<skill-dir>/scripts/review.py" backends --json
```

### model / effort 与服务商

- **取值优先级**：名单中用户指定的值 > 后端记录中按厂商文档检索的默认值（带来源与检索日期）> CLI 自身默认
- **复核默认值**：厂商更新模型后默认值会过时：打开记录中的来源链接复核声明，过时则用名单的 `model=` / `effort=` 覆盖，并更新后端记录的默认值、来源与检索日期；CLI 拒绝模型时该评审者失败，不会换用其他模型
- **服务商披露**：报告写明每名评审者的证据发往哪个服务商及来源（适配器固定、显式指定、环境变量或 CLI 输出）；后端名不等于服务商，服务商只披露，不拦截发送
- **unknown**：适配器规则、显式 model、环境变量与 CLI 输出都无法核实服务商；用户已点名该后端，unknown 不阻止发送

## 安装与运行

在本工具集根目录运行 `python scripts/install_projects.py --skill cross-review --project .`。从未发布的本地 checkout 也可用 `npx skills add . --skill cross-review`。

- 必需：Python 3.9+ 与 Git。内部评审只需要这两项。
- 可选：每个外部 CLI 都是可选依赖，只有点名该后端时才需要它在 PATH 中并已登录。缺少时该评审者失败并提示要检查的命令，其他评审者不受影响。
- 审查 GitHub PR 还需要可读目标 PR 的 `gh` 和 Git 网络访问。

脚本把已选证据经 stdin 或临时文件交给点名的 CLI，由其模型服务处理。审查进程在只含提示与 schema 的临时目录运行，施加该 CLI 提供的最强只读控制（只读沙箱、禁用工具、禁用插件与技能、临时会话、忽略用户配置），从不传自动批准、跳过权限或 yolo 类参数；CLI 做不到的控制写入报告的隔离缺口。用户文本不进入命令行参数。

小改动通常只需一批。全仓文本和较大 diff 按约 64 KB 分批，每名外部评审者串行处理，耗时随批次数增长，每批预留几十秒到数分钟。单批默认超时 900 秒，可在子命令前给 `--timeout 秒数`；超时只终止本次运行启动的进程树。单文件或单份补丁超过 1 MiB、物理行编码后超过 48 KB 时记入跳过清单。评审者引用超出本批证据的行号会进入“待定位”。

## 如何复核

打开 stdout 给出的 Markdown，或从报告顶部打开同名 HTML。在浏览器中用目录跳到评审者或发现，用 Tab 和 Enter 也可导航。在每名评审者一节中按优先级阅读问题、位置和验证方法，并留意该节的 model、服务商与隔离缺口。对照 Git 端点或相同工作区快照复核，再把发现 ID、结论和依据追加到“复核记录”。界面动画、帧率与可访问性按实际运行结果判断。记录结论后运行下列命令，刷新同一版 HTML。将 Markdown 单独复制到可写目录并改名后，刷新仍会生成顶部链接指定的 HTML。原版 Markdown 也在同一目录时，请把改名副本移到单独目录再刷新。重复 finalize 会分配新的编号，例如 `<run-id>.2.md` 和 `<run-id>.2.html`。如果发布途中进程退出，重试同一运行的 finalize 会先补齐中断的版本。目录中的 `.cross-review.lock` 会保留，进程退出时系统自动释放锁。

```text
python "<skill-dir>/scripts/review.py" refresh-html "<报告.md>"
```

**Reading the offline report.** Open the Markdown path printed by the review command and follow the link at the top to its HTML sibling. Both files include the same reviewer sections, findings, priorities, verification steps and limits, including partial or failed runs. In a browser, use Tab and Enter to jump to a reviewer or finding. Append the finding ID, conclusion and evidence under `复核记录` in the Markdown, then run the command above with the path to that file. To refresh a renamed copy, use a writable directory separate from the original Markdown. Refresh writes the HTML filename linked at the top of the Markdown. Repeating finalize creates a new numbered pair and completes an interrupted edition for that run first. Publishing and refreshing leave a `.cross-review.lock` file in the directory. The operating system releases its lock when the process exits.

[查看跨项目对照、断网浏览器验收及成对样例 / Cross-project comparison and sample reports](reports/offline-acceptance.md)

- `complete`：每名评审者的所有批次都收到有效结果、全部定位，且没有跳过项；问题数可为零，也可大于零。
- `empty`：范围内没有改动，不调用评审者。
- `partial`：部分批次无效、有待定位、某名评审者失败或从未运行，或只有被跳过的输入（二进制、非 UTF-8、凭据类文件名、重定向、过大或不可读）。
- `failed`：取证失败，或全部评审者都没有得到有效结果。partial 与 failed 都返回退出码 2。
- 报告内的 SHA-256 标识实际收集的证据，工作区继续变化后应重跑。文件名过滤只覆盖常见凭据名；提交给模型的内容适用该仓库平时的代码访问约定。
- `reports/cross-review/` 与旧的 `reports/codex-review/` 无论是否被忽略、是否受 Git 跟踪，都不会进入送审证据。本工具集已忽略这两个输出路径；在其他仓库，证据包目录未被忽略时 `prepare` 会警告，技能不修改 `.gitignore`。

### 交接 Prompt（先核验、后修改）

当本次运行状态为 `complete` 且有发现，或为 `partial` 且有发现/待定位条目时，回复末尾附带单个顶层 `text` 代码块交接 Prompt（模板见 [references/handoff-prompt.md](references/handoff-prompt.md)），发送前经 `scripts/lint_review_handoff.py --final-response` 校验至 0 error。新会话收到该 Prompt 后，必须先对照当前代码与指纹检查漂移、逐条独立分析与验证每条发现（给出「核验通过 / 部分成立 / 核验不通过・驳回 / 已过时 / 待实测」五态裁决；多评审者 `交叉对照` 命中仅提高优先级、不等于实证），将结果追加到 `## 复核记录` 并运行 `refresh-html`，**只有核验通过项才允许修改代码**；被驳回、已过时或待实测条目严禁盲改。`empty`、`failed` 或零发现时不输出修复交接 Prompt。

## Troubleshooting

| 现象 | 检查 |
| --- | --- |
| 某名评审者显示找不到 CLI | 在同一终端运行 `<exe> --version`；`backends` 显示 availability 为 not-installed 时把 CLI 加入 PATH 后重跑该评审者 |
| 登录失效、额度用尽或达到用量限制 | 按该节的失败提示运行登录检查命令（例如 `codex login status`、`claude auth status --text`、`pi auth check --provider <provider>`、`omp models`；登录用 `claude auth login`、`pi auth login <provider>`、`omp login <provider>`），处理后对同一 run-id 再次 `run` |
| Claude Code 在宿主内调用返回 401 | Claude Code 沿用本机认证（`claude auth login` OAuth/keychain、API key、`apiKeyHelper`、`CLAUDE_CODE_OAUTH_TOKEN` 或 Bedrock/Vertex/Foundry 凭据）；环境变量 `ANTHROPIC_AUTH_TOKEN` / `ANTHROPIC_API_KEY` 优先于本机登录，在未设置这些变量的终端重跑该评审者 |
| 模型被拒或 effort 不受支持 | 用名单的 `model=` 指定该 CLI 可用的模型；不支持的 effort 在调用前就会列出可选级别 |
| 服务商为 unknown | 按该节写明的来源检查环境变量或显式 model；unknown 只是披露，不会阻止发送 |
| PR 读取失败 | 核对 URL、`gh auth status` 和 Git 读取权限；基线参数用本地已存在的引用 |
| 报告中的行号已变化 | 按报告记录的 SHA 查看提交；工作区报告对照当时内容，或重新审查 |

## 验证与证据

- 各后端的验证级别、真实运行记录与未实测原因见[交付记录](reports/creation-handoff.md)。
- `python -m unittest discover -s skills/development-workflows/cross-review/tests -v` 用真实 Git 与替身 CLI 检查送审输入、每个后端的参数、失败、分批及状态。这样串行跑约 9 分钟；`tests/.unittest-parallel` 标记让 `just python-test` 把各测试模块作为并行进程运行。
- 项目验收运行 `just ci`；作者工具的 `validate_skill.py` 用于检查技能包。0.1.0 的开发范围见[规格与 tickets](planning/spec.md)，0.2.0 的规格是 [#76](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/76)。方法参考和取舍见[调研记录](reports/prior-art-research.md)。

创作方法来源：qiaomu-meta-skill，Copyright (c) 向阳乔木。[X](https://x.com/vista8) · [GitHub](https://github.com/joeseesun/)

## 供票据审查复用的 CLI 入口

`scripts/review_batch.py --reviewer SPEC` 从 stdin 接收 protocol 1 的提示、证据与结果 schema，调用点名的后端后返回答复及实际运行信息。票据包负责验证返回的票号、批次与证据。此入口不会启动 Git 范围审查或生成代码审查报告。

单批时限与独立入口一致，默认 900 秒，可用 `--timeout` 指定正整数秒数。宿主还需给版本探测、启动和清理预留时间。审阅失败时退出码为 2，stderr 末行是含 `error_type` 和 `reason` 的 JSON。超时时另有 `tree_stopped`，只有 `true` 表示已确认进程树停止。桥接器本身不重试。

登录失效和额度耗尽分别记为 `auth` 和 `quota`。只有明确的临时网络错误码（`ECONNRESET`、`EAI_AGAIN` 或 `ETIMEDOUT`）才记为 `network`。诊断文本中出现「超时」不能证明审阅进程已停止。
