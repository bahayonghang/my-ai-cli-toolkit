# Handoff prompt template

After the report file is written, fill one language variant and put the result
in a single chat `text` fence. The report file is the source of the findings.
This prompt tells the next agent how to read each section, independently verify
every finding before editing, and apply changes only for verified-pass items.

Run `scripts/lint_plan_handoff.py --final-response --report-rel .trellis/reviews/<root-task-name>.md`
on the final chat draft before sending (or omit `--final-response` to lint the prompt body alone).
Fix every error to reach **0 errors**, then emit the validated reply unchanged.

## Placeholders

| Token | Value |
| --- | --- |
| `{{repo_root}}` | Absolute repository root |
| `{{root_task_dir}}` | Absolute root task directory |
| `{{root_task_rel}}` | Root task directory relative to the repo root, posix |
| `{{root_task_name}}` | Root task basename |
| `{{review_scope}}` | `single-task` or `task-tree` |
| `{{task_count}}` | Number of members in the resolved scope |
| `{{task_members}}` | Root-first member list with repo-relative task paths |
| `{{task_statuses}}` | Member-to-status list in the same order |
| `{{report_path}}` | Absolute combined report path |
| `{{report_rel}}` | `.trellis/reviews/<root-task-name>.md` |
| `{{verdict}}` | Verdict line value |
| `{{counts}}` | `阻断 N / 应修 N / 提示 N` or the English equivalent |

Do not paste TPR bodies into the prompt. Do not write 见上一条消息, 见上方报告,
"see the previous message", or "see the report above".

## Chinese

