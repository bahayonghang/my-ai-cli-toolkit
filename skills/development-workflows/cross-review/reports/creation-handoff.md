# cross-review 交付记录

## 0.2.0：由 codex-review 改名（#77）

- 包从 `skills/development-workflows/codex-review` 迁到 `skills/development-workflows/cross-review`，脚本、测试、evals、接口描述、README 与本记录一起迁移，旧目录已删除。取证、分批、指纹、报告结构与退出码不变；迁移后的旧测试断言未放松。
- 新报告写入 `reports/cross-review/`。旧报告原地留在 `reports/codex-review/`，不迁移、不删除。两个目录都硬编码为取证排除项，与目标仓库的忽略规则和 Git 跟踪状态无关。
- 新增零批次回归：无候选为 `empty`、退出 0；只有被跳过的文件为 `partial`、退出 2，两者都不调用 CLI。
- 旧安装链接：本地安装器（`scripts/install_projects.py --skill cross-review`）只为新名称创建链接，不清理指向已删目录的 `codex-review` 链接。旧目录删除后，项目内 `.agents/skills/codex-review`、`.claude/skills/codex-review` 等旧链接会悬空，需要手动删除链接本身（不要删除链接目标）。重跑安装器不能证明旧链接已清除，请直接检查这些路径。

## 0.2.0：冻结证据包与 Codex 适配器（#78）

- 新增 `prepare` / `run` / `finalize` / `backends` 子命令与一步式 `--reviewer`；旧的五种调用等价于 `--reviewer codex`。
- 共享校验区分结构无效（该批失败）、位置不匹配（待定位）与有效三种结果；与 0.1.0 的两处有意差异：顶层额外键令该批失败，批外路径进入待定位而不再整批失败。样例见 `tests/fixtures/validation-samples.json`。
- 公共执行器提供输出文件与 stdout 两条回包通路；Codex 走文件通路，stdout 通路由执行器级测试覆盖。
- 本版 Codex 实测（2026-11-29，Windows，codex-cli 0.172.0）：共享夹具 `double-plus-two-v1`，一步式 `commit HEAD`，默认 `gpt-6.2-sol` / high，状态 complete，命中 `mathutil.py:3`；CLI 横幅显示 model、provider 与 reasoning effort，证实 `-c model_reasoning_effort=…` 在 `--ignore-user-config` 下生效。

## 0.1.0 历史基线（codex-review）

第一方源码位于 `skills/development-workflows/codex-review`。已移除项目安装的第三方同名技能，通过项目安装器链接新版本。另在一个空目录完成安装并从链接运行 CLI 帮助。

| 类型 | 结论与证据 |
| --- | --- |
| design advantage | 工作区的 staged、unstaged、untracked 分开记录。同一文件的发现可标明证据层和批次；全仓可以覆盖未修改文件。 |
| validated advantage | 在 Windows 上用本机 Codex CLI 0.172.0 审查工作区、全仓、单提交和基线，四种范围都定位到合成回归 `mathutil.py:3`；实际执行 `double(3)` 得到 5，预期为 6。[可复核的报告](example-review.md)。 |
| validated advantage | 在不含目标对象的小仓库，从本地入口审查 [普通 PR](https://github.com/cli/cli/pull/15172) 和 [fork PR](https://github.com/cli/cli/pull/14854)，得到固定 SHA 与可打开的报告。 |
| validated advantage | [触发烟测](trigger-eval.json) 11/11。这是关键词边界检查；宿主模型的自然路由命中率仍待实测。 |
| hypothesis | 按范围和指纹保存报告能减少不同 agent 的重复查证。尚无多人耗时对照。 |

首次用此技能审查本次改动后，补了文件与目录互换、子模块配置、采集中途暂存、批次编码大小与物理行号、无效定位及超时的回归测试。修正后的代码也保留了每个批次的旧、新 diff 行坐标。

[BenedictKing](https://github.com/BenedictKing/codex-review/blob/main/.claude/skills/codex-review/SKILL.md) 的审查意图在本包落实为 `--focus`，舍弃了自动改 CHANGELOG 和自动修复。[RandyNorthrup](https://github.com/RandyNorthrup/codex-review-skill/blob/main/SKILL.md) 的只读执行和独立复核落实为隔离运行、带位置的发现及复核记录。两个候选的许可证、目录信号、采用与拒绝理由见[调研记录](prior-art-research.md)。

可重跑 `python -m unittest discover -s skills/development-workflows/cross-review/tests -v` 检查真实 Git 与替身 CLI 的输入、失败、分批及状态保留。源码和文档的仓库门禁为 `just ci`。CI 的 eval 检查只验证结构。缺少 Linux/macOS 原生运行、私有及 Enterprise PR、跨宿主自然触发和盲评证据。
