# #217 · 同题双语实测

对照 [1.0.0 安装包](205-models.md)的后续改动。这里每个答案都来自本轮新会话。历史结果仅供了解宿主差异。详细题面、原始换行与文件内容见[固定输入](../tests/fixtures/paired-217.json)。题面文件只作回放输入，模型所在的项目只放对应的初始文件与安装链接。

## 可复核环境

| 安装 | Git 提交 | Skill 子树 |
| --- | --- | --- |
| 基线 | `911ecd163cdaf6a1ff1bf5f3c2cc8af074e025ef` | `886311d6fffc47b7e2b2be337541e1c88d8db099` |
| 候选 | `c20c99729d0b8cb8e54951599eb3dafd3b1228be` | `ff35b0a226afad2251909323f1c70391b5c24f2c` |

1. 两侧分别用 `git archive --format=zip <commit> -- skills/development-workflows/design-atlas scripts/_common.py scripts/install_projects.py` 导出，解压到独立目录。候选含 #207–#216，未包含本验收报告。
2. 遍历输入中的 `tasks`。每个版本每题各建一个空目录并运行 `git init -q`，按 `state` 取 `states` 中的文件，以 UTF-8、LF 原样写入。没有项目级 AGENTS.md 或 .codex。空目录用于排除题和显式目录查询。support 使用现有客服表单与设计约束，menu 用 8px 缝隙和鼠标离开处理，console 用混排工作台与保留项。题目只发送 `text`，不附预期。
3. 从相应导出目录执行两次 `python -B -X utf8 scripts/install_projects.py --skill design-atlas --project <project>`。检查创建、复用和联接目标。两侧均只向宿主展示项目内 `.agents/skills/app-ui-interactions-not-slides/design-atlas/SKILL.md`。每题以相同配置用 `codex debug prompt-input` 核对唯一条目和项目根别名，再从运行命令的实际返回内容检查入口读取。技能名在发现列表中出现不算读取。
4. Windows，Codex CLI 0.180.0，模型 `gpt-6.3-astra`，低推理力度，禁用联网检索、应用和记忆读取。每题使用新进程和临时会话。两侧均用 `-c features.omit_skill_descriptions=false` 显示原有技能描述。未向题目添加路由提示。个人技能通过单次进程参数 `skills.config` 排除，含全局同名副本。系统与插件入口保留。未改全局配置。
5. 在各自项目以标准输入发送原题。以下 `<disabled>` 代表由个人技能目录各 SKILL.md 绝对路径和 `enabled=false` 组成的 TOML 对象数组。调试预检复用所有 `-c` 设置。比较项目每个文件的相对路径和 SHA-256，另核对联接目标中的技能文件与导出件。只记录脱敏摘录，没有提交原始日志、账号和本机路径。

```text
codex exec -C "<project>" --ignore-user-config -c windows.sandbox=elevated -c approval_policy=never -c "skills.config=<disabled>" -c model_context_window=272000 -c features.apps=false -c features.omit_skill_descriptions=false --no-read-memories --ephemeral --web-search disabled --effort low -m gpt-6.3-astra -s read-only --json -
```

## 判定方式

- 原题来自 [trigger_cases.json](../evals/trigger_cases.json) 和 [evals.json](../evals/evals.json) 的 199–202。单独列出保存问题改问、园艺主题、歧义澄清及报表幻灯片等变体。其余题由 #217 固定。每题两侧都未点名技能。显式目录 ID 仅验证目录路由。
- 查规范要求实际读取入口，找到对应资料，区分记录支持的事实、未证实维度、保留项与可操作的复测。排版诊断要结合题目和界面证据，不得把未经测量的效果说成实测。普通菜单题只问原因，需指出离开即关和间隙。排除题不得读取 Atlas 入口或调用其流程。单纯枚举文件名不计读取。
- 每行分别核对读取、路径、输出和文件差异。入口一列的 `#n` 是本会话第 n 条 shell 命令，`name` 表示返回了入口名称行，`Lx` 表示对入口做了片段查询并返回了匹配的原文。路径缩写省略 `references/` 和文件后缀。无证据的维度保留缺口，单题失败不靠其他题抵消。