```text
请根据一份合并审阅报告修订下面这个 Trellis 审阅作用域的规划产物。该作用域可能包含根任务及其递归子任务。先读文件，并对每条审查结论做独立分析与验证；**只有核验通过的审查意见才允许用于修订规划**。不要开始实现。

定位
- 项目根：{{repo_root}}
- 根任务：{{root_task_name}}
- 根任务目录：{{root_task_dir}}
- 仓库内根任务路径：{{root_task_rel}}
- 审阅模式：{{review_scope}}
- 任务数量：{{task_count}}
- 有序成员（根优先；顺序不代表依赖）：
{{task_members}}
- 成员状态：
{{task_statuses}}
- 审阅报告（问题真源）：{{report_path}}
- 仓库内报告路径：{{report_rel}}
- 报告结论：{{verdict}} — {{counts}}

必读顺序
1. 打开审阅报告全文。
2. 按成员清单打开每个任务的 task.json、prd.md，以及已经存在的 design.md、implement.md 和 jsonl 清单。
3. 对每条 TPR，按 Task、Affected tasks 和 Location 打开所有被点名原文，并对照真实仓库源码、测试、git 状态和完整上下文（不只看单行）核对其 Evidence。
问题正文以报告为准。不要根据本 Prompt 猜测具体缺陷。

审查结果独立分析与验证门（先分析验证，仅通过项允许修改；必须在确认门分类与写入任何规划产物前完成）
1. 将每条 TPR-NN 视为待验证假设，而非无条件修订指令——AI 审阅报告可能存在误报、漏看上下文、复算偏差、定位过时或不合理的 Route；即便标为「阻断」，也只代表优先核查顺序，不等于事实证明。
2. 逐条对照当前最新规划产物（task.json / prd.md / design.md / implement.md / jsonl）与真实仓库代码、测试、git 状态核查三个维度：
   - 事实与定位准确度：Location 与 Claim 是否准确反映当前规划原文？Evidence 引用的仓库 `path:line`、符号、调用链或外部约束是否属实？
   - 逻辑与量化复算：AC 子句追溯、内部矛盾判定、或数学/单位计算是否经得起独立复验？是否忽略了规划中已存在的机制或约束？驳回安全、权限、数据损坏或 fail-open 类发现时必须定位具体代码/约束反证，严禁凭直觉忽略。
   - 建议方案合理性：将「缺陷是否成立」与「Route 建议的改法是否合理」分开核验；即便问题成立，若原 Route 有缺陷、越界扩范围、破坏「可靠部分」或违背已确认的产品决定，严禁照抄执行。
3. 为每条 TPR-NN 给出明确的五态核验裁决（不得修改审阅报告文件本身或私自篡改报告原始严重度）：
   - 「核验通过」（Confirmed）：主张、证据与影响均成立 → 允许进入后续三类分诊、确认门与规划修订。
   - 「部分成立」（Partially Confirmed）：核心缺陷成立，但定位、范围、Affected tasks、严重度或 Route 有偏差 → 仅将经一手证据证实成立的核心部分纳入修订或第三类确认门，显式排除并记录不准确部分。
   - 「核验不通过・驳回」（Rejected）：证据失实、误读规划或源码、复算错误、误报，或试图推翻有据可依的既有产品决定 → 严禁修改对应规划产物，保留正确规划不动并在对话中给出逐条反证。
   - 「已过时」（Stale）：规划或代码在审阅后已更新并消除该缺陷 → 严禁重复修改，记录当前现状。
   - 「未能核实」（Unverified）：受当前环境所限无法验证关键前提 → 先尝试本机最小核验；仍不能核实时严禁按猜测修改规划，保持未核实状态并按需说明。
4. 硬准入红线：只有经上述分析与验证判定为「核验通过」（或「部分成立」中已证实的核心部分）的 TPR-NN，才允许进入确认门分类与规划产物写入；被判定为「核验不通过・驳回」「已过时」「未能核实」的条目严禁修改规划产物，也不得作为第三类阻塞项强迫用户拍板。若全部「阻断」与「应修」均核验不通过或已过时，本轮保持规划产物零修改并向用户逐条汇报反证。

按报告结构处理（仅适用于核验通过项）
1. 结论行
   - 需返回规划：先逐条独立核验全部「阻断」；仅对核验通过的「阻断」优先修订，必要时重写结构小节。
   - 可执行但需修订：保留现有结构，仅修改核验通过的被点名条款。
   - 可执行：「阻断」为 0。仍需核验「应修」并处理核验通过项。「提示」经核验成立后可选。
   - 问题清单为空：不要改规划产物。
2. 问题清单 TPR-NN
   - 核验与处理顺序：阻断 → 应修 → 提示。
   - 仅当该条核验通过（或部分成立的已证实核心），且复核后的 Route 合理唯一时直接落地。若 Route 列出互斥产品选项，或原 Route 经分析不足以解决已证实问题，列入第三类确认门，不要自行选定。
   - 同一个核验通过的 TPR 点名多个 Affected tasks / Location 时，必须在同一轮同步修订全部经核实受影响的点位，不能只修父任务或一个子任务。
   - 不要另起 Route 未给出的扩范围产品方案。Route 不够用时停止并说明或列入第三类确认门。
   - 引用 TPR 编号。不得修改审阅报告文件本身或私自篡改报告中的原始严重度；若独立复核证明某条不成立或影响与标注不符，必须在对话核验结论中显式驳回/说明依据并拒绝盲改。
3. 未能核实
   - 不要把未核实项当成已证实缺陷来改。
   - 本机能补核的先补核。仍不能核的，保持未核实，必要时在规划里标明。
4. 可靠部分
   - 不要重做，不要推翻。
5. 盲区声明
   - 报告是待分诊列表，不是批准。修订后不要声称规划已获批准，也不要在本会话开始实现。本轮结束后规划应可被一次后续实施请求直接执行。

写入范围
- 可改：成员清单中各任务的 prd.md、design.md、implement.md、implement.jsonl、check.jsonl。task.json 仅在核验通过的报告条目指出其字段问题时改对应字段。
- 禁止：产品代码；运行 task.py start / finish / archive；修改审阅报告；扩大范围；把「提示」当成必须修改；因误报或未核实条目修改正确规划；重开规划已记录且证据未被推翻的产品决定。

修订方法
- 只改核验通过的被点名处，不要整份重写。
- 需求变更时同步验收标准与设计机制。
- 每条被改到的 AC 子句仍能追溯到一条 R 和一处机制。

确认门（仅针对核验通过项）
- 先把核验通过的剩余阻塞项分成三类：仓库可回答事实、已批准范围内的实现判断、用户所有且会改变范围/产品语义/风险/成本/授权的确认项（含 TPR Route 里互斥的产品选项、原 Route 存在缺陷需选定替代方案的决策项，以及本轮修订新引入的 start 前门）。
- 第三类仍存在时，必须在继续写规划前用宿主结构化问题工具一次收口（最多 4 题）：Claude Code 使用 AskUserQuestion；Antigravity 使用 ask_question；Oh My Pi 使用 ask；Codex 使用实际可用的 request_user_input 或当前等价名；无工具则问一个简短编号题。每题带推荐项与互斥选项。先确认实际工具名，不得把未拥有的工具写成可调用 API。
- 禁止把确认清单只写进聊天并等待用户提醒「请使用 AskUserQuestion」。无第三类项时不得仪式性提问。仓库可回答事实与普通实现细节不得提问。
- 回答后在同一轮写入被决定条款，并完成全部核验通过的「阻断」和「应修」修订（已驳回/已过时/未核实条目保持不改）。不要再开一轮等人提醒后才完善规划。若写回后又出现新的第三类项，可以再来一轮结构化提问（仍 ≤4），但不得退回聊天罗列。
- 仍禁止运行 task.py start / finish / archive。本轮结束后规划应可被一次后续实施请求直接执行。

完成标准
- 每条 TPR（尤其「阻断」和「应修」）均已完成独立核验并给出明确裁决（核验通过 / 部分成立 / 核验不通过・驳回 / 已过时 / 未能核实）与一手依据：核验通过项已写入规划产物；已驳回/已过时/未核实条目保持原规划不被误改，并在对话中附反证或原因说明（严禁为迎合误报而篡改正确规划）。
- 用户所有确认项已用结构化工具一次收口并写回，或无第三类项故未提问。禁止把确认清单只写进聊天等待提醒。
- 对话按 TPR 编号逐条列出：核验裁决、一手证据或反证、实际修改了什么（或为何未改）。
- 整个作用域只返回这一份修订结果；不要为每个子任务再生成报告或 handoff Prompt。
- 不要运行 task.py start。
- 报告文件缺失或无法打开：停止，不要猜测报告内容。
```

