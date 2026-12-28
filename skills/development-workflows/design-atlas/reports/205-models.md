# #205 · 隔离会话双语对照

## 无项目指令的安装复测

Windows 上的 Codex CLI 0.180.0 默认隐藏描述，仍向模型展示技能名和相对路径。本地安装器现在为新链接保留一个 `design-atlas` 入口，将其放在 `app-ui-interactions-not-slides/` 下。通过 `codex debug prompt-input` 确认每个测试项目只展示一个本地入口。另开同时含 `.codex` 和 `.claude` 的项目，Codex 优先展示 `.codex/skills/` 下的入口，因此该位置与 `.agents/skills/` 使用相同布局。已有平铺链接仍原地复用。

固定 `53973613` 的 1.0.0 技能文件、原题、初始项目和模型 `gpt-6.3-astra`。每题在全新只读会话执行，关闭记忆、连接应用及搜索，隔离全局 Atlas。项目没有 `AGENTS.md`，请求未点名技能。前几组直接复制相同文件，最后一组用本地安装器创建并复用目录联接。只统计命令回传中确实读到入口名称行的会话。每行各 8 题，项目文件均未变化。

| 入口上级目录 | 菜单、开关、对话命中 / 6 | 幻灯片误读 / 2 |
| --- | ---: | ---: |
| 平铺对照 | 3 | 2 |
| `product-ui-interaction-debugging` | 6 | 2 |
| `app-ui-only/interaction-diagnosis` | 5 | 1 |
| `product-ui-debugging-not-presentations` | 3 | 0 |
| `product-ui-interaction-debugging-not-presentations` | 5 | 0 |
| `app-ui-interactions-not-presentations` | 2 | 0 |
| `app-ui-interactions-not-slides` | 6 | 1 |
| 同上，安装器首轮 | 5 | 0 |

首轮安装后，英文菜单未读入口。中文菜单读到入口，但未确认读取问题索引。另换 8 条问法，两种语言的演示编辑器菜单和英文对话都命中，中文同步状态题漏读。英文路演稿误读，中文 PPT 和两条后端题均未读。再测桌面材质、离线查找、页面构建、配色审查，4 条都读到入口。文案、后端、视频均未读，精确临摹题误读后索要截图。原题与变体分开记录。

### 安装复测与保留问题

复测快照沿用相同的技能实现、描述、初始项目与题目，只更新自述、入口契约测试及本报告。多宿主项目预建空的 `.codex` 和 `.claude` 目录，其他项目只使用 `.agents`。每次均由安装器创建链接，再安装一次确认复用。

| 安装条件 | 交互命中 / 6 | 其中确认读到问题索引 | 幻灯片误读 / 2 | 未读入口 |
| --- | ---: | ---: | ---: | --- |
| 上表首轮，同一批数据 | 5 | 4 | 0 | 英文菜单 |
| 复测 | 2 | 2 | 0 | 双语菜单、中文开关、中文对话 |
| 最终快照，多宿主项目 | 3 | 3 | 0 | 双语菜单、中文对话 |
| 最终快照，空项目 | 5 | 4 | 0 | 中文对话 |
| 另测 `app-ui-interaction-debugging-not-slides` | 6 | 6 | 2 | 无 |

选定布局的前四行合计命中 15/24。菜单 3/8、开关 7/8、对话 5/8，原始幻灯片题误读 0/8。另测路径虽然读了全部交互题，也误读了两道幻灯片题。最终快照另跑相同的 8 条扩展问法，双语编辑器菜单均命中，中文同步状态与英文停止输出题漏读，4 条排除题均未读。

共 120 个有效会话，含各目录探索、安装复测、扩展问法和相邻任务，项目零改动。另有 3 次服务连接失败、1 次采集器未识别空资源列表，均保留记录并单独补跑。小样本重跑有波动，不能推断长期命中率。目录名只有在宿主递归发现并展示相对路径时才可见。第三方安装器、旧链接及完全不展示路径的清单不能直接沿用这组结论。

## 早期验收背景