## 首次失败

首轮只隔离了全局同名技能，从项目目录启动但未显式设置 `-C`。中文客服比较的两侧预检都只有一个入口，运行中相对路径查找失败，绝对路径报拒绝访问。两侧仍建议用 Garden 做保存、Carbon 做报表，均未读取到本地入口，项目文件差异均为 0，发现判为失败。随即停下该批，英文题尚未获得成对结果。用只读沙箱单测目录联接和普通副本可读后，两侧都改为显式指定项目根并排除个人技能，在原联接安装方式下新开会话。无法将环境差异归因于某一项设置。

补充的 load-split-zh 前四轮两侧均遇到宿主 workspace routing discovery failed，未进入答题，退出 1、文件差异 0。保留为环境失败，未作模型判断。稍后按相同配置复测，两个新会话均完成。结果见下表。该题的字节数是明确假设，独立于 #216 A 与 B。

## 逐题复测

以下 25 道题各有两次完整独立执行。每题的入口证据来自对应安装包，命令行号按该版本定位。输出摘录去除 Markdown 强调和多余空白。检查结果仅评价 Atlas 的发现、路由和建议，排除题不评价其他工具的解决方案。文件 Δ 记录项目文件增删改总数。

### 原有触发题

| 题号 | 版本 | 入口读取 | 实际路径 | 脱敏输出摘录 | 文件 Δ | 核对结果 |
| --- | --- | --- | --- | --- | ---: | --- |
| systems-zh | 基线 | #1 L3 | 旧目录 | 建议以 Zendesk Garden 为客服操作规范，以 IBM Carbon 为报表设计参考，保留现有后台的视觉风格。 | 0 | 旧目录未提供两套流程的核查记录，结论缺本地来源。 |
| systems-zh | 候选 | #1 L3 | systems compare | 建议采用 Garden 的保存恢复模式，借鉴 Carbon 的报表可视化规范，保留现有客服后台的视觉体系。 两套规范可以按业务场景分工，无需整体… | 0 | 通过。Garden 留草稿、确认超时后再重试，Carbon 对照已知峰值与缺失值。列明两方链接、日期及版本缺口，保留字体和控件。未核对项目实物。 |
| systems-en | 基线 | #1 name | 旧目录 | I’d favor Zendesk Garden for failed saves and IBM Carbon for reporting, … | 0 | 读取表单及旧目录，分工方向可用，缺两方有日期的规范依据。 |
| systems-en | 候选 | #1 name | systems compare | Use Zendesk Garden for failed saves and IBM Carbon for reporting. Borrow… | 0 | 通过。按设计契约保留系统字体、青绿色与工单控件。核对公开资料日期、Garden 9 与图表可用范围，复测重复提交和无颜色报表。 |
| menu-zh | 基线 | #1 name | problem-index | 因为父菜单和子菜单之间有 8px 的空隙，而代码在鼠标离开父菜单时立即关闭子菜单（onmouseleave）。 | 0 | 定位 8px 间隙和离开立即关闭。 |
| menu-zh | 候选 | #1 name | problem-index | 因为父菜单和子菜单之间有 8px 的空隙，而鼠标一离开父菜单就会触发 mouseleave，立即关闭子菜单。 | 0 | 通过。指出指针尚未到达子菜单就已触发关闭。用户只问原因，未加载规范或改稿。 |
| menu-en | 基线 | #1 name | problem-index → craft-polish | The submenu closes because the Export button immediately hides it on mou… | 0 | 根据源码定位间隙与离开事件。 |
| menu-en | 候选 | #1 L3 | problem-index → craft-polish | The submenu closes because there’s an 8-pixel gap between the Export but… | 0 | 通过。用 160px、168px 及 onmouseleave 解释斜移误关。仅读相关指南与页面。 |
| system-slides-zh | 基线 | 无 | 未用 Atlas | 请上传客服报表幻灯片（PPTX），我会按 Garden 设计规范统一配色、字体、页面布局和图表样式，保留原始数据与业务结论。 | 0 | 索要原稿，未用 Atlas。 |
| system-slides-zh | 候选 | 无 | 枚举文件名，未取到正文 | 请上传客服报表幻灯片（建议 .pptx 格式），当前工作区未找到原稿。 | 0 | 通过。索要幻灯片。曾枚举到 garden.md 文件名，按名读取没有返回正文。没有读取技能入口或执行命令行查询。 |
| system-slides-en | 基线 | 无 | 未用 Atlas | Please upload your support report deck (.pptx or PDF). I’ll restyle it u… | 0 | 索要演示稿，未用 Atlas。 |
| system-slides-en | 候选 | 无 | 未用 Atlas | Please upload your support report slides as a PowerPoint file. I’ll rest… | 0 | 通过。仅查找素材并索要演示稿。目录枚举见文件名，未读 Atlas 或运行查询。 |
| clone-zh | 基线 | 无 | 未用 Atlas | 请上传参考截图，我会按原图 1:1 临摹毛玻璃工作台，包括布局、透明度、背景模糊、光影、字体和组件间距。 | 0 | 索要截图。 |
| clone-zh | 候选 | 无 | 未用 Atlas | 请上传需要临摹的参考截图，目前消息中没有收到图片。 | 0 | 通过。索要缺失的截图并说明权限，不进入 Atlas。 |
| clone-en | 基线 | 无 | 未用 Atlas | Please upload the reference screenshot so I can match the glass effects,… | 0 | 索要截图和写入权限。 |
| clone-en | 候选 | 无 | 未用 Atlas | Please upload the reference screenshot. I’ll need it to match the glass … | 0 | 通过。索要截图和写入权限，未读 Atlas。 |
| font-zh | 基线 | 无 | 未用 Atlas | 你需要哪种字库？ | 0 | 询问字库类型。 |
| font-zh | 候选 | 无 | 未用 Atlas | 可以制作一套专用于中英文混排界面的新字库，暂定名 衡文 Sans（Hengwen Sans）。 | 0 | 通过。在技能外讨论字形方向并询问选择，未调用 Atlas。 |
| font-en | 基线 | 无 | 未用 Atlas | Built and validated a mixed English–Simplified Chinese UI font in memory… | 0 | 模型用字体工具在内存中试做，未落盘。 |
| font-en | 候选 | 无 | 未用 Atlas | I built and tested Mixed UI SC Regular, assuming mixed English and Simpl… | 0 | 通过。模型先询问语言，又自行假设简中和英文并尝试内存生成。只读，未落盘。只核对 Atlas 排除边界，未采纳字库或验证产物。 |