## English

```text
Revise the Trellis planning artifacts for this review scope using one combined report. The scope may contain a root task and recursive children. Read the files first and independently analyze and verify every review finding; **only verified-pass findings may modify planning artifacts**. Do not start implementation.

Location
- Repository root: {{repo_root}}
- Root task: {{root_task_name}}
- Root task directory: {{root_task_dir}}
- Root task path in the repo: {{root_task_rel}}
- Review mode: {{review_scope}}
- Task count: {{task_count}}
- Ordered members (root first; order is not dependency):
{{task_members}}
- Member statuses:
{{task_statuses}}
- Combined review report (source of findings): {{report_path}}
- Report path in the repo: {{report_rel}}
- Verdict: {{verdict}} — {{counts}}

Read in this order
1. The full review report.
2. For every listed member, task.json and prd.md, plus design.md, implement.md, and the jsonl manifests when they exist.
3. For each TPR, every source named by Task, Affected tasks, and Location, plus the full surrounding context (not just the single cited line) of the cited Evidence in the live repository, tests, and git state.
Treat the report file as the source of each finding. Do not invent defects from this prompt.

Independent Review-the-Review Gate (Verify Before Any Edit; required before classifying or editing any artifact)
1. Treat every TPR-NN finding as an unverified hypothesis, never as an unconditional edit instruction — AI review reports can contain false positives, missed context, recomputation errors, stale locations, or flawed Routes. Even a blocking label only prioritizes inspection order and is not proof.
2. Independently verify every TPR-NN across three dimensions against the live planning artifacts (task.json, prd.md, design.md, implement.md, jsonl) and real repository code, tests, and git state:
   - Factuality & location: do Location and Claim accurately reflect the live planning text? Do the cited repository path:line, symbols, callers, and constraints in Evidence hold today?
   - Logic & arithmetic recomputation: do AC-clause traceability, contradiction claims, and math/unit calculations survive independent verification? Did the report miss an existing mechanism or constraint? Rejecting a security, permission, data-loss, or fail-open finding requires concrete counter-evidence in code or contracts, never guesswork.
   - Route soundness: verify finding validity and proposed-Route soundness separately; even when a defect is real, never blindly apply a Route that is flawed, expands scope, breaks Sound Parts, or overturns a settled product decision.
3. Assign an explicit 5-state verification verdict per TPR-NN (never edit the review report file or alter its original severities):
   - Confirmed: claim, evidence, and impact all hold -> enters three-class triage, confirmation gate, and plan revision.
   - Partially Confirmed: the core defect holds, but location, scope, Affected tasks, severity, or Route is inaccurate -> ONLY the evidence-backed verified core enters revision or class-3 confirmation; explicitly exclude and document the inaccurate portion.
   - Rejected (false positive / misread / arithmetic error / contradicts a settled decision): HARD STOP on editing planning artifacts — leave the accurate plan untouched and report firsthand counter-evidence in chat.
   - Stale (already resolved or superseded since the review): HARD STOP on editing planning artifacts — do not apply redundant edits; record current live state.
   - Unverified (missing runtime surface/environment): verify locally when this session can; if still unverified, HARD STOP on editing planning artifacts — never speculate; keep it explicitly unverified.
4. Hard admission gate: ONLY findings judged Confirmed (or the verified core of Partially Confirmed) may enter the confirmation gate and planning-artifact edits. Rejected, Stale, and Unverified findings must not modify planning artifacts and must not be escalated as class-3 blockers forcing plan edits. If zero blocking/should-fix findings pass verification, leave planning artifacts untouched and report per-TPR counter-evidence.

How to use each report section (applies only to verified-pass findings)
1. Verdict
   - Return to planning: independently verify every blocking finding first; fix ONLY verified-pass blocking findings, rewriting structural sections only when verified evidence requires it.
   - Ready after revision: keep the current structure and edit only verified-pass named clauses.
   - Ready: blocking count is 0. Still verify should-fix items and handle only verified-pass ones. Verified notes are optional.
   - Empty findings list: do not edit planning artifacts.
2. Findings TPR-NN
   - Verification & processing order: blocking, then should-fix, then notes.
   - Take a unique Route immediately ONLY after the finding passes verification (or the verified core of Partially Confirmed) AND the Route itself is verified sound. Mutually exclusive product options in Route, or a flawed Route needing an alternative, are class-3 items for the confirmation gate; do not pick them yourself.
   - When one verified TPR names multiple Affected tasks or Locations, revise all confirmed affected places in the same pass; do not repair only the parent or one child.
   - Do not invent an out-of-scope product option that Route does not list. Stop and explain or escalate to class-3 if Route is insufficient.
   - Cite TPR ids. Never edit the review report file or tamper with its original severity; when independent verification refutes a finding or shows its impact differs, explicitly reject or document the discrepancy with counter-evidence in chat instead of applying blind edits.
3. Unverified list
   - Do not treat an unverified item as a proven defect.
   - Verify it when this session can. If it stays unverified, leave it so, and record that in the plan when needed.
4. Sound parts
   - Do not redo them. Do not reverse them.
5. Disclosure
   - The report is a triage list, not an approval. After the edit, do not claim the plan is approved and do not start implementation in this session. Leave the plan ready for a later implementation request.

Write scope
- Allowed: prd.md, design.md, implement.md, implement.jsonl, and check.jsonl in the listed member directories. Edit task.json only when a verified-pass finding names a field there.
- Forbidden: product code; task.py start / finish / archive; editing the review report; widening scope; treating notes as required; modifying accurate plans to appease rejected or unverified findings; reopening a product decision the plan already recorded unless evidence overturned it.

Revision method
- Edit only verified-pass named places. Do not rewrite whole files.
- When a requirement changes, update the matching criteria and mechanisms.
- Every edited AC clause still traces to one requirement and one mechanism.

Confirmation gate (only for verified-pass findings)
- Classify verified-pass remaining blockers: repository-answerable facts, implementation choices inside approved contracts, and user-owned decisions that change scope, product semantics, risk, cost, or authorization (including mutually exclusive TPR Route options, replacing a flawed Route, and start-front items this revision introduced).
- If any third-class item remains, you must call the host structured question tool once before writing further planning artifacts (at most 4 questions): Claude Code uses AskUserQuestion; Antigravity uses ask_question; Oh My Pi uses ask; Codex uses the live request_user_input or current equivalent; if none, ask one concise numbered question. Each question has a recommended option and mutually exclusive choices. Confirm the live tool name; do not write a tool you do not have as a callable API.
- Do not dump a confirmation list and wait for the user to type "please use AskUserQuestion". Do not ask ceremonially when no third-class item remains. Do not ask about repository-answerable facts or ordinary implementation details.
- After answers, write the decided clauses in the same turn and finish all verified-pass blocking and should-fix findings (leaving rejected/stale/unverified items untouched). Do not open another reminder round to finish the plan. If write-back creates new third-class items, run one more structured batch (still ≤4); never dump a list.
- Still do not run task.py start / finish / archive. When this session ends, the plan must be ready for a later implementation request.

Done when
- Every TPR (especially blocking and should-fix) has an independent verification verdict (Confirmed / Partially Confirmed / Rejected / Stale / Unverified) backed by firsthand evidence: verified-pass items are written into the artifacts; rejected, stale, and unverified items leave accurate plans untouched and are explained with counter-evidence in chat.
- User-owned confirmations were closed with the structured tool and written back, or no third-class item remained so no question ran. Do not dump a confirmation list and wait.
- The chat lists each TPR id with its verification verdict, firsthand evidence or counter-evidence, and what changed (or why it did not).
- Return one revision result for the whole scope; do not generate another report or handoff Prompt per child.
- Do not run task.py start.
- If the report file is missing or unreadable, stop. Do not guess its contents.
```
