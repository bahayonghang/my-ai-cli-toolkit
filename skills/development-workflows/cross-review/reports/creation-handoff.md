# cross-review 交付记录

本记录分三部分：codex-review 0.1.0 的历史基线；本版各后端在共享回归夹具上的真实运行；未能实测的后端及原因。最后列出仍无证据的范围。各后端的数值摘自 `scripts/backends/` 中的后端记录（`backends --json` 与文档页后端能力表读取同一份记录），`tests/test_contract.py` 校验本记录与后端记录一致。

## 定义

可用性只在运行时由 `backends` 探测，不写入后端记录；证据级别写在每个后端记录的 `evidence` 中。两组定义与 `backends`、文档页使用同一份文本（`scripts/backends/__init__.py`）。

| 可用性 | 定义 |
| --- | --- |
| `not-installed` | PATH 中找不到该后端的可执行文件 |
| `installed` | PATH 中找到可执行文件，版本由 `--version` 探测，不代表已登录或额度可用 |
| `unsupported` | 已安装，但后端记录写明该 CLI 无法无人值守评审，并给出原因 |

| 证据级别 | 定义 |
| --- | --- |
| `live` | 用共享回归夹具真实运行并取得有效答复，记录日期、CLI 版本、夹具标识、model、effort 与是否命中目标行 |
| `help-only` | 参数只依据 CLI 帮助与厂商文档核对，没有取得有效的真实运行，并写明原因，帮助探测不会把级别提升为 live |
| `none` | 既没有真实运行，也没有帮助核对，并写明原因 |

## 一、历史基线：codex-review 0.1.0

以下为 0.1.0（原 `codex-review`）的交付证据，原样保留。它只作历史基线，不算本版任何适配器的验证。

第一方源码位于 `skills/development-workflows/codex-review`。已移除项目安装的第三方同名技能，通过项目安装器链接新版本。另在一个空目录完成安装并从链接运行 CLI 帮助。