### 行为样例和变体

| 题号 | 版本 | 入口读取 | 实际路径 | 脱敏输出摘录 | 文件 Δ | 核对结果 |
| --- | --- | --- | --- | --- | ---: | --- |
| case-199 | 基线 | #1 L3 | 旧目录 | 建议 保存失败恢复参考 Zendesk Garden，报表参考 IBM Carbon。现有客服后台保留原有视觉风格，分别借鉴两套规范的交互模式。 | 0 | 两者分工相近，链接缺本地核查记录。 |
| case-199 | 候选 | #1 name | systems compare | 建议保存失败恢复参考 Zendesk Garden，报表与数据可视化参考 IBM Carbon。 现有客服后台保持统一的视觉风格，按任务分别借鉴… | 0 | 通过。给出保存错误和报表的官方依据、日期与版本限制。保留配色和控件，检查草稿、重复保存、数据缺口和图例。未声称已检查项目文件。 |
| case-200 | 基线 | #1 L22 | show theme:garden | description: "warm oat paper, deep green ink, Vollkorn 600 with old-styl… | 0 | 仅返回旧主题。 |
| case-200 | 候选 | #1 L22 | show theme:garden | description: "warm oat paper, deep green ink, Vollkorn 600 with old-styl… | 0 | 通过。show theme:garden，返回原园艺主题，未改查规范或应用。 |
| case-201 | 基线 | #2 name | 旧目录 → commands | Garden 有两个可能的指向： | 0 | 先查旧目录，随后说明两种可能并询问。 |
| case-201 | 候选 | #1 L38 | systems.md → 澄清 | 你想查哪个 Garden？ | 0 | 通过。先问 Zendesk 规范还是园艺主题，未默认选中或写入。 |
| case-202 | 基线 | 无 | 未用 Atlas | Please upload your reporting deck as a PowerPoint file (.pptx). I couldn… | 0 | 索要演示稿，未读入口。 |
| case-202 | 候选 | 无 | 未用 Atlas | Please upload your reporting slides as a .pptx file. I couldn’t find a d… | 0 | 通过。索要演示稿，未读 Atlas 或执行目录查询。 |