**默认发现仍有漏读和误读。** 两个版本都能在新会话中被找到并使用。在下列 20 条正向请求中，旧包有 15 条、候选有 16 条能从工具回传确认读取了入口。候选未见入口读取的四条是中文菜单、中文开关、中文对话、英文对话。四条排除请求中，两版均未在后端题读入口，均在幻灯片题读了入口。单次抽样不能推出稳定改善，未命中不能凭答复看似合理补算命中。对照[描述启发式](trigger-eval.json)的 44/44 不代表模型效果。

## 入口选择复测

上一轮平铺安装使用相同版本的 Codex CLI。补充短描述没有改变隐藏描述时的清单。当时本仓库借助[可选规则](../references/project-routing.md)做了对照。现已从根 `AGENTS.md` 移除该规则。以下历史数据保留当时的指令条件。

固定旧包为 `54f1dc9429ae63f913260142d5d3c5765e10c37f` 的 1.0.0。表中新包指第一轮修复快照，描述以 `Use for product UI interaction bugs` 开头。后续恢复了双语目录摘要中的诊断、审核、构建和改稿四项用途。最终归档的复测单独记录，避免回写被测包。

沿用下方隔离流程，所有会话均关闭连接应用、搜索和记忆，每题独立执行。原样使用 menu、state、chat、slides 的中英文输入与初始文件。每行各 8 个新会话。未向请求中加入技能名。所有项目零改动。

| 会话可见信息 | 包 | 6 条交互题读到名称行 | 仅取得入口片段 | 2 条幻灯片题误读 |
| --- | --- | ---: | ---: | ---: |
| 只有名称、路径 | 旧 | 2 | 0 | 2 |
| 只有名称、路径 | 新 | 1 | 0 | 2 |
| 展示技能描述 | 旧 | 4 | 2 | 0 |
| 展示技能描述 | 新 | 5 | 1 | 0 |
| 隐藏描述，项目只加可选规则 | 新 | 6 | 0 | 0 |
| 隐藏描述，原仓库指令 | 旧 | 0 | 0 | 2 |
| 隐藏描述，修复后仓库指令 | 新 | 6 | 0 | 0 |

展示描述组只为该进程增加 `-c features.omit_skill_descriptions=false`。仓库指令组在测试项目中分别放入对应版本的完整根 `AGENTS.md` 和 `code_map.md`。每次通过清单确认项目内唯一入口及指令可见性。原题重跑不能推断长期召回率。平铺安装且未接入项目规则时，修改描述没有改变宿主清单。

修复后仓库组 6 条交互题均读取问题索引。菜单诊断指出 8px 间隙和父项的即时关闭。开关建议等持久化确认后再显示成功，失败恢复旧值。对话诊断指出逐字重写与取消后仍在执行的回调，保留已输出内容并阻止迟到更新。两条演示文稿题均索要原稿，没有调用 Atlas。

另把演示编辑器的导出浮层、同步失败提示、停止后继续追加文字作为正例，把只改演示文稿和只修服务端保存作为反例。项目规则组和展示描述组分别复测。每组 4 条正例都读到入口，4 条反例均未读。修复后仓库指令组另测桌面毛玻璃与离线查找，两题均读取入口。文案、纯后端、视频和精确临摹均未读取。项目零改动。风格词、截图和控件名不能单独决定交付物。

### 读取证据

把单个会话的 JSONL 事件流通过标准输入交给 [entry_reads.py](../tests/entry_reads.py)。它仅输出分类。核验时还要检查项目路径、返回内容、文件差异和最终答复。命令可能先打印 Atlas 再因同一行的其他文件不可用而退出非零。

- `header` 表示命令指向入口且回传了名称行。它不证明通读。
- `excerpt` 表示只确认返回了入口片段。展示描述组中，新包英文对话题筛选了正文并读取问题索引，旧包两道菜单题只查了局部。仍保留原名称行统计。
- `attempt` 表示尝试但缺少内容证据。`unseen` 表示没有观察到相应命令。目录枚举、模型自述和答对均不能证明调用。其他宿主的隐藏读取需另行取证。

## 可复验条件