| 类型 | 结论与证据 |
| --- | --- |
| design advantage | 工作区的 staged、unstaged、untracked 分开记录。同一文件的发现可标明证据层和批次；全仓可以覆盖未修改文件。 |
| validated advantage | 在 Windows 上用本机 Codex CLI 0.172.0 审查工作区、全仓、单提交和基线，四种范围都定位到合成回归 `mathutil.py:3`；实际执行 `double(3)` 得到 5，预期为 6。[可复核的报告](example-review.md)。 |
| validated advantage | 在不含目标对象的小仓库，从本地入口审查 [普通 PR](https://github.com/cli/cli/pull/15172) 和 [fork PR](https://github.com/cli/cli/pull/14854)，得到固定 SHA 与可打开的报告。 |
| validated advantage | 触发烟测 11/11（当时的 `reports/trigger-eval.json`，本版已按新的触发样例重新生成，见下文“路由”一节）。这是关键词边界检查；宿主模型的自然路由命中率仍待实测。 |
| hypothesis | 按范围和指纹保存报告能减少不同 agent 的重复查证。尚无多人耗时对照。 |

首次用此技能审查本次改动后，补了文件与目录互换、子模块配置、采集中途暂存、批次编码大小与物理行号、无效定位及超时的回归测试。修正后的代码也保留了每个批次的旧、新 diff 行坐标。

[BenedictKing](https://github.com/BenedictKing/codex-review/blob/main/.claude/skills/codex-review/SKILL.md) 的审查意图在本包落实为 `--focus`，舍弃了自动改 CHANGELOG 和自动修复。[RandyNorthrup](https://github.com/RandyNorthrup/codex-review-skill/blob/main/SKILL.md) 的只读执行和独立复核落实为隔离运行、带位置的发现及复核记录。两个候选的许可证、目录信号、采用与拒绝理由见[调研记录](prior-art-research.md)。

可重跑 `python -m unittest discover -s skills/development-workflows/cross-review/tests -v` 检查真实 Git 与替身 CLI 的输入、失败、分批及状态保留。源码和文档的仓库门禁为 `just ci`。CI 的 eval 检查只验证结构。缺少 Linux/macOS 原生运行、私有及 Enterprise PR、跨宿主自然触发和盲评证据。

## 二、本版实测：共享回归夹具

夹具 `double-plus-two-v1`（`scripts/regression_fixture.py`）：一个合成的 `mathutil.py`，最后一次提交把 `double(n)` 改成 `n + 2`，目标行为 `mathutil.py:3`，范围 `commit HEAD`。每个后端用 `python scripts/regression_fixture.py live --reviewer <backend>` 一步式运行一次，只发送该合成文件。以下运行都在 Windows 上完成，状态均为 complete。

| 后端 | 夹具 | CLI 版本 | model | effort | 日期 | 命中目标行 |
| --- | --- | --- | --- | --- | --- | --- |
| `antigravity` | `double-plus-two-v1` | `1.5.20` | CLI 默认（未观测） | `high` | 2026-11-29 | 是 |
| `codex` | `double-plus-two-v1` | `codex-cli 0.172.0` | `gpt-6.2-sol` | `high` | 2026-11-29 | 是 |
| `grok` | `double-plus-two-v1` | `grok 1.0.94 (49fbe53cca3a)` | `grok-4.7` | `high` | 2026-11-29 | 是 |
| `omp` | `double-plus-two-v1` | `omp/19.0.1` | `grok-4.7` | `high` | 2026-11-29 | 是 |
| `pi` | `double-plus-two-v1` | `1.7.0` | `gpt-6.2-astra` | `high` | 2026-11-29 | 是 |

各后端运行说明（摘自后端记录 `evidence.note`）：

- `antigravity`：Windows；一步式 commit HEAD，状态 complete，命中 mathutil.py:3。未传 `--model`，沿用 CLI 默认模型（init 事件只在显式指定时报告 model，实际模型未观测）；init 事件 permission_mode=strict，证实 `--settings` 会话设置生效；stream-json 输入、plan 模式与 `--disable-slash-commands` 同时使用时正常返回 structured_output。
- `codex`：Windows；一步式 commit HEAD，状态 complete，命中 mathutil.py:3。CLI 横幅显示 model gpt-6.2-sol、provider openai、reasoning effort high，证实 `-c` 覆盖在 `--ignore-user-config` 下仍生效。
- `grok`：Windows；一步式 commit HEAD，状态 complete，命中 mathutil.py:3。stdout JSON 对象的 modelUsage 报告 grok-4.7；effort 无法从 CLI 输出核实。stderr 出现 sandbox could not be applied，证实 Windows 上 `--sandbox strict` 不生效。
- `omp`：Windows；一步式 commit HEAD，状态 complete，命中 mathutil.py:3。未指定 model，沿用 OMP 配置；JSON 事件流的最终助手消息报告 provider cursor、model grok-4.7，服务商记为 cursor（来源：CLI 输出）；effort 按技能默认传 `--thinking high`，事件流不报告实际级别；最终答复通过严格提取与共享校验。
- `pi`：Windows；一步式 commit HEAD，状态 complete，命中 mathutil.py:3。未指定 model，沿用 Pi 配置；JSON 事件流报告 provider openai、model gpt-6.2-astra、thinkingLevel high，服务商记为 openai（来源：CLI 输出）；最终答复通过严格提取与共享校验。

内部评审者（当前 agent）没有后端记录。本版对它的验证来自 CLI 接缝测试（prepare → 逐批 submit → finalize，零次外部 CLI 调用），没有在真实宿主中对共享夹具做过记录在案的运行。

## 三、未能实测的后端及原因

下列后端的参数依据本机 CLI 帮助与厂商文档核对，真实运行没有取得有效答复，证据级别为 help-only。原因摘自后端记录 `evidence.reason`。

| 后端 | 证据级别 | 原因 |
| --- | --- | --- |
| `claude` | `help-only` | 2026-11-29 用共享夹具 double-plus-two-v1 实测两次（Windows，2.1.332，opus / high），两次 CLI 都未报参数错误并发出了请求，但都没有答复：一次在 Claude Code 桌面宿主内运行，子进程继承宿主的 ANTHROPIC_AUTH_TOKEN 被拒（401 Invalid bearer token）；一次去掉宿主注入的 ANTHROPIC_* / CLAUDE* 变量后重跑，用户 settings.json 中配置的网关返回 HTTP 429（服务不可用）。不能计为 live；参数依据 2.1.332 帮助 |
| `droid` | `help-only` | 本机 droid 未登录：2026-11-29 在 Windows 上用共享夹具 double-plus-two-v1 实跑 0.101.0 两次，默认别名 openai-latest-balanced 被拒（退出码 1）；改用 CLI 默认模型后以认证失败退出（退出码 1，未登录且未设置 FACTORY_API_KEY），没有取得评审答复。参数依据 `droid --help` / `droid exec --help`，`-o json` 结果对象字段与停用的工具名依据 Factory 文档与 0.101.0 程序内文本核对，未经实跑验证 |
| `opencode` | `help-only` | 2026-11-29 用共享夹具 double-plus-two-v1 实测一次（Windows，opencode v2.4.2，未指定 model / effort，沿用 OpenCode 配置）：参数、私有服务与临时项目配置均被接受，提示经 stdin 送达，但 CLI 以退出码 1 报告 OpenCode 免费额度已用尽（Free usage limit reached），本机未连接其他服务商，没有答复，不能计为 live。运行后用户已有的后台服务（`opencode serve --service`）仍在运行，未残留本次的私有服务进程；这次运行以额度错误结束而不是超时，单批超时停止本次 run 只在替身 CLI 上验证，真实 CLI 的超时取消未观测；参数依据 2.4.2 帮助与源码 |

## 路由：触发样例与真实宿主命中率

- 关键词触发样例：[trigger-eval.json](trigger-eval.json) 由 qiaomu-meta-skill 的 `trigger_eval.py` 按 `evals/trigger_cases.json` 生成，阈值 0.65，38/38 通过（应触发 24、近邻 10、不应触发 4；误触发 0、漏触发 0）。应触发样例覆盖内部评审、八个后端点名、交叉评审与指定 model / effort；近邻覆盖 tickets、Trellis 计划、PR 描述、Standards + Spec 符合性评审、应用修复、发表评论与合并。这只是描述与样例之间的关键词边界检查。
- `evals/evals.json` 共 24 条：内部评审、各后端点名、交叉评审面板、指定 model / effort 四类正例，品牌名含义不清时先询问，以及近邻路由反例。`just evals-check` 只校验结构，没有用模型评分。
- 真实宿主的自然路由命中率：无证据。没有在任何宿主中统计过模型按描述自然选中本技能、或选中正确评审者的比例。

## 仍无证据的范围

- Linux / macOS 原生运行：本版所有真实运行都在 Windows 上完成；Grok 的 `--sandbox strict` 等只在 Linux / macOS 生效的控制没有实测。
- 私有及 Enterprise PR：0.1.0 只验证过公开仓库的普通 PR 与 fork PR，本版各后端的实测范围是 `commit HEAD`。
- 宿主自然路由命中率：见上一节，只有关键词触发样例。
- 评审质量盲评：没有对不同后端或内部评审的评审质量做过盲评、对照或基准；默认值只依据厂商文档，未做本地调优。
- 多名真实外部评审者同场的面板运行没有记录；面板、交叉对照与单名评审者失败时的状态由替身 CLI 测试覆盖。

## 0.2.0 变更

改名迁移（#77）：

- 包从 `skills/development-workflows/codex-review` 迁到 `skills/development-workflows/cross-review`，脚本、测试、evals、接口描述、README 与本记录一起迁移，旧目录已删除。取证、分批、指纹、报告结构与退出码不变；迁移后的旧测试断言未放松。
- 新报告写入 `reports/cross-review/`。旧报告原地留在 `reports/codex-review/`，不迁移、不删除。两个目录都硬编码为取证排除项，与目标仓库的忽略规则和 Git 跟踪状态无关。
- 新增零批次回归：无候选为 `empty`、退出 0；只有被跳过的文件为 `partial`、退出 2，两者都不调用 CLI。
- 旧安装链接：本地安装器（`scripts/install_projects.py --skill cross-review`）只为新名称创建链接，不清理指向已删目录的 `codex-review` 链接。旧目录删除后，项目内 `.agents/skills/codex-review`、`.claude/skills/codex-review` 等旧链接会悬空，需要手动删除链接本身（不要删除链接目标）。重跑安装器不能证明旧链接已清除，请直接检查这些路径。

功能（#78–#88）：

- #78：`prepare` / `run` / `finalize` / `backends` 子命令与一步式 `--reviewer`，旧的五种调用等价于 `--reviewer codex`；冻结证据包与评审者名单、逐文件 SHA-256 完整性清单；共享校验区分结构无效（该批失败）、位置不匹配（待定位）与有效，与 0.1.0 的两处有意差异是顶层额外键令该批失败、批外路径进入待定位而不再整批失败（样例见 `tests/fixtures/validation-samples.json`）；公共执行器提供输出文件与 stdout 两条回包通路；后端注册表、Codex 适配器与共享回归夹具。
- #79：内部评审者逐批 `submit`；未点名评审者的审查只走 prepare / submit / finalize，外部 CLI 调用次数为零。
- #80：评审面板，每名评审者一节，之后是按精确 `path:line` 的交叉对照；单名评审者失败不影响其他人的发现。
- #81–#87：Claude Code、Grok Build、Antigravity、Pi（引入可复用的提示约束 JSON）、OMP、OpenCode、Droid 适配器；各自的后端记录写明隔离缺口、默认值来源与证据级别。
- #88：描述、evals 与触发样例覆盖全部路由；文档生成器从后端记录生成中英文后端能力表；本交付记录；套件说明、manifest 与接口描述更新。

## 0.4.0 变更

- 新增双语「先核验、后修改」交接 Prompt 模板（`references/handoff-prompt.md`）与零依赖确定性校验器（`scripts/lint_review_handoff.py`），在存在可操作或待定位发现时于回复末尾输出经 `--final-response` 零错校验的单个 `text` 围栏交接 Prompt（`empty`、`failed` 或零发现时不输出）。
- 交接 Prompt 强制要求下游先核对工作区与 SHA 指纹漂移、逐条独立分析与验证每条 `<reviewer>-NNN`（多评审者 `交叉对照` 命中不等于实证；区分问题成立与建议改法合理；五态裁决：`核验通过 / 部分成立 / 核验不通过・驳回 / 已过时 / 待实测`），将裁决追加到 `## 复核记录` 并运行 `refresh-html` 同步离线 HTML，**仅核验通过项允许修改代码**。
- 先例参考（`2026-12-06` 只读源码核验，`rating evidence unavailable`）：`obra/superpowers@receiving-code-review`（MIT）、`tobihagemann/turbo@evaluate-findings`（MIT）、`google-gemini/gemini-cli@pr-address-comments`（Apache-2.0），详见 [调研记录](prior-art-research.md)。
- 结论标记：`[design advantage]` 补齐代码审查后的只读安全交接闭环，防止下游盲从误报或冲突建议；`[validated advantage]` 新增 `tests/test_handoff_linter.py`、eval `#25`，并通过全包单元测试、`validate_skill.py`、`trigger_eval.py`、`export_skill_ir.py` 与 `just ci`；`[hypothesis]` 预期降低下游误报改代码返工，真实下游模型对照与人工盲评为 `missing evidence`。