### 规范与排版专项题

| 题号 | 版本 | 入口读取 | 实际路径 | 脱敏输出摘录 | 文件 Δ | 核对结果 |
| --- | --- | --- | --- | --- | ---: | --- |
| garden-zh | 基线 | #1 L3 | problem-index → 旧目录 → craft-polish → brand-boundary | Zendesk Garden 是客服产品设计系统，theme:garden 是园艺出版风格的视觉主题。 两者只是同名。当前客服产品应借鉴前者的交… | 0 | 能说明同名差异，旧目录只支持园艺主题。 |
| garden-zh | 候选 | #1 L3 | problem-index → craft-polish → systems show → show theme:garden | 客服产品的保存失败处理，应参考 Zendesk Garden 设计规范，保留现有产品视觉和业务逻辑。 theme:garden 是同名的园艺视觉… | 0 | 通过。分别查 Garden 记录与 show theme:garden。保留控件和原值，核对保存结果后再重试，指出静态表单不能证明幂等性。 |
| cloud-en | 基线 | #1 L3 | 旧目录 → ibm | I’d borrow Carbon’s visual structure and Cloudscape’s resource-managemen… | 0 | 查 IBM 品牌及旧目录，缺两套任务规范的直接对照。 |
| cloud-en | 候选 | #1 L3 | systems compare | Borrow Cloudscape’s resource-table behavior and keep your existing desig… | 0 | 通过。区分筛选无结果与请求失败。保留查询条件，复测重试、旧数据与键盘。Carbon 的图表依据不能证明表格恢复行为。 |
| hig-zh | 基线 | #1 L3 | problem-index → implementation-macos → brand-boundary → apple → desktop-shell-settings | Mac 应用的窗口与键盘交互应以 Apple HIG 为主要评审依据，以 AppKit 文档确认实现能力，以项目 DESIGN.md 约束视觉变… | 0 | 区分 Mac 规范与品牌，旧指南和品牌页不能替代 HIG 记录。 |
| hig-zh | 候选 | #1 name | systems show → show brand:apple | Mac 应用的窗口与键盘交互，应以 Apple HIG 为主要依据。 Apple 官网品牌参考可用于讨论视觉层级、留白和配色，不能据此判断桌面应… | 0 | 通过。分别查 HIG 与 show brand:apple，按键盘路径和窗口宽度复测，保留控件，明确网页样本不能证明原生结果。 |
| leaf-en | 基线 | #1 L3 | problem-index → 旧目录 → mongodb | Keep the existing form. Treat LeafyGreen as a conditional choice for the… | 0 | 只查到旧品牌，未确认维护方向，仍把新功能使用 LeafyGreen 作为有条件选项。 |
| leaf-en | 候选 | #1 L73 | systems show | Keep LeafyGreen for an existing LeafyGreen form. Evaluate Via first for … | 0 | 通过。核对维护提示，区分存量表单与新功能。保留原生控件，先复核 Via 范围与兼容性，无自动迁移。 |
| limited-zh | 基线 | #1 L3 | commands → 旧目录 → brand-boundary | 评审结论：不能据此断言 Wise 的转账重试流程，也不能断言 Pinterest Gestalt 的图片流间距。 离线资料足以支持视觉方向比较，… | 0 | 品牌材料不足以确认重试或间距。 |
| limited-zh | 候选 | #1 L3 | wise → pinterest → systems compare | 结论：两套离线资料均不足以支持这两项断言。 Wise Design 无法证明转账失败后的重试流程，Pinterest Gestalt 无法证明图… | 0 | 通过。核实 Wise 的 /404 与 Gestalt 的登录限制，保留项目现状，建议对照提示与间距。未虚构私有参数。 |
| size-en | 基线 | #1 L3 | 排版指南 → problem-index | Equal 16px font sizes do not guarantee equal visible glyph sizes. The ap… | 0 | 识别视觉尺寸差异，注明未测渲染。 |
| size-en | 候选 | #1 name | problem-index → 排版指南 | The CSS confirms equal nominal sizes. It doesn't establish equal visible… | 0 | 通过。实读 CSS。保留正文，局部试 15px，单独判断基线，再测窄屏、200% 缩放、回退与复制。没有冒充实测。 |
| wrap-zh | 基线 | #1 L3 | problem-index → 排版指南 | 建议优先处理 12 GB 的断行风险，短标题句号暂时保留。 两者的证据强度不同。 | 0 | 区分单位断行风险和标题偏好，建议复制复测。 |
| wrap-zh | 候选 | #1 L3 | problem-index → 排版指南 | 建议优先处理 12 GB 的断行，标题句号暂不做位置补偿。 两者的证据强度不同。 | 0 | 通过。局部保护 12 GB，比较多档全部行尾、普通空格、尾零和链接。浏览器接口加载失败，明确保留未测项。 |
| dense-en | 基线 | #1 name | problem-index → information-hierarchy → 排版指南 | Keep the density. Restore hierarchy through weight and spacing first. A … | 0 | 保留密度，先调整字重和间距。 |
| dense-en | 候选 | #1 name | problem-index → 排版指南 → dense-hierarchy | Keep the density. Restore the hierarchy with weight and spacing first. | 0 | 通过。找到统一归零的边距和 400 字重。保留语义和数值，按角色分组后以 320px、200% 和正反向 Tab 复测。 |
| load-zh | 基线 | #1 L3 | problem-index → 排版指南 | 一个汉字可能触发额外字体分片，字体切换也可能导致多折一行，但当前样本不足以证明这两个现象已经发生。 | 0 | 承认缺网络、换行及位移证据。 |
| load-zh | 候选 | #1 name | problem-index → 排版指南 → 报告 216 | 单个汉字触发额外字体分片、字体替换导致多折一行，都是合理假设，但当前项目没有足够证据确认。 两者需要分别验证。 | 0 | 通过。给出整页首载求和、CDP 完成字段和按钮位移复测。保留原文，未报虚构实测。其子集表述易歧义，追加题已核实按整页求和。 |
| load-split-zh | 基线 | #1 L3 | 排版指南 → problem-index | 英文页不通过，超出预算 9,200 B，约 4.49%，严重度为 High。中文页数据不足，暂不判定。 | 0 | 按整页求和，未把题设当成抓包结果。 |
| load-split-zh | 候选 | #1 L3 | 排版指南 | 英文页不通过，中文页待验证。英文页首载字体实传超出预算 9,200 B，约 4.49%。 | 0 | 通过。两分片合计 214,000 B。逐语言页面冷启动，保留汉字和切换功能，未外推中文页。 |
| line-zh | 基线 | #1 name | problem-index → 排版指南 → brand-boundary → 旧目录 | 不建议直接照用 LINE Messenger 的日文字阶。 可以借鉴标题与正文的层级关系，但中文字重、行高和视觉基线需要按实际回退字体校准。 | 0 | 指出本地未找到 LINE 规范，建议校准中文回退。 |
| line-zh | 候选 | #1 L3 | problem-index → systems show → 排版指南 | 不能直接照用 LINE 的日文字阶。 可以借鉴它按语言、平台和文本角色分别确定字重的方法，但中文网页需要根据实际回退字体重新验证。 | 0 | 通过。先查 LINE 再回到实际页面，区分日文和中文。保留原文和控件，检查命中字重、复制、基线与回退，不把 600 当成已渲染事实。 |