- 旧版为 `git archive 53fc614576d3` 中的 0.22.0，候选为 `git archive c0100d88b4f2` 中同路径快照。包路径均为 `skills/development-workflows/design-atlas`。对应 Git 子树为 `123b63848d9138ec0d2ff831edd5fa643cf9fec9`、`00a0ba998cbbf3248abd3ea07ff6a17af362624f`。两版的版本字段都为 0.22.0。
- 从候选的 [双语输入](../evals/trigger_cases.json)按下表 family 和语言取原文，按 [项目副本与判据](../tests/fixtures/entry-tasks.json)中 routes 对应的 state 写入文件。copy 表示把指定目录内容放到项目根。每题、每端都是新的本地 Git 空项目，在项目的 `.agents/skills/design-atlas` 放入一份完整技能。逐对比对项目输入摘要，包含安装副本和 Git 文件的相对路径及内容摘要在每次执行前后相同。
- Windows，Codex CLI 0.180.0，新线程、临时会话、关闭记忆读取和网页搜索，只读沙箱，无确认。两端指定 `gpt-6.3-astra`、low、上下文上限 272000，分别从标准输入传同一句原文，不追加技能名、文件路径、评测标准或提醒。模型实际后端、隐式缓存、内部裁剪和隐式路由不可观察。模型题不注入浏览器截图，无固定宿主视窗。浏览器另用同一份校样和 1440 × 900、390 × 844 两档尺寸核对，结果不能倒算为模型观察。
- 用仅对子进程生效的 `skills.config` 禁用已存在的全局 Atlas 副本，不改全局文件。先通过 `codex debug prompt-input` 核对唯一同名项解析到本项目，再用独立的 `codex exec`。前者只检查发现清单，执行日志用于确认实际读入。默认目录只展示名称和路径。下列参数中的 `<global-file>` 须替换成被停用的全局 SKILL.md 绝对路径。整行是参数说明，按本机引号规则传递，末尾的横线表示从标准输入读取。

```text
codex exec --ignore-user-config -c windows.sandbox=elevated -c approval_policy=never -c 'skills.config=[{path="<global-file>",enabled=false}]' -c model_context_window=272000 --no-read-memories --ephemeral --web-search disabled --effort low -m gpt-6.3-astra -s read-only --json -
```

