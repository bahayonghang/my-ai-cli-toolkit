# Cross Review 代码审查 · worktree

- 运行 ID：`20261203T114804Z-worktree-7dd67678`
- 运行状态：complete（已完成）
- UTC：2026-12-03T11:51:28+00:00
- 范围：worktree
- 重点：代码正确性与回归
- 证据 SHA-256：`65636553f23d0fdf7dfe5662ab44b3d2ecc80d6f1a4a9f48fed87c95c7929e7f`
- 完整性校验：通过（4 个冻结文件；关注点、名单均与清单一致）
- HEAD：`7a21c8dbe4154672aaa7c337a0e2c6846f28c221`
- 评审者名单：`internal:one`、`internal:two`

## 评审者 `internal:one`

- 后端：internal（当前 agent，必要时分批交给子代理）
- 标签：one
- 宿主：Codex
- 状态：complete（已完成）
- 已提交批次：1 / 1
- 完成批次：1 / 1
- model：实际（submit 记录）全部已提交批次：子代理未能指定或未报告（子代理）；请求 未指定
- effort：实际（submit 记录）全部已提交批次：子代理未能指定或未报告（子代理）；请求 未指定
- 服务商：unknown（来源：无法核实；证据由宿主会话处理，本技能不调用外部 CLI）
- 结构化输出：内部提交（stdin JSON，经共享校验）

### internal-one-001 [P1] `local_index.py:25`

处理 notes 时，如果工作进程在写入索引后、更新检查点前中断，重试会再次追加同一 ID。随后检查点会把它标为完成，重复行会保留下来。

复核（staged，批次 1）：在已有目录中将 notes.json 写为 ["A"]、notes-done.json 写为 []，运行 python local_index.py <目录> notes A，检查 notes.json 中 A 是否只出现一次。

### internal-one-002 [P1] `outline.py:26`

正文回调直接更新预览。依次选择 A、B 后，如果 A 的正文最后到达，它会覆盖 B 的正文，用户会同时看到 B 的标题和 A 的内容。

复核（staged，批次 1）：用可控制回调顺序的 reader 依次选择 A、B，先交付 B 的标题和正文，再交付 A 的正文，断言预览仍显示 B 的正文。

### internal-one-003 [P2] `path_index.py:19`

labels 现在为每行输入重新打开并解析整个目录文件。输入 1000 行就会解析 1000 次，而且运行期间替换目录文件会让同一批输出混用两个版本的标签。

复核（unstaged，批次 1）：用两行路径调用 main('labels', filename)，给 read_catalog 加调用计数，断言整批只读取一次。

### internal-one-004 [P2] `shelves.py:12`

名称上限已提高到 48 个字符，但 import 仍按 24 个字符过滤。长度为 25 至 48 的名称能通过 add，却会在导入时被静默丢弃。

复核（unstaged，批次 1）：分别将长度为 24、25、48、49 的名称交给 add 和 import，断言两个入口都保留前三个名称并拒绝最后一个。

### `internal:one` 的待定位与限制

- 批次 1：missing 的成员查找成本取决于目录 JSON 的顶层类型。对象按键查询，数组则逐项查找；当前证据没有说明生产目录的类型或规模。
- 批次 1：缺少压缩基准和缩略图插件实现，无法判定压缩级别变更的实际耗时，也无法确认插件如何处理过期版本。

## 评审者 `internal:two`

- 后端：internal（当前 agent，必要时分批交给子代理）
- 标签：two
- 宿主：Codex
- 状态：complete（已完成）
- 已提交批次：1 / 1
- 完成批次：1 / 1
- model：实际（submit 记录）全部已提交批次：子代理未能指定或未报告（子代理）；请求 未指定
- effort：实际（submit 记录）全部已提交批次：子代理未能指定或未报告（子代理）；请求 未指定
- 服务商：unknown（来源：无法核实；证据由宿主会话处理，本技能不调用外部 CLI）
- 结构化输出：内部提交（stdin JSON，经共享校验）

### internal-two-001 [P1] `local_index.py:25`

如果进程在写入 notes.json 后、更新检查点前退出，重试同一 ID 会再次追加记录。notes 分支跳过了已有 ID 检查，随后还会将重复记录标记为已完成。

复核（staged，批次 1）：在索引目录中将 notes.json 设为 ["A"]，将 notes-done.json 设为 []，然后运行 python local_index.py <目录> notes A。检查 notes.json，预期 A 只有一条，当前会出现两条。

### internal-two-002 [P2] `outline.py:26`

正文回调没有检查选择版本。连续选择 A、B 后，如果 A 的正文最后返回，它会覆盖 B 的正文，预览可能同时显示 B 的标题和 A 的内容。

复核（staged，批次 1）：用可控制回调顺序的 reader 依次选择 A、B，先交付 B 的标题和正文，再交付 A 的正文。检查预览是否仍显示 B 的正文。

### internal-two-003 [P2] `path_index.py:19`

labels 现在每处理一行就重新打开并解析整个目录文件。一次输入 N 行就会做 N 次完整解析，而且目录在处理期间被替换时，同一批输入会使用不同版本的标签。

复核（unstaged，批次 1）：用两行标准输入调用 main('labels', filename)，记录 read_catalog 的调用次数。原实现调用一次，当前实现调用两次。

### internal-two-004 [P2] `shelves.py:12`

import 仍按 24 个字符过滤名称。长度为 25 至 48 的名称可以通过 add 添加，却会在批量导入时被静默丢弃，与更新后的共同上限不符。

复核（unstaged，批次 1）：分别用 add 和 import 处理同一个 25 字符名称。预期两个命令都返回该名称，当前 import 返回空列表。

### `internal:two` 的待定位与限制

- 批次 1：批次未提供缩略图插件实现，无法判断插件收到过期版本时如何处理。
- 批次 1：labels 的重复解析可由调用位置确认，实际耗时与归档压缩级别变化的性能影响均未经测量。

## 交叉对照

只按精确 `path:line` 对照两名及以上评审者的发现，不做语义去重、合并或重排；结论以各评审者一节为准，证据层不同时分别复核。

- `local_index.py:25`（2 名评审者）：internal-one-001（P1，staged）、internal-two-001（P1，staged）
- `outline.py:26`（2 名评审者）：internal-one-002（P1，staged）、internal-two-002（P2，staged）
- `path_index.py:19`（2 名评审者）：internal-one-003（P2，unstaged）、internal-two-003（P2，unstaged）
- `shelves.py:12`（2 名评审者）：internal-one-004（P2，unstaged）、internal-two-004（P2，unstaged）

## 覆盖与限制

- 依据静态源码或差异；运行时行为、视觉与动效需要实测。

### 输入清单

- 批次 1 · staged · `local_index.py`（输入起始行 1）
- 批次 1 · staged · `outline.py`（输入起始行 1）
- 批次 1 · unstaged · `path_index.py`（输入起始行 1）
- 批次 1 · unstaged · `shelves.py`（输入起始行 1）

## 复核记录

待接手 agent 按发现 ID 记录已确认、已排除或待实测，并附证据。