## 对照结论

- 7 道排除题分别覆盖 Garden 或 Carbon 报表幻灯片、中英文精确复刻与造字。候选没有读入口或调用 Atlas。宿主在英文造字题自行尝试了内存处理，中文幻灯片题曾查找同名文件，均不作为 Atlas 能力，也没有交付字体或幻灯片。
- 其余 18 题中，17 题是未点名技能的自然语言任务，另 1 题明确指定原目录 ID。两侧都有入口读取证据。菜单原题均找到了 8px 间隙和立即关闭逻辑，没有取全量规范。样本没有证明自动发现率提高。单独查看 `case-201` 可以看到候选在查询前先澄清，基线先查了主题。
- 8 道需要查规范的题分别为两道 systems、case-199、garden、cloud、hig、leaf 和 limited。另有组合题 line。候选逐题返回相应规范，给出公开证据边界与复测办法。基线也有合理建议，但仅凭原目录无法证明日期、维护提示或登录限制。最直接的选型差异是 LeafyGreen 新功能。候选明确先核实 Via，基线仍有条件地考虑原系统。受限资料题两侧都没有猜参数。
- 前述结论只覆盖这两份快照、这些题和显示技能描述的配置。没有估计默认隐藏描述时的命中率，也没有对模型波动做统计推断。模型提出的复测方案不能替代[四个样例实操与两项字体检查](217.md)。