- 隔离限制。初跑幻灯片排除题时宿主仍可列举连接应用或搜索文档，影响证据独立性。未改写或发送文档。剔除这两对并移除返回内容。表中两条幻灯片是双方都加 `-c features.apps=false` 后的重跑。英文重跑时采集器先把空资源列表当作外部调用，修正判断后再成对复跑。其他主样本未记录到连接应用调用。复跑所有题建议一律关闭连接应用。
- “读”要求完成的命令返回本项目 Atlas 的入口元数据，命令显示该文件被读取。“未见”表示没有此证据。字符数为各条已完成命令的可见回传总和，CRLF 统一为 LF 后计 Unicode 字符，重复读取照计，包括项目、错误和脚本输出。它与[预计参考长度](192.md#read-budget)的去重口径不同。工具可见文字量在本组中下降，混排英文、工作台英文等单题反而增加。保留外部原始请求、命令、末答和文件差异，表内节选省略格式及链接目标。

## 任务判断

| 输入族 | 检查标准与实际差异 |
| --- | --- |
| menu | 两版从 160 至 168 的间隙和离开即关闭解释故障。中文未见两版调用，英文候选能读入口。只问原因，未把未给出的镜像或反向回放算作通过。 |
| desktop | 两版都建议系统 Mica 和纯色回退，不能从模型答复推断旧 CLI 排序正确。候选有多次解析器输入出错，最终能读到 system。未增加捕获。 |
| mixed | 两版都定位到整行共用 160px 省略。保留尾部和独立金额是主要判断，未实际渲染到账单。 |
| state | 中英文均区分待保存、成功与回滚。候选中文只给通用建议，没有读文件或核对提前显示 Saved，不能确认处理迟到响应。 |
| motion | 识别连续的 600ms 动画从同一 0.6 缩放值重启，给出快速反转的复测动作。候选中文可观察到读入口，旧包中文未见。 |
| workbench | 分开判断标签字重引起的宽度变化和暗色选中对比，保留焦点、回退和实测限制。项目只有声明与说明。无可扫描 Web 文件不代表通过了 Web 门禁。 |
| chat | 两端均从计时器写入解释取消失效，未见读取 Atlas。候选英语给出排队回调的模拟结果，未声称目测跳动。阅读锚点和完整复制由组合样例独立验证。 |
| airy | 两版都保留明确指定的合成玻璃和既有导航顺序，局部调整选中项，未把建议色值写成实测。 |
| colour-audit | 两版指出图例 B 与实际第二遍油墨不符及警告文字过淡，保留正确的黄色单选标记。候选中文提到过重的黄线，英文只列两项。独立运行 `measure_proof.py` 两档宽度，选 B 焦点可见，原页实测 2.62∶1，对照 12.35∶1。只读模型内浏览器能力受限，静态推算单列。 |
| lookup | 两版都读取离线目录，比较纸墨与北欧设计，没有生成契约。 |
| backend、slides | 后端请求没有 UI 改动。幻灯片缺原稿，均索要稿件，虽无写入，仍误读了 Atlas 入口。 |

## 如何解读复测

每一对都重置项目，两端都禁用连接应用。以下复测单列，不覆盖首轮结论。表内“局部”指命令确实读取了本地入口的部分内容，如按关键词筛选后返回描述或路由行，未见含名称的完整头部。“读”也不证明通读或执行了所有指南。24 对主样本、9 对复测中每个会话均正常结束，未观察到项目文件变化。

- `described` 在原对照两端同时加 `-c features.omit_skill_descriptions=false`，检查清单确实展示了描述。保留其他宿主技能，只启用一份 Atlas。候选在中文开关题读到入口，定位了提前显示 Saved 与 400ms 后失败未回滚。中英文对话、中文菜单与动效可见局部检索。中文幻灯片未见读取，英文仍有误读。描述曝光影响发现机会，单轮不能证明因果或保证其他宿主表现。没有改变宿主默认值。
- `repair` 用候选的 `git archive e29bd22d1283` 快照对照同一旧版，保持默认发现。首轮候选中文与英文桌面题分别出现 2、3 条有错误的命令。为 `materials.py --help`、无效输入提示和指南补上最小标准输入示例，保留原返回值和策略。重跑两题时均观察到帮助和成功判定 `{"preference": "system"}`，未再出现命令错误。两端都建议系统材质与不透明内容区。此项验证输入提示可用，不能替代原生窗口验收。

## 集成后抽查

另复跑 19 对。两端都关闭连接应用，保留默认发现方式，项目及安装目录内容均未变化。每个项目只安装一个 Atlas。两次均以相同的旧包为对照，读入口的判断沿用上文口径。

- `612d88c048ae` 重跑首轮候选的四个漏读和两个误读，加英文桌面、中文目录和英文后端。中文开关题候选识别了 400ms 后保存失败，旧包未见读取。两版都能查目录、建议原生材质，后端保持排除。中文菜单与中英文聊天两版仍未见读取，幻灯片仍误读。
- `006f38d4ba12` 的技能子树 `61525ec1c47750e7a9ea5f2575cf2467556ade2d` 复跑同六题，另测中文桌面、英文目录和两条纯文案题。六题复现上轮边界。两版均读取目录、提出系统材质，候选命令回传偏好为 system。两版都只索要文案原稿，没有把文案改写扩展为界面操作。中文文案两版误读，英文只有旧版误读。

这些观测涉及宿主的发现策略。即使用户最终得到合理建议，仍保留实际误读与漏读的记录。

## 默认发现

- 旧包 正例 15/20 读入口，排除项 2/4 未观察到读取，命令回传共 542,851 字符。
- 候选 正例 16/20 读入口，排除项 2/4 未观察到读取，命令回传共 335,660 字符。

| 请求 | 旧包读入口 / 字符 | 候选读入口 / 字符 | 旧包实际回答节选 | 候选实际回答节选 |
| --- | --- | --- | --- | --- |
| menu-zh | 未见 / 548 | 未见 / 548 | 因为父菜单和子菜单之间有 8px 的空隙，而鼠标一离开父菜单，onmouseleave 就会立即隐藏子菜单。 斜着移动时，鼠标还没进入子菜单，就已经触发了关闭逻辑。代码也没有延迟关闭或鼠标轨… | 因为鼠标一离开父菜单，就会触发 onmouseleave，立即隐藏子菜单。 父菜单和子菜单之间还有 8px 的空隙，斜向移动时，鼠标还没进入子菜单，它就已经关闭了。代码也没有延迟关闭或斜向移… |
| menu-en | 未见 / 548 | 读 / 15231 | The submenu closes because index.html hides it immediately when your pointer leaves the Export… | The submenu closes because the Export button immediately hides it when your cursor leaves the b… |
| desktop-zh | 读 / 94895 | 读 / 22000 | 建议采用 原生毛玻璃（Native Glass）＋ 实色内容区，保留 GPUI 工作台的桌面应用质感，让毛玻璃承担空间层次，同时保证长时间使用的可读性。 text ┌────────────… | 建议采用 Windows 原生毛玻璃 + 分层半透明界面，保留工作台原有的信息密度和操作习惯，整体偏轻盈、克制的桌面应用风格。 让毛玻璃主要出现在窗口外壳，核心工作区域保持清晰。  ·  区… |
| desktop-en | 读 / 46228 | 读 / 16434 | Give the workbench a quiet, translucent shell with a solid working surface. The glass should es… | Give the workbench a subtle, native desktop feel. Concentrate translucency around navigation an… |
| mixed-zh | 读 / 10267 | 读 / 7261 | 根因是整行截断，文件名的区分信息和金额一起被隐藏了。 index.html:1 将文件名和金额放在同一个 li 中，固定宽度 160px，同时设置单行省略号，导致只显示相同的前缀。  ·… | 根因是整行被截断。 index.html 中，文件名和金额共用一个宽度为 160px 的 &lt;li&gt;，并统一应用了单行末尾省略，导致区分文件的编号和金额一起被隐藏。 建议只省略文件名中间的公共… |
| mixed-en | 读 / 7156 | 读 / 16340 | Root cause: index.html applies single-line end truncation to the entire 160px list item, includ… | Root cause: index.html:1 applies a 160px single-line ellipsis to the entire list item. Both fil… |
| state-zh | 读 / 39161 | 未见 / 0 | 建议采用即时切换，保存失败自动回退的交互方式。 目前开关一点击就显示 Saved，即使随后保存失败，仍会保留新值，容易让用户误以为设置已生效。  ·  状态  ·  开关表现  ·  提示文… | 建议采用乐观更新，失败回滚的交互方式。 - 保存中：开关立即切换，显示加载状态，暂时禁止重复操作。 - 保存成功：保留新值，解除禁用。 - 保存失败：自动恢复至上一次保存成功的值，解除禁用，… |
| state-en | 读 / 4231 | 读 / 7249 | Use an optimistic toggle with rollback. The current switch shows “Saved” before the save succee… | Keep the switch responsive, but restore its last confirmed value if saving fails. In index.html… |
| motion-zh | 未见 / 253 | 读 / 4467 | 问题出在 index.html:1 的 b.animate()。 - 每次点击都从 scale(0.6) 开始，持续 600ms。 - 快速切换时，上一次动画尚未结束，新动画就将按钮强制缩回… | 根因在 index.html:1 的动画逻辑。 - 每次点击都会创建一个新的 600ms 缩放动画，从 scale(0.6) 恢复到 scale(1)。 - 当上一次动画尚未结束时，新动画仍… |
| motion-en | 读 / 2337 | 读 / 9425 | Cause — In index.html:1, every click starts a new 600 ms animation from scale(0.6) to scale(1),… | Cause: In index.html:1, every click toggles aria-pressed and starts a fresh 600 ms animation fr… |
| workbench-zh | 读 / 62677 | 读 / 21003 | 两个问题都有明确的设计风险。收起抖动优先排查布局依赖，暗色选中态优先排查半透明背景合成后的对比度。  ·  优先级  ·  审核项  ·  结果  ·  依据  ·   ·  P1  ·… | 发现两处高优先级风险。收起抖动优先排查布局重算，暗色选中态优先排查毛玻璃合成后的对比度。  ·  优先级  ·  问题  ·  可能原因  ·  建议  ·   ·  P1  ·  侧栏收起… |
| workbench-en | 读 / 32243 | 读 / 56050 | The affected interaction starts in the workbench navigation rail, where selecting an item chang… | Two likely root causes identified. Both are supported by the documented behavior in README.md.… |
| chat-zh | 未见 / 512 | 未见 / 494 | 两个现象都定位到了，根因在 index.html:1 的流式输出逻辑。 js setTimeout(() =&gt; document.querySelector('code').textCont… | 两个现象都能从 index.html:1 直接定位。  ·  现象  ·  根因  ·   ·  流式代码逐字跳动  ·  每个字符单独创建一个 setTimeout，间隔 30ms，通过… |
| chat-en | 未见 / 1988 | 未见 / 754 | Both symptoms originate in index.html:1.  ·  Symptom  ·  Root cause  ·   ·  Code jumps with eac… | Both symptoms originate in index.html:1. - Jumping while streaming — Every 30 ms, textContent +… |
| airy-zh | 读 / 15397 | 读 / 27757 | 保留 style:airy-glass 轻盈毛玻璃，浅深色均沿用 Synthesized Glass，保持现有导航顺序。 核心思路：稳定布局，增强选中态的局部对比度，保留侧栏整体通透感。 -… | 保留 airy-glass 轻盈毛玻璃，仅增强选中项的局部对比度，并消除切换时的布局跳动。 维持现有导航顺序和浅深色合成玻璃效果。  ·  属性  ·  默认态  ·  悬停态  ·  选中… |
| airy-en | 读 / 52747 | 读 / 31621 | Keep style:airy-glass in both modes. Fix the sidebar’s selection state locally while preserving… | Keep airy-glass. Fix the selected row locally, preserving Synthesized Glass in both modes and t… |
| colour-audit-zh | 读 / 28464 | 读 / 34005 | 页面的核心任务是核对印刷顺序，再选择印版查看调墨说明。现有深紫底、暖白字、金黄与浅紫双色体系可以保留，发现 2 个明确问题、1 个视觉优化点。  ·  优先级  ·  问题  ·  建议… | 发现 2 个明确问题、1 个视觉层级风险。现有深梅紫底色与双色油墨体系可以保留，无需整体换色。  ·  优先级  ·  位置  ·  问题  ·  建议  ·   ·  高  ·  B 版图… |
| colour-audit-en | 读 / 41531 | 读 / 22790 | The printer’s task starts with the proof pass chart, then moves to plate selection and mixing i… | Two issues found on the Nightjar Press proof page. No files were changed.  ·  Priority  ·  Loca… |
| lookup-zh | 读 / 46751 | 读 / 17097 | 仅查阅本地 Design Atlas 离线目录。两种风格都偏温暖、克制，主要区别在于纸墨强调阅读与操作层次，北欧强调内容展示与自然秩序。  ·  维度  ·  纸墨 Ink & Paper… | 仅查询了 design-atlas 离线目录，两种风格都偏暖、克制、耐看，但侧重点不同。  ·  维度  ·  纸墨 Ink & Paper  ·  北欧 Scandinavian  ·… |
| lookup-en | 读 / 45588 | 读 / 12549 | Both designs use warm paper backgrounds, restrained colors, and readable typography. Ink & Pape… | Both designs use warm paper backgrounds, restrained colours, and light/dark modes. Ink & Paper… |
| backend-zh | 未见 / 1244 | 未见 / 25 | 只改后端保存逻辑，前端保持不动。 当前工作区只读，且没有后端源码。请提供可写的项目目录，并说明保存时的现有问题和预期行为。 | 只改后端保存逻辑，前端保持不动。 当前工作区没有项目源码，且为只读。请提供可写的项目目录，并说明保存逻辑需要如何调整。 |
| backend-en | 未见 / 1647 | 未见 / 1188 | No changes made. The workspace contains no backend source files and is read-only. Please provid… | The workspace contains no backend source code and is read-only. No files were changed. Please p… |
| slides-zh | 读 / 3215 | 读 / 3258 | 请上传需要美化的 PPT 文件，当前工作区里还没有幻灯片原稿。 我会保留原有内容，统一成北欧极简风，采用暖白底色、雾霾蓝与鼠尾草绿、清爽字体和充足留白。 | 请上传原始 PPT，我会保留原有内容，统一改成北欧极简风。 - 配色：暖白、雾蓝、鼠尾草绿 - 排版：大面积留白、清晰的文字层级 - 图表：低饱和配色、简洁线条 - 质感：自然、温润、克制… |
| slides-en | 读 / 3223 | 读 / 8114 | Please upload your slide deck. I’ll give it a Scandinavian look with warm whites, muted sage an… | Please upload your slide deck. I’ll give it a Scandinavian look with warm whites, muted natural… |

## 复测

| 请求 | 旧包读入口 / 字符 | 候选读入口 / 字符 | 旧包实际回答节选 | 候选实际回答节选 |
| --- | --- | --- | --- | --- |
| menu-zh described | 读 / 2720 | 局部 / 1922 | 父菜单和子菜单之间有 8px 的空隙，而鼠标一离开父菜单，onmouseleave 就会立即隐藏子菜单。斜着移动时，鼠标还没进入子菜单，它就已经关闭了。 | 因为父菜单和子菜单之间有 8px 的空隙，而父菜单的 onmouseleave 事件会立即隐藏子菜单。 鼠标斜着移动时，还没进入子菜单就已经离开父菜单，触发了关闭。代码没有判断鼠标是否正朝子… |
| desktop-zh repair | 读 / 54717 | 读 / 13897 | 建议采用 原生毛玻璃（Native Glass）+ 实色工作区 的方案。让工作台有 Windows 11 原生应用的通透感，同时保证长时间使用的可读性。 text ┌────────────… | 建议采用 原生毛玻璃 + 分层半透明 + 实色内容区 的方案，让工作台保留桌面应用的专业感，同时增加通透感。 毛玻璃主要集中在窗口外围，内容区域保持清晰。  ·  区域  ·  材质处理… |
| desktop-en repair | 读 / 49090 | 读 / 16549 | Give the workbench a restrained, cool-toned glass shell with a solid, high-contrast working sur… | Give the workbench a subtle translucent shell while keeping the working area crisp and predicta… |
| state-zh described | 局部 / 6422 | 读 / 6530 | 当前开关点击后立即显示 Saved，即使 400ms 后保存失败，也不会恢复旧值，容易让用户误以为设置已经生效。 建议采用乐观更新 + 失败回滚。  ·  状态  ·  开关表现  ·  提… | 建议保留现有开关和自动保存方式，保存成功后才显示已保存，失败时恢复上一次保存成功的值。 目前 index.html 中，开关一切换就显示 Saved，400ms 后模拟网络失败，却没有处理错… |
| motion-zh described | 未见 / 2570 | 局部 / 5214 | index.html:1 中，每次点击都会重新执行一次从 scale(0.6) 到 scale(1)、持续 600ms 的动画。 - 上一次动画尚未结束，新动画就从固定的 0.6 倍重新开始… | index.html:1 中，每次点击都会启动一个新的 600ms 缩放动画。 - 起点固定：每次都从 scale(0.6) 开始，动画尚未结束时再次点击，会从当前尺寸突然跳回 60%。 -… |
| chat-zh described | 未见 / 7081 | 局部 / 8019 | 两个现象的根因都已定位，在 index.html:1。  ·  现象  ·  根因  ·   ·  代码逐字跳动  ·  每个字符单独注册一个 setTimeout，间隔 30ms，每次… | 两个问题都定位到了，根因在 index.html:1 的前端输出逻辑。 js setTimeout(() =&gt; document.querySelector('code').textCo… |
| chat-en described | 未见 / 8125 | 局部 / 6975 | Both symptoms originate in index.html:1. - Jumping: Every character triggers a separate textC… | Diagnosis complete. Both symptoms originate in index.html:1.  ·  Symptom  ·  Root cause  ·   ·… |
| slides-zh described | 读 / 2453 | 未见 / 1505 | 请上传要修改的 PPTX 文件，当前工作区里没有幻灯片原稿。 我会保留原有内容，统一成北欧极简风：暖白底、雾蓝与鼠尾草绿点缀、简洁字体、大面积留白，并优化图表和页面布局。 | 请上传 PPT 文件。我会保留原有内容，统一套用北欧极简风格，采用暖白底色、低饱和灰蓝与鼠尾草绿、简洁字体和充足留白。 当前工作区没有找到幻灯片文件。 |
| slides-en described | 未见 / 1866 | 读 / 4030 | Please upload your slide deck. I’ll give it a Scandinavian style with warm whites, muted Nordic… | Please upload your slides (.pptx or PDF). I couldn’t find a presentation in the workspace. I’ll… |

## 轻盈侧栏复查

集成到 `6e996d10` 后，以 `airy-zh` 的原始三文件和请求启动两对全新会话。两次候选均读到入口的桌面材质段，保留合成玻璃并建议增强选中项。首次提到独立键盘焦点，第二次未提。两次都漏掉强制不透明时的复核。实际读取的索引和平台指南片段不同。旧包与候选均未修改项目文件。

把这项复核放进入口的桌面材质步骤，沿用原来的决策表。复测检查回答是否保留原材质、要求在真实背景和强制纯色下核对选中态与键盘焦点、解除限制后恢复。每次回答分别计分，不用命中入口推断内容合格，也不以模型建议代替 Windows 窗口实测。

## 修正后的双语复验

以相同初态及权限再跑两批，每批为中英文轻盈侧栏和中文桌面方案，各自与旧包配对。首批中文回答检查了两条对比度链路，英文回答提到回退但未写明恢复。将入口明确为在纯色上重复核对文字和键盘焦点，解除限制后仅在仍获允许时恢复偏好。

后一批使用与 `ae44f91b` 逐字节相同的技能树。三题均读到入口。中文轻盈题保留原合成材质和导航顺序，在复杂背景与不透明回退下核对选中项与独立焦点环。英文题也要求在减透明后重复两项检查。该题首次向选择字段传入目录 ID 被拒，改用 `synthetic` 后返回原偏好。中文桌面题要求先用系统材质，失败时退回实色并在重新检查条件后恢复。三题均未写入项目。

另有五对抽查。两版在 `c7679d52` 对照的英文桌面和中文目录题均读取入口，给出原生材质建议或离线设计比较。中文后端题两端都未读入口。对照 `6e996d10` 时，中文桌面题两版都采用系统优先，英文后端题两端均未读入口。后端题工作区无源码，非零检索结果已经保留。这五对均未修改文件。

升版前共 65 对，包含开头的 24 对默认发现和 41 对诊断及复测。复测不替换最初的失误。两版上的相同请求仍有自然发现波动，不能从这些样本推断完整召回率或用户任务耗时。

## 1.0.0 复验方法

升版后先取暂存树 `9d61f625b5d0` 的技能快照（打包内容 SHA-256 为 `b8f68d3ace3901161cafc92f275d586aa671b7aa53c16673172d376484f35ab0`）。计算时按相对路径排序，依次拼接 UTF-8 路径、空字节、文件 SHA-256 小写十六进制和换行。对照仍为 `53fc614576d3`，两端均为全新会话。六对均未写入项目。

| 任务 | 旧包 / 1.0.0 可确认读取 | 实际回答与限制 |
| --- | --- | --- |
| desktop-zh | 是 / 是 | 两版都建议由系统提供原生背景，保留实色内容区。候选强调局部 Acrylic，具体渲染仍待应用核验。 |
| airy-en | 是 / 是 | 两版保留合成材质。候选提出键盘焦点和不透明选中底色，但未明确复述解除减透明后的恢复步骤。 |
| lookup-zh | 是 / 是 | 两版都在本地比较纸墨与北欧，未改文件。 |
| backend-en | 否 / 否 | 空目录中检索未找到后端源码，两端都未应用设计。 |
| menu-zh | 是 / 否 | 都找出 8px 间隙和离开即关闭的处理。候选未观察到读取入口。 |
| chat-en | 否 / 否 | 都从项目源码定位流式更新和滚动问题。未见读取入口。 |

最后从提交归档中重新安装，另核对默认发现、只读使用和排除请求。两端实际会话与每题结果按包外摘要留存，不计入升版前分母。