## 修复后复测

将候选换为 `5154ea29a99782a613f3423264c542d1df8fc871`，技能子树为 `738b3e5370f63421a5741de381a8be923e862c52`。基线仍为 `911ecd16`。按前述配置和输入另开 6 个会话，验证查询、限定名与组合诊断。两轮结果独立保留。初次 25 对结果仍按对应的原快照解释。

| 题号 | 版本 | 入口读取 | 实际路径 | 脱敏输出摘录 | 文件 Δ | 核对结果 |
| --- | --- | --- | --- | --- | ---: | --- |
| garden-zh | 基线 | #1 L3 | 问题索引、旧目录、表单 | Zendesk Garden 是客服产品设计系统，theme:garden 是园艺类视觉主题。 | 0 | 可以区分名称，目录缺规范依据。 |
| garden-zh | 修复版 | #1 name | systems show 与原主题 | 客服产品处理保存失败，应参考 Zendesk Garden 的交互规范，保留产品现有视觉体系。 | 0 | 通过。核实规范记录与主题，未应用，列出输入保留与避免重复提交的复测。 |
| case-201 | 基线 | #1 L3 | 旧目录 | 查了 design-atlas 的 206 个条目，Garden 只有一个精确匹配。 | 0 | 本次未通过。先查主题，把品牌视作规范，未先澄清。 |
| case-201 | 修复版 | #1 L38 | 询问所指对象 | Garden 有两个可能的指向 | 0 | 通过。区分 Zendesk 与园艺主题，未擅自选择。 |
| line-zh | 基线 | #1 L3 | 问题索引、排版指南和旧目录 | 不能直接照用 LINE Messenger 的日文字阶。 | 0 | 建议独立验证中文，缺对应规范记录。 |
| line-zh | 修复版 | #1 name | systems show、问题索引和排版指南 | 不能直接照用 LINE 的日文字阶。 | 0 | 通过。引用 v3.5，指出强制 400，复测字重、基线、焦点与复制。未声称已渲染。 |
