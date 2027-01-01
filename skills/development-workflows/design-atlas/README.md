# design-atlas

> 原名 `design-md`，0.3.0 起改名为 `design-atlas`。项目里生成的文件仍叫 `DESIGN.md`。旧的 `--skill design-md` 安装命令已失效，请改用下面的命令。

先说界面哪里不好用。例如「子菜单斜着移过去就关闭」「只查深色配色」「保留工作台原风格，修复混排截断」。沿[五类问题索引](references/problem-index.md)查动效、交互、组件、排版与布局、视觉效果，按需读对应指南。诊断、查找、审核、生成配色与预览都不改项目。报告给出依据、保留项、最小改法、回退与复测动作。

For product UI, start with the [problem index](references/problem-index.md). Diagnosis, lookup, audit, palette generation and preview are read-only. For an authorized build or restyle, follow the existing Design Contract (`DESIGN.md`) and optional 1+8 modules. Keep the current style unless a change is requested. See [offline commands](references/commands.md) for catalog selection, validation and backups. Exclude prose, slides, exact clones, video and backend work.

目录共 206 个可见条目：84 个受真实产品启发的品牌、71 个通用风格、50 个材质主题（来自 hallmark）、1 个业务场景。用 `list --all` 可查看含旧 `style:riso` 的全部 207 项，其中有 72 个通用风格。

本地打开[录音工作台](assets/reference/field-studio/workbench.html)或[复核对话](assets/reference/field-studio/conversation.html)，在 Simulation 里对比故障与修复，按 Reset 复位。保存、回复和复制仅在页面内模拟。见[组合复测与证据范围](reports/204.md)。

当前技能版本为 **1.0.0**。[1.0.0 验收记录](reports/205.md)列出与 0.22.0 的真实模型对照、离线回放、Windows 前台材质与交互实测和未覆盖的平台。[维护与回退](reports/creation-handoff.md)说明版本来源、资源清单和复核方法。

按任务查 [30 项离线设计规范](references/systems.md)。例如「客服后台保存失败怎么恢复，报表怎么选图？」用 `systems compare Garden Carbon` 对照 Zendesk 和 IBM 的公开依据与复测办法。查 `theme:garden` 仍走原目录。规范查询不会写入设计契约。见[查询与回放记录](reports/207.md)。

从[问题索引](references/problem-index.md)进入排版诊断。用[视觉字号](reports/213.md)、[中文断行](reports/214.md)、[密集层级](reports/215.md)和[字体加载](reports/216.md)的本地样例对照最小改动。保留原文、控件和项目字体。浏览器测量与预算边界分别核对。见[隔离安装验收](reports/217.md)和[双语模型对照](reports/217-models.md)。

按名称或现象查 [16 种视觉做法](references/effects.md)。例如 `effects search 偏色` 会返回材质与后处理两条线索。`effects show ai-lights` 说明边光的适用条件、反例和退路。[交付核对](reports/246.md)按标识列出起步清单、定制成品、实际后端和证据缺口。独立创作交付单独目录，普通页面审核只看嵌入容器和周围界面。改场景内部或接入产品需要相应授权。新选图标库优先 Kubai Icons，尊重用户指定和已有统一体系。

只检查产品页面时，对齐任务、状态和视口，按[同角色比较](reports/244.md)与[内容、层级和品牌判断](reports/245.md)核对 25 项。给出最影响任务的问题和应保留的部分。仅有截图时说明无法确认的交互。修复获准后，在相同条件下复测下一步和返回。

参照[图标选型与创作](references/effects/icons.md)核对平台、版本及许可。用 `effects scaffold kubai-icons --out 港湾` 或 `effects scaffold icon-set-generator --out 航标` 分别生成可编辑的原创 SVG 组。打开各自的 `index.html` 核对尺寸、选中和深浅底。[实测](reports/233.md)单列官方静态包用例。

用 `effects scaffold ai-lights --out 潮签` 创建[本地任务边光](references/effects/ai-lights.md)。打开 `index.html`，等 A 待接收后取消，重试 B，再补送 A。对照[实屏结果](reports/242.md)检查状态、焦点和无光操作。

滑杆松手后读数自己变、连点时指示块跳动、复制后按钮变宽，或只能长按才能完成，可直接查[六类动效做法](references/motion-patterns.md)。每类写明取值归谁、怎样取消、最小动效、退路和复测。灵感来自 [Dinggao](https://dinggao.design/library)，卡片与样例均为独立编写，未复制源码、提示词或规范正文。该库多数条目需付费，[许可分档](references/motion-patterns.md#source-and-licence)列出可用范围。见[样例回放与未验范围](reports/motion-patterns.md)。

## 适用场景

同一品牌的查阅页和预约页可以共用字形与色板，首屏顺序取决于读者要做什么。工作台比较时对齐记录，排障时让异常能回查到原对象。见[任务、输入和复测](reports/227.md)及[真实模型同题对照](reports/227-models.md)。

- 用品牌 HEX 生成浅深配色，在离线小样里比较，或只读检查现有界面与设计契约
- 列出、搜索或比较设计条目，按类别浏览
- 项目没有 `DESIGN.md`、用户也没点名风格时，按项目需求自动选择条目
- 按某个产品的设计语言做页面（Linear、Vercel、Stripe、Claude、Apple 等）
- 选一种通用风格或材质主题（极简、编辑排版、riso 双色印刷、报纸、终端、玻璃拟态等）
- 按业务场景做页面，例如 BI、经营分析或数据看板工作台
- 给项目创建、定制或更换 `DESIGN.md`，按已有 `DESIGN.md` 实施或改造页面
- 改已有页面或组件：保留当前外观并去掉模板感，或换成另一种设计语言，同时保留业务逻辑和必要信息
- [只读诊断界面模板味](references/anti-slop.md#read-only-diagnosis)。先核对事实和任务，再看结构与表现。指出最影响任务的一处和保留理由，也可以说明无需改动。仅有截图时标明仍需运行核实的部分。
- 在 GPUI 原生应用里按 `DESIGN.md` 实施界面：`signals` 报出 `gpui`（或对多层 Rust workspace 成员输出 `--root` 提示）时改走 `references/implementation-gpui.md`（Windows 目标按需加载 `references/gpui-windows.md`），支持不透明/双模 `semantic-ink`（如 `style:ink-paper`）、`style:airy-glass` 与 `gpui-kit` 单源主题，成品在原生窗口里验证

不适用的交付物包括纯色彩理论、幻灯片、纯文案、HTML 报告、忠实复刻、自定义造字、单一创意文字动效模板、通用三维建模、游戏、影视或音频、论文生图提示、统计绘图与后端任务。只借鉴点名的网格或字号仍可使用。

## 安装

从本仓库根目录运行以下命令之一，安装后开新会话。

```bash
just install-projects --skill design-atlas
python scripts/install_projects.py --project <目标项目> --skill design-atlas
```

或从 GitHub 安装：

```bash
npx skills add https://github.com/bahayonghang/my-ai-cli-toolkit --skill design-atlas
```

需要 Python 3.9+。anti-slop 检查脚本需要 Node 20+（零依赖）。

核对安装内容时，用实际加载的目录替换 `<skill-dir>`。运行 `python "<skill-dir>/scripts/design_catalog.py" effects list --format json`，逐项查看 `starter_available`。安装器只链接技能。作品使用的浏览器能力、本地库和许可另看各清单。版本号相同的两个检出可能有不同内容，比较时记录源提交。

起步清单标出项目许可，命令只复制声明的素材。对外交付完整起步源码时，按[源码交付说明](references/effect-starters.md#source-handoff)附上对应提交的仓库根 `LICENSE` 全文，另保留随附第三方资源的声明。

### 新会话怎样选择入口

只问原因也属于界面诊断，例如鼠标移到子菜单时误关、开关保存失败或取消后对话仍更新。先看要交付什么。给演示文稿换风格不调用 Atlas，排查演示编辑器里的菜单可以调用。

本地安装器在 `.agents/skills/` 和已有的 `.codex/skills/` 下用 `app-ui-interactions-not-slides/design-atlas/SKILL.md` 标明范围。即使 Codex 隐藏描述，也能在选技能前看到这段路径。技能名仍是 `design-atlas`。不需要项目 `AGENTS.md`，安装器也不会改全局配置。见[无项目指令的真模型复测](reports/205-models.md#无项目指令的安装复测)。

已有平铺链接原地复用，其他宿主的专用目录仍平铺。第三方 `npx skills add` 有自己的安装布局。只扫描一层目录的宿主请使用平铺安装。如果清单连路径也隐藏，模型仍可能漏选或误选。需要确定调用时可点名 `design-atlas`。[项目路由示例](references/project-routing.md) 供有常驻指令的团队选用。

## 示例请求

- 只查图片被鼠标扫过时的水波效果。什么时候应该保留原图？
- 单独画一幅可编辑的设备剖面 SVG，别改项目。见[部件表和剖面绘制](references/effects/anatomy.md)与[错接复核](reports/234.md)。
- 给带链接的版画加局部拖尾或图片水波。见[原图裁切与指针输入](references/effects/pointer.md)和[两份成品的 WebGL 2 回放](reports/240.md)。
- 只审核嵌入 3D 展厅的产品页，检查键盘能否离开画布。
- Fix the object floating above the floor in our 3D web scene. Preserve the rest of the page.

- 帮我给精酿啤酒厂做个官网（没有 DESIGN.md 时自动选主题，并给出两个备选）
- 我在做儿童编程夏令营报名页，推荐三个主题比较一下，我自己选
- 用 Linear 的风格给这个项目做一个定价页
- Build the homepage in the riso theme
- 做一个经营分析用的 BI 工作台，按场景规范生成 DESIGN.md
- Implement the landing page from our existing DESIGN.md
- audit ./site — 看看这个落地页有没有 AI 模板味，先别改代码
- 这个后台首页太像模板了，按品牌继续用 Inter，别动表单和业务逻辑
- 保留现有终端风格，精修状态反馈、中英混排和流式消息，别加玻璃或弹跳

## 只处理配色（0.22.0）

给出一个品牌原色就能生成一套浅深配色，不用先选目录风格。检查现有界面不需要种子色，也不要求项目有设计契约。

| 请求 | 做到哪一步 |
| --- | --- |
| “用 #0D9488 出一套浅深配色，别改项目。” | `palette --seed` 默认输出文字，列出原色、各角色最终值和调整理由。用 `--format json` 导出供复核的报告，或用 `--format css` 取变量。只输出到标准流。 |
| “Compare this export offline.” | 在本机打开 [配色校样](assets/palette-preview.html)，点“选择 JSON”。如需新报告，按页面示例在项目外新建 UTF-8（LF）文件，不覆盖已有文件。不要用 PowerShell `>` 重定向，5.1 版会写成 UTF-16LE。用键盘和鼠标对照两种模式的焦点、选择、悬停和按下状态。缺行显示未验证，重复字段或主填充改色缺少调整记录时请重新导出。 |
| “只查页面哪里看不清，别改。” | 按 [只读体检](references/color-audit.md) 走一次实际任务。按组件、状态和真实底色列证据、保留项和最小修复。用项目外的副本留证，比较原项目完整文件集与字节。只有浅色截图时，暗色和交互仍未验证。 |
| “Check the contract only.” | `validate --check-color-roles` 只测契约声明的组合，区分失败、未验证和不适用。没有契约就说明缺口，不生成文件，也不推断页面效果。 |
| “把核实过的配色用到这个项目，保留切换器。” | 仅明确授权后按 [实施指南](references/implementation.md#apply-a-seed-palette-to-a-project) 操作。写入前与原色重新导出的完整 JSON 比对，缺项、伪造或不一致就停止。保留可还原副本，先改契约并校验，再同步原有变量、查漂移、看实际界面。失败时报出停在哪一步及如何还原。 |

例如，`#0D9488` 上的白字只有 `3.7443:1`，黑字有 `5.6086:1`。按钮保留原底色并改用黑字。用作正文强调色时，浅色改为 `#00736A`，暗色改为 `#41B3A7`。亮黄 `#FFDA00` 也可留作按钮底色。警告需独立的状态色和图标或明示文字。按钮靠轮廓才能辨认时，量实际边界与相邻底色，不强求有字按钮的填充色与页面达到 3:1。

**怎样读报告。** 浅色在 `colors` / `contrast`，深色在 `dark.colors` / `dark.contrast`。每种模式有 30 个角色、39 个必检对和 3 个只报告的装饰对。用最终 sRGB 值按 WCAG 2.2 复算，按未取整的比值判断。[文字对比度](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html)通常至少 4.5:1，有大字证据才降至 3:1。必要控件边界和焦点按[非文字对比度](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html)至少 3:1。按[颜色使用](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html)检查选中、风险和数据是否还有形状或文字线索。

**契约、漂移与实景分开查。** 例如将浅色角色写入 `colors`，暗色同名键加 `-dark`。只声明 `brand` 时没有可测必检对，显式角色检查给一条 `WARN`（退出 0），`--strict` 升为 `ERROR`（退出 1）。已有同因未验证诊断时不重复提醒。关闭开关沿用原校验。需要比对 CSS 变量时再加 `--check-drift`。两种检查都看不到完整级联，须在运行中的页面分别试系统偏好和手选覆盖，查看条纹行、半透明叠层和真实焦点。小样不能替代这一步。

`--seed` 只接受带井号的六位 HEX，不能与条目 ID、`--palette` 或 `--prompt` 同用。错误输入退出 2。对比度门禁失败退出 1，CSS 标准输出为空。先检查退出码，再把成功结果写入目标，避免重定向提前清空文件。目录 `apply` 不接收种子。普通页面、只调间距或保留品牌时不启动生成器，也不因“暗色”安装依赖或增设开关。

## 按现有风格精修

0.6.0 增加按需加载的 `references/craft-polish.md`：为反馈、浮层、中英混排、动态数字和流式内容先记录适用条件、已有 token/组件、状态与打断、键盘/触屏、reduced-motion、回退和运行检查。按钮触感、菜单安全区、拖拽反馈及表面层次只在实际问题需要时选用；保留现有组件 API、业务行为和依赖，不默认给 flat/terminal 增加玻璃或弹跳。

Preserve the existing design and component system, select only applicable polish mechanisms, and verify their states, interruption, access and fallbacks. These are implementation decisions, not new anti-slop gates or a verified aesthetic improvement. Runtime checks, model runs and human comparisons need their own evidence.

## 命令

已有产品接入视觉作品前，按[四种授权与撤销](references/effects/integration.md)核对写入范围。查看[夜航灯实测](reports/243.md)，复查三模块引用、无增强入口、加载失败和原生窗口边界。

保留原有五个模块，另可选 `effects`、`shaders`、`scenes`。只获准补充已有契约时，按需用 `init --root "<项目>" --add-modules effects,shaders,scenes`。先检查备份和新增文件，再按[模块格式](references/design-modules.md#visual-contract-v1)填写记录。执行 `validate --root "<项目>" --check-visual-modules --strict` 核对引用和降级约定。实屏、性能和素材许可另验。

调试山景与金属字见[着色器](references/effects/shaders.md)。要判断灯座偏色，先在同一机位分别关闭[材质和后处理](reports/238.md)，再检查[滚动前进与返回](reports/239.md)。这三项使用本地 three@0.177.0。缺库时保留静态图和可读章节，不自动安装。

从仓库根目录可用 `python skills/development-workflows/design-atlas/scripts/design_catalog.py effects --help` 查看查询与创作示例。安装后用[实际加载路径](references/commands.md)。要在已有父目录创建独立作品，用 `effects scaffold algorithmic-art --out "作品 01"`。生成后打开 `index.html`，调节参数并导出 SVG。起步文件与成品分别验收，见[起步约定](references/effects.md#start-a-work)和[离线重放](reports/230.md)。

用 `effects scaffold canvas-design --out "海报 01"` 创建[可编辑海报](references/effects/canvas-design.md)。在 `index.html` 改画幅和展讯，导出后独立重开 PNG。见[成品与网页嵌入复测](reports/235.md)。

制作[网页动标](references/effects/pixel2motion.md)可用 `effects scaffold pixel2motion --out "回羽"`。网页和静态稿共用一份 SVG，见[中断、归位与位图描摹复测](reports/236.md)。

用 `effects scaffold holo --out "会员证"` 或 `effects scaffold ambient-section-particles --out "夏季特展"` 分别创建[夜蛾标本馆的两张交互图版](references/effects/noctua.md)。打开各自的 `index.html`，关闭箔光或流萤，切到检票台核对相同权益，见[实屏对照](reports/241.md)。

```bash
python skills/development-workflows/design-atlas/scripts/design_catalog.py list
python skills/development-workflows/design-atlas/scripts/design_catalog.py list --kind theme
python skills/development-workflows/design-atlas/scripts/design_catalog.py search 极简
python skills/development-workflows/design-atlas/scripts/design_catalog.py show theme:riso
python skills/development-workflows/design-atlas/scripts/design_catalog.py signals --root .
python skills/development-workflows/design-atlas/scripts/design_catalog.py route --prompt "给精酿啤酒厂做官网" --root .
python skills/development-workflows/design-atlas/scripts/design_catalog.py apply theme:hedgerow --root .
python -X utf8 skills/development-workflows/design-atlas/scripts/design_catalog.py palette --seed "#0D9488"
python -X utf8 skills/development-workflows/design-atlas/scripts/design_catalog.py palette --seed "#FFDA00" --format json
python -X utf8 skills/development-workflows/design-atlas/scripts/design_catalog.py palette --seed "#0D9488" --format css
python -X utf8 skills/development-workflows/design-atlas/scripts/design_catalog.py validate --root . --check-color-roles --format json
python -X utf8 skills/development-workflows/design-atlas/scripts/design_catalog.py validate --root . --check-visual-modules --format json
python -X utf8 skills/development-workflows/design-atlas/scripts/design_catalog.py validate --root . --check-color-roles --check-drift --strict --format json
python skills/development-workflows/design-atlas/scripts/design_catalog.py palette style:airy-glass --root .
python skills/development-workflows/design-atlas/scripts/design_catalog.py apply style:airy-glass --root . --palette sky
python skills/development-workflows/design-atlas/scripts/design_catalog.py apply style:ink-paper --root . --palette flexoki
python skills/development-workflows/design-atlas/scripts/design_catalog.py palette style:ink-paper --palette stone-brass --format css
python skills/development-workflows/design-atlas/scripts/design_catalog.py apply style:native-glass --root . --palette fluent-blue
python skills/development-workflows/design-atlas/scripts/design_catalog.py palette style:native-glass --palette terracotta --format css
python skills/development-workflows/design-atlas/scripts/design_catalog.py apply style:air-bloom --root . --palette glacier-mist
python skills/development-workflows/design-atlas/scripts/design_catalog.py palette style:air-bloom --palette wisteria-air --format css
python skills/development-workflows/design-atlas/scripts/design_catalog.py init --mode scratch --root . --modules routes,components,motion
python skills/development-workflows/design-atlas/scripts/design_catalog.py init --mode adapt --root . --source brand:linear.app
python skills/development-workflows/design-atlas/scripts/design_catalog.py init --mode capture --root .
python skills/development-workflows/design-atlas/scripts/design_catalog.py validate --root . --check-drift
python skills/development-workflows/design-atlas/scripts/design_catalog.py validate --root . --check-drift --strict --format json
node skills/development-workflows/design-atlas/scripts/slop_check.mjs ./src
```

- `apply` 写入 `<root>/DESIGN.md`（UTF-8、LF），并在 frontmatter 后加一行来源注释。根目录已有任何大小写形式的 `design.md` 时拒绝写入（退出码 3）；加 `--force` 会先把旧文件改名为 `design.md.bak-<时间戳>`。
- `init --mode scratch|adapt|capture` 先校验和渲染再写入。可选 1+8 伴生模块 `--modules routes,components,icons,motion,interaction,effects,shaders,scenes` 按顺序去重，在主文档以 `@design/<mod>.md` 挂载。`@design/components.md` 含 `## UI Layer Boundary`，`@design/motion.md` 含 `## Motion Inventory`。成功退出 0，非法输入退出 2，包括 `3d` 和 `--mode reproduce`。忠实复刻另走 image-to-ui-skill。目标已存在退出 3，只有显式 `--force` 才先备份并替换。
- 已有契约用 `init --root . --add-modules effects,shaders,scenes` 选取获准项目，保留既有内容与已挂载模块。撤销见[模块说明](references/design-modules.md)。
- `validate --check-visual-modules` 只读检查已挂载的视觉模块。`visual_modules` 单列范围、覆盖数量和可定位的诊断。空草案默认告警，加 `--strict` 后阻止通过。引用、格式、路径或正式记录退路缺失直接失败。见[错接与修复示例](references/design-modules.md#check-and-repair-a-visual-reference)。画面可读性、GPU 和素材授权另验。
- `validate` 纯标准库只读静态校验 `DESIGN.md`（支持 `stitch` / `theme` / `legacy` 三类格式，兼容全部 `206` 条可见 / `207` 条全量离线目录含 `style:riso` 及色盘渲染预设），除 3 条非阻塞排版告警（`typography-fixed-line-height`、`typography-scale-inversion`、`typography-body-floor`，按 Web `1rem = 16px` 静态换算、安全跳过 `clamp()`/`em`/`%` 并兼容正文裸写 `<bdi>`）外，0.21.0 新增 2 条默认非阻塞半透明/透明度告警：`translucent-contrast-below-aa`（将 `bg_alpha < 1.0` 背景分别叠纯白 `#FFFFFF` 与纯黑 `#000000` 计算最差未舍入 WCAG 2.1 对比度，在 `0.01` 网格倒扫给出严格安全后缀起点 `a*` 或非单调场景 `min_safe_alpha = null`）与 `ambiguous-hex-alpha`（拦截 `#RGBA`/`#RRGGBBAA` 跨端通道歧义并建议改用 `rgba(r, g, b, a)`），通过 `(fg_value, bg_value)` 成对目录/色盘基线豁免保持全部 `207` 条目录与 `style:air-bloom` 全部 10 套预设默认 `0 ERROR` 与新规则 `0 WARN`，可附加 `--check-drift`（复用只读 CSS token 扫描器比对亮/暗双模漂移）、`--strict`（将 `WARN` 升级为 `ERROR`）与 `--format json`。退出码 0 表示无 `ERROR`，1 表示存在 `ERROR`（或 `--strict` 升级的 `WARN`），2 表示缺少 `DESIGN.md` 或参数非法。
- `signals` 只读扫描项目元数据、框架与 CSS/字体/动效信号，严守 9 顶层键（带非空 `--prompt` 保留第 10 键 `prompt`）与 `route()` 打分零扰动；0.21.0 补齐严格 `nsh` 探测（根 `nsh.json` 须为合法 JSON 对象，否则记 `nsh.json skipped:` 不触发；`Cargo.toml` 匹配精确四包白名单 `nsh`/`nsh-core`/`nsh-base`/`nsh-longbridge` 且显式 `package` 字段优先、与 `GPUI_PATCH_PACKAGES` 不相交）。
- `palette <id>` 只读：打印某个项目会得到的色板、选择理由，以及浅色和深色两组的色值和对比度表（`--format json` 输出 JSON，深色组在 `dark` 字段里；`--format css` 输出可直接落入 token 层的 `:root`、系统暗色与 `[data-theme="dark"]` 变量块，`style:native-glass` 额外输出 OLED Pure Black 与 opaque-fallback 组，`style:air-bloom` 额外输出 `--bg-air-bloom` 柔雾径向网格配方与减透明不透明回退规则）。`--format css` 在任一对比度门禁失败时 **stdout 严格留空**、stderr 输出全部失败门禁并以退出码 1 结束，不要直接重定向到在用样式表。目前 `style:airy-glass`、`style:ink-paper`、`style:native-glass` 与 `style:air-bloom` 有色板拨盘；对无拨盘条目使用 `palette` / `--palette` / `apply --prompt`，或对 curated-only 的 `style:ink-paper` / `style:air-bloom` 传入 `--palette hue:<0-359>`，均以退出码 2 结束且不写文件。
- `route` 结果确定可复现：同一需求、同一项目得到同一结果；`--reroll 1` 换下一组。中英文需求都能路由；brand 条目只在点名或 `--include-brands` 时参与。
- `slop_check.mjs` 退出码 0 表示没有未处理的 FAIL/REFLEX，1 表示有，2 表示参数错误，或路径下没有脚本会读的文件（见「限制」）。豁免写在 `DESIGN.md` 的 `## Anti-slop Waivers` 章节；当 `DESIGN.md` 声明非空 `omitted` 或 `status: seed` / `draft` 时，脚本会输出非阻塞的 `NOTE`（`design-omitted` / `design-status`），不改变退出码 0/1/2。

## 组件版本与兼容范围

接手项目先看锁文件、实际包名、功能开关和宿主版本。再按 [组件清单](assets/upstream-versions.json) 的稳定 ID 查对应指南、上游来源与核查日期。普通设计命令离线工作。只有确认需要引入依赖或升级时才评估迁移，保留原锁文件和可回退版本。

本轮将 [Native Shell](references/implementation-nsh.md) 的源码参考更新到 0.11.1。下方发布记录中的 0.11.0 仍是当时的研究样本。GPUI 默认引擎、可选 Fast 和历史实跑组合分开记录。Web 动效按 [实际发布的 npm 包](references/motion-libraries.md) 核对。参见 [字段说明、读取示例与核查记录](reports/202.md)。

要查上游变化，将 `<skill-dir>` 替换为加载时给出的包目录，Windows 可用 `py -3`。只有 `--live` 会请求公开元数据。无参数等同 `--offline`，使用模拟响应。

```sh
python "<skill-dir>/scripts/check_upstreams.py" --offline
python "<skill-dir>/scripts/check_upstreams.py" --live
```

标准输出是一份 JSON，错误说明写入标准错误。退出码 0 表示完成查询，1 表示部分或全部失败，2 表示参数或输入配置无效。看 `candidate` 前先查 `status`，失败时只保留原核实值和日期。查新不改文件、不安装依赖。仓库的 **Design Atlas upstreams** 工作流在进入默认分支后可手动触发，计划每月 1 日 04:17 UTC 运行。详见[报告字段、任务摘要、重试和停用](reports/203.md)。

## 自动路由

新建页面先看项目契约、相邻页面和现有素材。[首屏推导](references/routing.md#first-screen)说明用户最先要辨认什么、能做什么、结果如何核对，再对比一种不同的阅读或操作顺序及其代价。缺少会改变方向的事实才追问。局部组件只看所在界面与状态。仅问建议、比较或诊断时不写文件。

实施时已有 `DESIGN.md` 就沿用，用户要求换风格时才替换。没有契约时，点名一个适用条目就查看并应用，单独的 BI 需求走 `scene:bi`。同时指定场景与风格时列出选项，等待选择。

其余未点名的请求按项目信号和原话自动选型。默认应用第一名并继续，匹配弱也说明依据和限制。Picks 给出选中理由、两个视觉备选和切换方法，与首屏的结构取舍分开。见[选型规则](references/routing.md#decision-rules)。

## 北欧风格

打开[离线参考页](assets/reference/scandinavian/index.html)，可以切换纸张明暗、查看套色版画和单张色版。界面保留纸本色，数据图例有色名和不同形状，图像保留原色。与 `style:minimal` 的通用留白、`style:spacious` 的宽间距、`theme:atelier` 的棉纸纹理及衬线标题相比，这个条目用同一无衬线字体和紧贴作品的记录形成层次。

- 分别搜索「北欧」「斯堪的纳维亚」「Nordic」或「Scandinavian」均可找到 `style:scandinavian`。
- 要求比较时先看候选，等你选定才写入。点名后用 `apply style:scandinavian --root .`；要求更简洁、去模板感或保留品牌时继续沿用现有外观。

## 轻盈毛玻璃的色板拨盘

`style:airy-glass`（轻盈毛玻璃）的配色不是固定的浅绿。材质规则（底场上有三个色斑；纸不模糊，靠白描边、顶部内高光和一条柔影；至少两张纸直接落在底场上；只有下方有内容滚过的浮层才模糊，每屏最多 6 个；减少透明度时纸和浮层改为不透明）和 WCAG 2.2 AA 对比度门禁不变，底场两端、三个色斑和两个语义色由项目决定。每套色板有浅色和深色两组，`apply` 总是同时写出两组。参考画面在 `assets/reference/airy-glass/index.html`，带浅色和深色：它跟随系统外观，也可以在页面上手动切换。`apply` 默认按 `auto` 选择：

1. 项目 CSS token 层有带彩度的 `primary` / `brand` / `accent`：色相离某套预设 20° 以内就用那套，否则按这个色相推导一整套颜色。灰色或近灰的 accent 不算，接近黑色的也不算（OKLCH 亮度低于 0.25，例如 shadcn 默认的 `--primary` `#0F172A`）；有多个这类变量时，按变量名顺序取第一个带彩度且不接近黑色的（例如 shadcn 的 `--accent` 是近白色时会跳过它，改用 `--primary`）。
2. 没有可用 accent：用 `--prompt` 里的用户原话和项目内容（README、package / pyproject / Cargo 的描述与关键词）匹配预设关键词。关键词只收行业和产品领域的词；任何项目的 README 都会出现的词（community、security、enterprise、cloud、社区、安全、企业）不在表里。
3. 都没有：回退到 `mint`，并在输出里写明是回退。

| 预设 | 字段两端 | input 色相 | 内容关键词示例 |
| --- | --- | --- | --- |
| `mint`（默认） | 薄荷 → 薰衣草 | 163° | 医疗、养老、环保、healthcare、climate |
| `sky` | 天蓝 → 鼠尾草绿 | 250° | 金融、支付、数据平台、fintech、banking |
| `apricot` | 杏色 → 青绿 | 55° | 餐饮、教育、亲子、food、education |
| `slate` | 石板蓝灰 → 雾紫 | 215° | 合规、审计、政务、compliance、insurance |

`--palette <预设名>` 或 `--palette hue:<0-359>` 覆盖自动选择。input 跟随项目主色，output 取拉开色相的对比色（至少相隔 90°），并避开错误红（340°–40°，跨过 0°）和警告琥珀（60°–100°）的色相带。每套预设和每个推导结果的浅色和深色两组都按最差背景过门禁：背景是两个场端，加上每个色斑按其透明度叠在每个场端上；文字在纸上和 `ink` 在底场上不低于 4.5:1，输入框、复选框、单选、开关的边界在纸上不低于 3:1。`muted` 在底场上只报告，能不能落由实测值决定。任何一组过不了门禁，色板都会被拒绝，不会把纸调得更实。写出的 `DESIGN.md` 带这套配色浅色和深色各一张实测对比度表，来源注释下一行记录色板和选择理由。换色板用 `apply --force --palette ...`，它会同时重写两组，不要手改 hex。正文和次要文字的颜色在每一组里固定，不随色板变化。

深色组和浅色组的角色相同，色相相同，明度反过来：底场和纸是深色，文字是浅色。纸和底场的明度仍然几乎相同，层次靠色斑、描边、高光和阴影。

- 深色的纸是 `#1C2530` 0.60，不是白色加透明度。减少透明度或系统高对比度时，纸和浮层改用这个颜色的 0.96；没有模糊能力时，浮层也改用它。
- 深色的 token 在 `DESIGN.md` 里以 `-dark` 结尾，规则和配方在 `## Dark Group` 一节，实测表在 `### Dark group contrast`。字体、圆角、间距、`material` 和动效两组共用。
- 深色的浮层比纸亮，对浅色文字来说是更差的表面。所以深色的门禁比浅色多 5 行：在最差的浮层上再量一遍正文、次要文字、两个语义色和控件边界。
- 深色的 input 和 output 是浅色调，可以直接当文字。input 填充上的字、勾和开关滑块用纸的颜色（`on-input-dark`），不用白色。
- 深色组过不了门禁时，错误信息里的行带 `dark ` 前缀，`apply` 不写文件。
- 没有高对比度专用色板。系统高对比度下只把纸和浮层改为不透明。

## 纸墨工作台与双模色系拨盘

0.9.0 新增第一方风格 `style:ink-paper`（纸墨工作台 · Ink & Paper）与双引擎色板拨盘的 `semantic-ink` 模型：不透明三层底面（`canvas` / `surface` / `surface-raised`）搭配 8 支低饱和语义印墨，亮/暗双模式共 146 项有门槛 WCAG 2.2 AA 对比度门禁（未舍入比值判定）全量通过，用于文档、知识库、阅读与克制工作台。离线参考样张见 [assets/reference/ink-paper/index.html](assets/reference/ink-paper/index.html)（零外链，内置 6 套色系 × 亮/暗切换器与 10 项 AI 默认色替换对照）。

| 预设 | 气质与来源 | 锚点色相 | 适用场景关键词示例 |
| --- | --- | --- | --- |
| `flexoki`（默认） | 暖纸印墨 · Flexoki（MIT，精确 95 色子集） | 44° | 知识库、双链笔记、长文阅读、notebook、obsidian |
| `stone-brass` | 静奢石材与哑光黄铜（一方原创 MIT） | 82° | 静奢、建筑、画廊、architecture、atelier |
| `rose-pine` | 松烟玫瑰 · Rosé Pine（MIT，AA 校准） | 355° | 松烟玫瑰、美学杂志、文学、editorial magazine、poetry |
| `everforest` | 森系苔绿 · Everforest（MIT，AA 校准） | 135° | 森系、苔绿、植物图鉴、botanical、forestry |
| `kanagawa` | 浮世绘墨青与和纸 · Kanagawa（MIT，AA 校准） | 262° | 浮世绘、和纸、茶道、ukiyo-e、washi |
| `nord-slate` | 冷调极地石板 · Nord Slate（Nord MIT，AA 校准） | 220° | 瑞士工程、极地石板、运维台、swiss engineering、arctic |

- `style:ink-paper` 为 curated-only：支持 `auto`（品牌色相在 20° 内吸附 → `--prompt`/项目关键词 → 回退 `flexoki`）与 6 套预设名；传入 `--palette hue:<0-359>` 以退出码 2 拒绝。
- 改稿换色可直接运行 `palette style:ink-paper --palette <preset> --format css` 导出标准 CSS 变量与 10 项 AI 味默认色替换注释（不改变页面原有布局和 Keep 清单）；完整切换设计语言则用 `apply style:ink-paper --force --palette <preset>`。

## GPUI 原生桌面与 Windows 专项

0.10.0 将 GPUI 指引扩展为两层按需加载文档（Web 与 Tauri 项目完全跳过）；0.11.0 在其上补入 Windows 11 系统 Mica 与 Fluent 中性层的一方实测（第二个 MIT `run` 锚点 `stock gpui-pre 0.3.15`：未打补丁的 `gpui-pre =0.3.15` + `gpui-kit` `v0.12.0` 线，release 构建，Windows 11 Build 26300 @ 125% DPI，2026-12-06），并纠正了 5 处旧建议：

- **主参考（`references/implementation-gpui.md`）**：解耦通用 GPUI 实现与 `style:airy-glass` 四层材质配方，同时覆盖不透明多表面工作台（包括 `style:ink-paper` 的 `semantic-ink` 双模 `palette --format json` 消费）与 `style:airy-glass`（完整保留 `devsweep#5` A–F 实测记录）；提供 `zed-industries/zed` `322cd509` 与 `longbridge/gpui-kit` `v0.12.0`（锚定 `gpui-pre =0.3.15`）双能力探针表，实证重构 `gpui-kit` 单源主题映射、根表面排版注入与 6 项高频运行时陷阱清单。
- **Windows 专项参考（`references/gpui-windows.md`）**：仅面向 Windows GPUI 目标按需加载，覆盖 `RtlGetVersion`（Build ≥ 22621）Mica 守卫与 `Opaque` 回退、`DWMWA_USE_IMMERSIVE_DARK_MODE` 主题同步、半透明窗口浮层禁投影、原生 `WindowControlArea` 与 Snap Layouts、显式 CJK `FontFallbacks`、文档化 Win32/WinRT 系统查询、非侵入式原生窗口验收协议（`HWND_BOTTOM` / `SWP_NOACTIVATE`、WGC/`PrintWindow`、125%/150% 分数 DPI、`UIAutomationClient`）以及 7 项上游 Windows GPUI 限制与补丁边界归因。
- **桌面玻璃态双轨决策门**：GPUI 桌面工作台请求毛玻璃、半透明或 Mica 时，默认走系统材质（`### System-backdrop Fluent/Mica surfaces`：`RootPlugin` 透明根、极浅中性层、`ControlStrongStroke` 控件边界 `>= 3:1`、4/6/8 px 圆角、卡片/菜单/提示零投影、图表画布不透明）；只有点名 `style:airy-glass` / 轻盈毛玻璃或 `DESIGN.md` 已是该条目时才走合成光斑场，并用一句话说明 4 项 GPUI 权衡。0.11.0 未新增目录条目，0.12.0 正式新增第一方条目 `style:native-glass` 后目录增至 205 条。
- **0.11.0 的 5 处纠偏**：① stock DirectWrite 只用 `FontWeight::NORMAL` / `SEMIBOLD`，禁用 `FontWeight::MEDIUM`（旧的「500 优于 600」只属于第三方 patched 引擎，保持 `未验证`），单字重 CJK 字族靠字号比 `>= 1.25`、`ink`/`muted` 或「2 px + 独占首行」分层；② `DWMWA_USE_IMMERSIVE_DARK_MODE` 在首帧前、外观回调、窗口激活、设置变更 4 个时机无条件写入，`set_background_appearance` 只在材质变化时调用；③ 运行期 `Mica -> Opaque` 必须 `RootPlugin` 实色根 + `Tokens::opaque()` 一起切（DWM 读回仍为 `2`，不代表失败）；④ 自定义标题栏不得 `.cached(...)`（`reuse_paint` 丢 `window_control_hitboxes`），共享 helper 里的 `Label::new` 必须补 `.id(...)`；⑤ Windows 原生验收改为双轨：轨 A 非激活 `HWND_BOTTOM` / `SWP_NOACTIVATE` 做实色与 `UIAutomationClient`，轨 B 前台激活 + 取证进程 `PER_MONITOR_AWARE_V2` + DWM 读回 + 标题栏像素多样性做 Mica 视觉，PresentMon 取 `max(v1, dxgi)` 上界。
- **Rust 工程门禁**：项目自有 `tests/style_guard.rs`（禁 `FontWeight::MEDIUM`、`.dropdown_menu(`、helper 外的 `Tooltip::new(`、散落的字号/字族/颜色字面量）、`{light, dark} × {Mica 参考底, opaque}` 双链对比度单测、release 构建 60 s 空闲呈现帧 `<= 1`。这些由项目 `cargo test` 运行，`slop_check.mjs` 不扫描 Rust。
- **Cargo workspace 与 vendored/patched 探测（`signals`）**：根 `Cargo.toml` 未直接声明 GPUI 时，对 `[workspace] members`（含通配路径与 `exclude`）与第一层子目录取并集并输出精确 `--root` 提示；检出 `gpui-kit` 时提示单源主题映射；检出根清单或成员向上回溯到的祖先 workspace `Cargo.toml` 中存在针对 `gpui*` 的 `[patch.*]` 或本地 `path =` 依赖时发出警示，提醒先执行 `cargo metadata` 探测实际解析源码（不读取 `.cargo/config.toml`）。

### 看不见 Mica，还是看不清文字？

先核对[当前窗口能否显示 Mica](references/gpui-windows.md#mica-diagnosis)。只有覆盖内容时才看不清，或菜单用错色、按一次 Esc 关了两层，查[面板与菜单的局部主题](references/sidebar-architecture.md#docked-and-overlay-themes)。混合项目按[实际构建目标](references/desktop-materials.md#material-decision)判断。见[七组只读咨询及复测](reports/256.md)。

直接打开[离线工作台](assets/reference/native-glass/index.html)，选「明暗交错」。生效材质为 Mica 或 Mica Alt 时，用 Tab 和方向键一次只调一项：

- 调高「底材显露度」，看标题区的根层遮色减弱。固定它，再调高「表面保护度」，看导航和正文背后的衬色增强。观察实际值，保护度为零仍保留可读下限。
- 同时开启应用和系统减透明，再逐个关闭。最后一项限制解除且底材可用时，原值才重新生效。「重置 Mica 调节」只恢复本组当前场景的默认值，刷新不保留调节。

[截图与对比度回放](reports/257.md)只验证浏览器模拟。页面不捕获屏幕，滑杆不控制 DWM 模糊半径。

## 原生玻璃工作台与跨平台桌面三栈（0.12.0）

0.12.0 新增第一方目录条目 `style:native-glass`（原生玻璃工作台 · Native Glass，使可见目录增至 205 条、含旧项 206 条）以及四份按需加载的跨平台桌面参考文档：

- **色板拨盘与 6 组 WCAG 2.2 AA 门禁**：内置 17 个规范角色，提供 6 套精选色系（`fluent-blue` 默认、`terracotta`、`emerald`、`violet`、`rose`、`graphite`）与任意 `hue:<0-359>` 动态推导；同步生成 Light、Dark、OLED Pure Black（`#000000`，`alpha == 1.0`）以及 3 组不透明回退色值（全部 `alpha == 1.0`），并支持 fail-closed `--format css` 导出。离线交互参考页见 [assets/reference/native-glass/index.html](assets/reference/native-glass/index.html)（零外链，含 Light / Dark / OLED 切换、6 套预设色板、5 级材质层级与 Opaque 回退切换、双栏设置页、HyperGlass 五参数滑块及 Optical Lens / Liquid Control 演示）。
- **桌面壳层与双栏设置页规范（`references/desktop-shell-settings.md`）**：沉淀三层中性透光洗色、`3 px` 左侧连体选中胶囊、232 px 导航轨 + 980 px 详情区双栏设置页、展开卡与实时过滤语法以及紧凑密度回退。
- **跨平台毛玻璃分层矩阵与完整 HyperGlass 总纲（`references/desktop-materials.md`）**：按宿主 OS 诚实分层（Win11 `>= 22621` Mica/Mica Alt/Acrylic、Win10 `< 22621` 分层降级与弹窗强制不透明、macOS 26+ `NSGlassEffectView` vs macOS 13–15 `NSVisualEffectView` 无录屏权限提示、Linux 强制不透明），并定义 opt-in **HyperGlass** 五参数面板（`hg_frost` / `hg_tint` / `hg_refraction` / `hg_saturation` / `hg_surface`，默认 `52 / 50 / 67 / 62 / 50`）、**Optical Lens** 与 **Liquid Control**，坚守外挂合成、不 fork 上游 GPUI 原则。
- **Tauri/WebView 与 macOS Swift/AppKit 双栈扩展**：`signals` 新增 `tauri`（含 `src-tauri` 根目录例外）与 `swift-appkit` 确定性探测，并按需路由至 `references/implementation-tauri.md`（Tauri 原生窗口材质同时保留 Web CSS/Tailwind token 层，跳过 `implementation-gpui.md`）与 `references/implementation-macos.md`（Swift/AppKit/SwiftUI 原生材质与外观同步）。
- **来源致谢与证据分级**：Windows 外挂 DComp / 双栏设置页观察参考 `rustyfiles`（MIT，所有来自 patched `gpui-pre` 的运行期观察严格标 `未验证`）；跨平台实时玻璃光学参数命名参考 [tomacco/amazing-glass](https://github.com/tomacco/amazing-glass)（MIT）。Win10 实机、macOS 26 / 13–15、Tauri 与实机 HyperGlass 管线在本仓均标 `未验证`。

## 设计契约脚手架、静态校验与 1+5 模块化体系（0.13.0）

以下记录 0.13.0 的历史行为。当前版本开发树的 [1+8 模块](references/design-modules.md)支持 `effects`、`shaders` 与 `scenes`。`3d`、`@scenes/*` 和 `--mode reproduce` 仍不接受。

0.13.0 在保留 205 条离线目录与 `theme:*` 材质不变性的前提下，为项目级 `DESIGN.md` 补齐“创建/采集 → 静态校验与漂移检查 → Spec-First 同步 → 演进闭环”能力，并新增总纲参考 `references/design-modules.md`：

- **三条创建与采集脚手架（`init`）与 1+5 伴生模块**：`design_catalog.py init --mode scratch|adapt|capture` 分别支持从零起草（`status: seed`）、按参考适配器迁移（`status: seed` + `Adaptation Boundary`）及从已有 CSS/Tailwind 项目采集（`status: draft` + `<!-- captured from existing UI: ... -->` + 去重与硬上限防 raw style dump）；可选通过 `--modules routes,components,icons,motion,interaction` 生成 `design/<mod>.md` 伴生模块存根并在 `DESIGN.md` 以 `@design/<mod>.md` 挂载。严格防火墙：拒绝 `--mode reproduce`（忠实复刻分流至 `image-to-ui-skill`）以及 `3d` / `scenes` 等 3D 场景模块（退出码 2，不写文件）。
- **纯标准库静态校验与漂移检查（`validate`）**：`design_catalog.py validate` 支持 `--check-drift`（复用只读 CSS token 扫描器校验亮/暗色、圆角、间距、字体漂移）、`--strict`（将 `WARN` 升级为 `ERROR` 供交付门禁使用）与 `--format json`；完整兼容全部 205 条离线目录（含上游既有散文拼写降级为 `WARN`），覆盖 YAML 语法、悬空 `{group.token}` 引用、Markdown 代码块/行内代码与 HTML 注释掩码（避免误报）、`@design/*.md` 绝对路径/路径穿越 `..`/越界软链拒绝、未锚定主观形容词与未舍入 WCAG 2.x 对比度校验。
- **`slop_check.mjs` 非阻塞契约提示（`NOTE`）**：当项目 `DESIGN.md` 声明非空 `omitted` 列表或 `status` 仍处于 `seed` / `draft` 时，`slop_check.mjs` 输出 `design-omitted` / `design-status` 两条非阻塞 `NOTE`，保持原有 Floor / House / Reflex 归属与退出码 `0` / `1` / `2` 不变。
- **统一治理与 Spec-First 同步**：沉淀统一 5 级冲突取舍顺序（信息准确与操作可达 > 无障碍可读性 > 空间层级与零溢出 > 品牌视觉特征 > 局部微动效）、`mode: adapt` 迁移边界（`Keep / Replace / Never Copy`，保留 / 替换 / 禁止照搬）、`status` 生命周期（`seed -> draft -> verified`）、Spec-First 纪律（先改 `DESIGN.md` 与 `@design/<mod>.md` 再同步代码并跑 `validate --check-drift`）、4 层验收顺序与文末 3 行 Agent 速查卡。

## 4px 全局间距体系、格式塔层级与微调前间距分诊（0.14.0）

0.14.0 在保持 205 条离线目录、`theme:*` 材质不变性与现有 CLI 退出码契约不变的前提下，沉淀单源按需参考 `references/spacing-gestalt.md`，并打通“静态间距校验 → 脚手架骨架 → 微调前间距分诊 → 判断门禁 `DA9`”闭环：

- **4px 间距标尺与双层语义 token（`references/spacing-gestalt.md`）**：统一以 `4px` 倍数（`0`/`4px`–`64px`，允许 `0`、`1px` 细线、`2px` 光学微调例外）作为原始层，分离 5 档语义间距角色（`tight` / `related` / `inset` / `group` / `section`）；明确 **Gestalt Spacing Hierarchy**（`intra-group < sibling-group < section` 与嵌套不变量 `inner-gap <= container-padding < outer-gap`），并为 50 条 hallmark `theme:*` 材质提供项目 token 层默认 4px `--space-*` 回退表（绝不修改 `assets/catalog/themes/` 源文件）。
- **微调前 4 步间距分诊（Spacing-First Triage）**：在改稿或界面“感觉怪异/拥挤/边框堆砌”时，要求先于阴影、配色与 `references/craft-polish.md` 微调执行 4 步排查（4px token 对齐 → 接近律层级比 → 嵌套不变量与 `DA4` 同心圆角 → 剥离多余分组边框）。
- **无破坏 `validate` 间距校验与 `init` 格式塔骨架**：`design_catalog.py validate` 新增 `spacing-off-grid`（校验 `px`/`rem` 数值 token，豁免 `0`/`1px`/`2px`、非数值元数据如 `sourceScale` 以及上游目录声明标尺如 `brand:apple` `17px`）与 `spacing-hierarchy-inversion`（检测标尺或语义层级倒挂），默认 `WARN`（退出码 `0`）、`--strict` 升格 `ERROR`（退出码 `1`），205 条离线目录全量保持 0 `ERROR`。`init --mode scratch|adapt` 输出 4px 间距骨架（保留 `md: 16px`）与 `## Layout` 格式塔映射表；`init --mode capture` 如实采集项目非 4px CSS 变量并在 `notes`/`omitted` 记录 `spacing-grid:` 提醒，确保 `validate --check-drift` 零误报。
- **格式塔间距判断门禁 `DA9`**：在 `references/anti-slop.md` 与 `scripts/slop_check.mjs`（仅登记 `TIERS`/`CLASSES`，不新增机械 CSS `margin`/`padding`/`gap` 报错检测器）注册 `Reflex` 级判断门禁 `DA9`（类 `J`，将一方判断项扩展至 `DA1`–`DA9`），接纳合法手动豁免，保持 `DA4`（同心圆角/图标对齐）与 Gate `3`/`4`/`9` 既有归属及 `slop_check.mjs` 退出码不变。

## GPUI v0.3.0 与 GPUI Kit v1.0.0 源码基线、ADR-0005 边界与信号探测（0.15.0）

0.15.0 采用路径 A（源码级基线升级），在保持 205 条离线目录、`SKILL.md` `description` 字节预算（`<= 1024` 字符）与既有 CLI 契约不变的前提下，将 GPUI 体系全面对齐至官方独立拆仓 **`zed-industries/gpui v0.3.0`**（commit `531fd5df`）与 **`longbridge/gpui-kit v1.0.0`**，并严守历史实测锚点不漂白红线：

- **上游拆仓路径与 `signals` 拆分 crate 探测**：`references/implementation-gpui.md`、`references/gpui-windows.md` 与 `references/desktop-materials.md` 的 `cargo metadata` / `grep` 探针与源码链接全部迁移至 `zed-industries/gpui/blob/v0.3.0/`（含拆分后的 `gpui_platform_windows` 与 `gpui_renderer_d3d11`）及 `longbridge/gpui-kit/blob/v1.0.0/`；`scripts/design_catalog.py` 新增只用于 vendored/patched 探测的 `GPUI_PATCH_PACKAGES`（覆盖 `gpui_platform`、`gpui_platform_windows`、`gpui_platform_macos`、`gpui_platform_linux`、`gpui_platform_apple`、`gpui_platform_web`、`gpui_renderer_d3d11`、`gpui_renderer_metal`、`gpui_renderer_wgpu`、`gpui-fast-platform`、`gpui-fast-web`、`gpui-pre-macros`），确保根清单或 workspace 祖先覆写子 crate 时准确触发 `cargo metadata` 警示，且不污染非 GPUI 项目的 `frameworks`，严守 `TAURI_CARGO_PACKAGES` 隔离边界。
- **`gpui-kit v1.0.0` 关键 UI 与验证契约更新**：默认后端切回官方 `gpui = "=0.3.0"` / `gpui_platform = "=0.3.0"`（保留 `gpui-pre` 兼容 feature、`gpui-fast 0.1.23` 与 `gpui-pre-macros = "=0.3.16"`）；补充异步 `open_window`（返回 `Task` 且 builder 需 `'static`，丢弃即取消开窗）、`Colorize::mix`（`Hsla::mix` 四通道统一按 `other` 加权，与 `mix_oklab` 区分）、`IconName` `#[non_exhaustive]` 与 `gpui-kit-assets` `bundled` feature、13 种内置语言、`longbridge/gpui-kit#3598` 已于 `2026-11-27` `closed as not planned`，以及 `gpui_kit::driver`（`driver` feature + `debug_assertions` + `GPUI_KIT_DRIVER`，离屏截图仅支持 macOS Metal / Linux WGPU，Windows 不支持，仍须走 Track A / Track B 双轨原生验收）。
- **外挂 DirectComposition `topmost = false` 冲突正式裁决（`ADR-0005`）**：一手源码核验显示 `zed-industries/gpui@v0.3.0` `gpui_renderer_d3d11/src/directx_renderer.rs:1085` 已将 `CreateTargetForHwnd(hwnd, true)`（`322cd509`）改为 `CreateTargetForHwnd(hwnd, false)`，同 `HWND` 绑定第二个 `topmost = false` 目标会产生槽位冲突（`DCOMPOSITION_ERROR_WINDOW_ALREADY_COMPOSED`）。`docs/adr/0005-gpui-030-directcomposition-and-source-baseline.md` 正式修订 `ADR-0002`：维持 **System Backdrop** 默认地位与禁 fork GPUI 红线，要求先经 `cargo metadata` 探测并在无法无 fork 安全挂接时 fail-closed 自动回退至 `MicaBackdrop` 或 `Opaque`。同步精准修订 `gpui-windows.md` §5 第 6 行（`events.rs:1386` 重入早退分支已调用 `ValidateRect`、`platform.rs:489–508` 已增 `is_window_presentable`，`L511` 仍每 VSync `RedrawWindow`）。
- **路径 A 诚实证据基线**：`devsweep#5`（`322cd509` debug）与 `stock gpui-pre 0.3.15`（`v0.12.0` release）保留为历史 `**run**` 锚点并明示在 `gpui v0.3.0` / `gpui-kit v1.0.0` 上 `未验证`；所有 `v0.3.0` / `v1.0.0` 源码核验均标注 `**source**` 与 `Last verified: 2026-12-16`。

## B 端信息层级、表面分层与焦点预算判断门禁（0.16.0）

0.16.0 遵守 `ADR-0006` 三条硬边界（205 条离线目录含 `scene:bi` 字节不变、不新增目录条目、不在 `validate` 新增圆角规则、不在 `slop_check.mjs` 新增机械扫描），沉淀单源按需参考 `references/information-hierarchy.md` 并注册两条 `Reflex` 判断门禁：

- **单源按需参考（`references/information-hierarchy.md`）**：系统化 **Surface Tier**（`canvas` → `card` → `inset` 最多三级，相邻 OKLCH 明度差 `2%–5%`，默认无描边无阴影，发丝线仅用于行分隔与键值分隔，明确 `inset` 无描边/阴影/独立标题操作因而不触发 Gate `4`，并在 **Gestalt Spacing Hierarchy** 间距优先之后启用）、圆角梯度（`frame > card > inset > control`，同心公式仍归 `DA4`）、**Focal Budget**（每视图最多 `1` 个饱和/渐变焦点表面、主操作色与风险色分离、密集视图默认项降饱和）、**Metric Context**（标签 + 尺寸放大 `>= 2.5x` 且字重 `<= 500` 的 `tabular-nums` 数值 + 口径/周期 + 对比基准 + 一句解释，缺数据联动 `46a` 放标记槽位绝不编造）、**Explanation Chain**（基线/目标 → 分项 → 结果 + 结论句）、三种行模板（次级文字仍满足 Gate `40` `4.5:1`）、图表“参照弱、当前实”（指针衔接 `scene:bi`）、按页面类型的可选模式，以及 **Never Copy** 展示稿反例清单。6 份既有参考以一两行轻量指针接入，不向根入口复制长规范。
- **判断门禁 `DA10` 与 `DA11`（`Reflex` / `J`）**：在 `references/anti-slop.md` 门禁表与判断清单注册 `DA10`（**Focal Budget**）与 `DA11`（**Metric Context**），同步登记到 `scripts/slop_check.mjs` 的 `TIERS`/`CLASSES` 且零机械检测函数，支持 `DESIGN.md` 手动 Reflex waiver（`tests/fixtures/slop/da10-da11-waiver/` 锁定 `DA10`/`DA11` 可豁免且 Floor `46a` 拒绝豁免），保持 `DA1`–`DA9`、Gate `2a`/`3`/`4`/`29`/`40`/`46a`/`F4` 归属与 `slop_check.mjs` 退出码 `0`/`1`/`2` 零回归。
- **诚实证据边界（`missing evidence`）**：确定性契约测试、waiver 夹具与 `evals.json` schema 校验仅证明链接可达、规则不变量与注册表一致；真实大模型端到端对比输出与人工审美盲测尚未执行，继续标为 `missing evidence`。

## 工作台侧边栏架构、毛玻璃侧栏适配与 DA12 判断门禁（0.17.0）

0.17.0 遵守 `ADR-0008` 四条硬边界（离线目录公开可见 `205` 条 / 索引全量 `206` 条含被取代的 `style:riso`、全部条目与一方覆盖文件字节不变且零新增目录条目；`DA12` 仅为 `Reflex` / `J` 判断门禁且零机械扫描，保持 `IMPLEMENTED` 为 `33`、`slop_check.mjs` 退出码 `0`/`1`/`2` 与 `validate` 规则零回归；按单设计师泛化门槛隔离展示癖好并严守 Gate `64`/`67` 非冲突），沉淀单源按需参考 `references/sidebar-architecture.md` 并注册判断门禁 `DA12`：

- **单源按需参考（`references/sidebar-architecture.md`）**：系统化四段式 **Workbench Sidebar Anatomy**（固定顶部身份与可选 `0` 或 `1` 个域定制主锚点、精简 `3–6` 项单层主导航、独立垂直滚动 `overflow-y: auto; min-height: 0` 上下文工作区配统一左侧对齐轨/折叠箭头/`1px` 树线、底部锚定 Footer 与 `0` 或 `1` 张真实状态 **Ballast Widget**）、稀疏侧栏零编造提质法则（联动 `46a`）、**Badge-Count Decoupling**（存量总数无底色右对齐 `tabular-nums` vs 未读/告警填充胶囊及跨区算术闭合）、三类毛玻璃侧栏体制（原生 **System Backdrop** `style:native-glass` 通高贴边栏与双栏设置页 `232px` / `<= 760px` 共存；浮岛几何与 macOS 26+ `NSGlassEffectView` / opt-in **HyperGlass** 能力分离；Web **Synthesized Glass** `style:airy-glass` 不模糊 `.sheet` 与通用 CSS `backdrop-filter` **Translucent Rail Wash** `0.76–0.84` / `0.76–0.86` 底线）、五大透光失效修复（`<= 2` 半透明层、原生 `3px` 左胶囊叠加 **Optical Lens** / Web 无彩色洗色加 `inset 0 1px 0`、最差背景 `>= 4.5:1` / 树线 `>= 0.20–0.28` alpha / `control-edge >= 3.0:1`、微图与品牌标 `0.85–1.0` 保护托板、统一分级降级链对齐 `desktop-materials.md` 与 `ADR-0005`）、领域可选模式与 **Never Copy** 反例（含 `10–11px` 全大写宽字距等宽分组头撞车 Gate `64`/`67`）。8 份既有参考以 1–2 行轻量指针接入，不向根入口复制长正文。
- **判断门禁 `DA12`（`Reflex` / `J`）**：在 `references/anti-slop.md` 门禁表与判断清单注册 `DA12`（侧边栏结构与透光轨可读性），同步登记到 `scripts/slop_check.mjs` 的 `TIERS`/`CLASSES` 且零机械检测函数，更新 `references/review-prompt.md` 第 9 条近距核查；`tests/fixtures/slop/da12-waiver/` 锁定 `DA12` 手动 Reflex 豁免通过且 Floor `40` 与 `46a` 精确产生 2 条拒绝 `NOTE`，保持 `DA1`–`DA11` 与全部既有门禁归属零回归。
- **clean-room 归因、先例摘要与诚实证据边界（`missing evidence`）**：观察材料来自 `@LawrenceW_Zen`（含真实桌面客户端 `Selun`）及 `@dobroslav_dev` 10 套垂直工具 Sidebar 概念展示图，仅作洁净室观察材料，零复制图像/文案/代码，原作者保留全部版权，并按单设计师泛化门槛降级展示癖好；`qiaomu-meta` 先例取舍（2026-12-20 只读核验，`rating evidence unavailable`）记录了 `github/awesome-copilot@macos-golden-gate-design`、`dembrandt/dembrandt-skills@app-shell`、`MengTo/Skills@glass-dark-ui`、`fengshao1227/ccg-workflow@liquid-glass` 的取舍及 `thedaviddias/ux-patterns-for-developers@sidebar`（`NOASSERTION`）的直接舍弃。静态契约测试、夹具验证与 `evals.json` schema 校验仅证明链接可达、规则不变量与注册表一致；真实模型端到端生成对比与人工审美盲测尚未执行，继续标为 `missing evidence`。

## Web 开源动效组件库优先选型、安装后清洗、GPUI 动效基线与 DA13 门禁（0.18.0）

0.18.0 遵守 `ADR-0010` 四条硬边界（离线目录公开可见 `205` 条 / 索引全量 `206` 条含被取代的 `style:riso`、全部条目与一方覆盖文件相对基线字节不变且零新增目录条目；`design_catalog.py signals` 仅经既有 `notes` 通道报告只读 Web 动效生态提示，保持 `collect_signals()` 与无 `--prompt` CLI 的 9 顶层键、非空 `--prompt` 第 10 键 `prompt` 及 `route()` 打分零扰动；`DA13` 仅为 `Reflex` / `J` 判断门禁且零机械检测器，保持 `IMPLEMENTED` 为 `33` 与退出码 `0` / `1` / `2` 不变，且 `DA13` 豁免绝不覆盖 Tier 3 许可红线、`ADR-0005` 禁 fork、Track B 空闲帧预算与 Floor 门禁；GPUI 仅对齐官方 `v0.3.0` / `v1.0.0` 一手源码并全标 `source` / 运行期 `未验证`）：

- **单源按需参考（`references/motion-libraries.md`）**：系统化双轨 Web 依赖策略（新建 React / Next.js / Vite + Tailwind / shadcn 页面或新独立路由走 Build 路径按页面模式与频率优先选用策展库；Restyle 现有页面默认零新增依赖，优先 CSS / `@starting-style` / WAAPI / View Transitions 或复用项目已安装匹配动效栈，仅经用户显式批准才新增依赖；纯 HTML/Vue/Svelte/Astro 回退原生能力）、三层 **Motion Library Tier** 许可 × 场景矩阵（**Tier 1** 纯 MIT：`Motion Primitives`、`Cult UI` 免费层、`Libraries.dev` 9 个 UI npm 包；**Tier 2** 终产免费非纯 OSI 且禁二次打包重分发为竞品库：`Animate UI`、`React Bits`、`Aceternity UI` 免费层；**Tier 3** 显式排除：`Libraries.dev` 3 个非商用端侧 ML 模型 `magnetic` / `voice-position` / `mood-recognition` 与各站付费 Pro / Studio 区块）、四档 **Motion Frequency Gate**（`100+/day` 瞬时零动效、`tens/day` 极克制微反馈、`occasional` 标准过渡、`rare/AI-waiting` 表现级单焦点动效）、安装前防覆盖与 6 步 **Post-Install Token Sanitation**（剥离硬编码色值与 Tailwind 默认色板回绑 `DESIGN.md` 对齐 Gate `48`/`74`、清除重复 `dark:` 硬覆盖、并列强制 CSS/Tailwind Floor Gate `27` 回退与 JS 根级 `MotionConfig reducedMotion="user"` / `matchMedia` `DA13` 守卫并附独立反例、消除 `transition-all`/宽高定位 `10a` 与 `margin`/`padding` `10b` 及未授权弹跳 `12`、保 `:focus-visible` `15` 与装饰 `<canvas>`/`<svg>` `aria-hidden="true"` `33`、清除未声明 `2a`/`2b`/`29`/`11` 炫技特效）、**Cross-Stack Motion Translation** 总览与 **Never Copy** 反例。5 份既有 Web 参考（含 `restyle.md` §§5–6）已接入轻量指针并同步双轨依赖口径。
- **`signals` 无破坏只读 Web 动效生态探测**：`scripts/design_catalog.py` 仅在检出 `components.json` 或 `package.json`（`dependencies` / `devDependencies`）声明 `motion`、`framer-motion`、`gsap`、`@radix-ui/*`、`@base-ui/*`、`@base-ui-components/*` 时，于 `notes` 输出单条指向 `references/motion-libraries.md` 的只读提示；未检出项目 `notes` 零变化，`route()` 排名零扰动。
- **GPUI `v0.3.0` / `gpui-kit v1.0.0` 动效源码基线与跨栈转译**：在 `references/implementation-gpui.md` 既有 11 节结构内补齐上游 `zed-industries/gpui v0.3.0` 解析弹簧（`spring.rs`、`SpringConfig`、`step`/`step_ramp`、`AnimationExt::with_spring`、`with_animations`、`with_max_fps`、`canvas()`）与 `longbridge/gpui-kit v1.0.0` 动效子系统（`gpui_base::motion` `Presence`/`MotionReveal`/`Sequence`/`Stagger`/`Keyframes`/`MotionTransform`/`Interpolate`、跨平台自动 `gpui_base::reduce_motion`、`MotionTokens`、`Shimmer`/`Skeleton`/`Spinner`），全部附 `2026-12-22` dated `source` 源码锚点与运行期 `未验证` 标注，建立 Web↔GPUI 双向转译映射、不可直搬红线（WebGL/Three.js、SVG `feColorMatrix` Gooey、元素级 `backdrop-filter`、3D CSS 透视）与独立硬约束（Track B `<= 1` idle frame / `60s`、`ADR-0005` 禁 fork）。
- **判断门禁 `DA13`（`Reflex` / `J`）与分栈复核**：在 `references/anti-slop.md`（门禁表与判断清单）和 `scripts/slop_check.mjs`（`TIERS`/`CLASSES` 零机械检测器）注册 `DA13`，明确手动豁免仅限可裁量动效选择且绝不覆盖 Tier 3 许可红线、`ADR-0005`、Track B 空闲帧预算与 Floor 门禁；`references/review-prompt.md` 保持原题号并在第 9 问按 Web 与 Native/GPUI 分栈复核（缺根级配置/频率/Track B 证据记 `unverified`）；`tests/fixtures/slop/da13-waiver/` 锁定 `DA13` 豁免接受与 Floor `27`/`48` 精确 2 条 `waiver-rejected` `NOTE`。
- **clean-room 归因、先例摘要与诚实证据边界（`missing evidence`）**：线索源自 `@jackluos3lpo` 原推（2026-12-21），零复制推文原文或第三方组件源码；`qiaomu-meta` 先例核验（2026-12-22 只读，`rating evidence unavailable`）吸收了 `emilkowalski/skills@find-animation-opportunities` & `animation-performance`（MIT）、`TryGhost/Ghost@shade-shadcn-install`（MIT）与 `pbakaus/impeccable`（Apache-2.0），舍弃了 `freshtechbro/claudedesignskills@animated-component-libraries`（MIT，大百科式炫技堆砌）与 `philotheephilix/reactbits.dev-skill@react-bits`（`NOASSERTION`）。确定性契约测试、`signals` 单测、waiver 夹具与 `evals.json` schema 校验不构成真实大模型端到端渲染对比、人工交互体感盲测或 GPUI `v0.3.0`/`v1.0.0` 实机动效帧数实测，相关结论保持 `missing evidence` / `未验证`。

## 柔雾渐变与十组双模配色拨盘（0.19.0）

0.19.0 遵循 `ADR-0011` 正式新增第一方目录条目 `style:air-bloom`（柔雾渐变 · Air Bloom，使可见目录增至 206 条、含旧 `style:riso` 全部 207 条，通用风格 71 条可见 / 72 条全量）以及第四套色板拨盘引擎 `air-bloom`（curated-only，10 套亮/暗双模柔雾渐变预设），完整保留全部既有 205 条离线目录条目、`slop_check.mjs` 33 个机械门禁与退出码 `0` / `1` / `2` 零回归：

- **双层可读性隔离（Atmospheric Bloom Layer × Protective Sheet Floor）**：每套预设在亮色模式原样保留三支柔雾核心停点（`bloom-start` / `bloom-mid` / `bloom-core`）叠于 `#FFFFFF` 画布，并在暗色模式配齐同色相深邃微光停点（`#0D1117` 底场）；针对高彩度雾核（如 `glacier-mist` `#4E8BFF`、`lagoon-breeze` `#3B92E8`）引入 `0.78` 半透保护托板（减透明或高对比度下自动切换不透明 `surface-solid`），亮/暗双模共 34 项有门槛 WCAG 2.2 AA 对比度门禁全量通过，同时透明报告直压原雾核的 `ink-bloom-worst` 比值。离线交互参考样张见 [assets/reference/air-bloom/index.html](assets/reference/air-bloom/index.html)（零外链，内置 10 套预设 × Light/Dark × 半透/不透明切换器）。
- **零改动兼容 Gate `2a` 与 `DA10` 焦点预算**：`style:air-bloom` 在 frontmatter `colors:` 中精确声明画布与三支雾色停点并在 `Overview` 声明渐变材质，`slop_check.mjs` 既有 `DECLARED['2a']` 谓词自动对含紫粉停点的 `wisteria-air` / `rose-quartz` 放行，同时继续拦截未在 `DESIGN.md` 声明的模板紫蓝渐变；大气柔雾层占据单视图唯一色彩焦点（`DA10`）。
- **10 套精选柔雾渐变预设（curated-only，`--palette hue:<0-359>` 以退出码 2 拒绝；跨风格换色支持 `palette style:air-bloom --palette <preset> --format css` fail-closed 导出）**：

| 预设 | 名称 | 锚点 | 亮色三停点（`start` / `mid` / `core`） | 主强调（Light / Dark） | 适用关键词示例 |
| --- | --- | ---: | --- | --- | --- |
| `glacier-mist`（默认） | 冰川薄雾 · Glacier Mist | 240° | `#A2EFE8` / `#70C4FA` / `#4E8BFF` | `#2D6FBE` / `#73B1FF` | glacier, weather, 冰川, 薄雾 |
| `peach-cloud` | 朝霞蜜桃 · Peach Cloud | 30° | `#FFABAB` / `#FE9E8E` / `#FB9D6A` | `#B14937` / `#F58D79` | peach, lifestyle, 蜜桃, 朝霞 |
| `sakura-silk` | 樱雾丝绸 · Sakura Silk | 357° | `#FFD8E2` / `#FAA6C4` / `#E97EA6` | `#AB4670` / `#EF89AF` | sakura, cosmetics, 樱花, 柔粉 |
| `citrus-sun` | 柑橘暖阳 · Citrus Sun | 67° | `#FFE89B` / `#FFBA70` / `#FA845E` | `#A85514` / `#EE955C` | citrus, summer, 柑橘, 暖阳 |
| `wisteria-air` | 紫藤轻岚 · Wisteria Air | 300° | `#F7C2E4` / `#C6A8FC` / `#87A8FF` | `#6C5EBA` / `#AAA0FB` | wisteria, meditation, 紫藤, 雾紫 |
| `matcha-dew` | 抹茶晨露 · Matcha Dew | 152° | `#E3F4A0` / `#96E0AA` / `#4FC098` | `#008359` / `#5DC597` | matcha, tea house, 抹茶, 晨露 |
| `coral-dawn` | 珊瑚破晓 · Coral Dawn | 12° | `#B2DAFF` / `#FFB0BA` / `#FC9272` | `#B24745` / `#F58B85` | coral, travel, 珊瑚, 破晓 |
| `honey-champagne` | 蜜糖香槟 · Honey Champagne | 50° | `#F8E6C6` / `#EBC194` / `#D69470` | `#96603E` / `#DA9F7C` | champagne, fragrance, 香槟, 暖金 |
| `lagoon-breeze` | 泻湖微风 · Lagoon Breeze | 200° | `#C0F4DC` / `#68D4DA` / `#3B92E8` | `#007A9B` / `#33BEEB` | lagoon, coastal, 泻湖, 海沫 |
| `rose-quartz` | 玫瑰石英 · Rose Quartz | 325° | `#E6CCFA` / `#F8AEBA` / `#EE7F76` | `#A14E78` / `#E78DB9` | quartz, skincare, 玫瑰, 石英 |

- **clean-room 归因、先例摘要与诚实证据边界（`missing evidence`）**：10 组三停点色值灵感观察自 `@guanmo_ai` 公开分享（2026-12-23，推文 `2135919388473913687`，无显式开源许可），仅采用不可版权化的十六进制色标停点（`adoption: color-stops-only`），零复制原卡图像、水印标识或英文宣传文案，所有中文名、中性 slug（`peach-cloud`）、暗色停点、语义强调色、CSS 配方与交互样张均为本仓一方 MIT 原创。`qiaomu-meta` 先例核验（2026-12-24 只读，`rating evidence unavailable`）吸收了 `pbakaus/impeccable@colorize`（Apache-2.0）、`jakubkrehel/skills@better-colors`（MIT）、`mengto/skills@mesh-gradient-dark-blue-clean`（MIT，仅借鉴大气壳层分层，舍弃单暗色与 WebGL 强依赖）与 `dembrandt/dembrandt-skills@algorithmic-color-palette`（MIT），舍弃了 `meodai/skill.color-expert`（CC-BY-4.0 百科膨胀）与 `jezweb/claude-skills@color-palette`（HSL 标尺）。自动化单测与 `slop_check.mjs` 不代表真实大模型生成对比、人工审美盲测或非 Web 原生栈渲染验证，相关结论保持 `missing evidence` / `未验证`。

## 模数排版系统、中英混排防孤字、非阻塞校验与 DA14 门禁（0.20.0）

0.20.0 遵守 `ADR-0012` 五条硬边界（离线目录公开可见 `206` 条 / 索引全量 `207` 条含被取代的 `style:riso`、全部条目与一方覆盖文件相对 `0.19.0` 基线字节不变且零新增目录条目；显式排除自定义造字管线 `make-font` 与单一创意文字动效模板 `kinetic-typography`；`design_catalog.py signals` 仅经隔离有界只读探测与既有 `notes` 通道提示 Web 字体生态，严守共享 CSS 扫描器预算、9/10 顶层键与 `route()` 打分零扰动；`design_catalog.py validate` 新增 3 条排版告警均为默认非阻塞 `WARN` 且在全部 `207` 条目录上保持 `0 ERROR` 与新规则 `0 WARN`；`DA14` 仅为 `Reflex` / `J` 判断门禁且零机械检测器，保持 `IMPLEMENTED` 为 `33` 与退出码 `0` / `1` / `2` 不变）：

- **单源按需排版参考（`references/typography-system.md`）与 Restyle 诊断排序**：沉淀 **Measured-vs-Preferred Typography** 与 Audit ≠ Redesign 边界、按界面密度分档的 **Modular Type Scale**（数据工作台 `1.067–1.125`、常规产品 `1.200`、编辑/营销 `1.250–1.333`、展示 `1.414`）、单视图 `<= 4` 级与 `H1–H3` 新建默认建议（审计保留 `DA3`）、**Fluid Convergence Guard**（仅顶层标题使用含 `rem` 项的 `clamp()`、相邻小阶固定尺寸防中间视口收敛）、Measure × Leading × Size 联动（正文与折行 `>= 3` 行说明 `>= 1.4` 留足 WCAG 1.4.12 `1.5` 覆盖余量，标题 `1.1–1.25` 守 `55a` `>= 1.0`）、现代 CSS 卫生（`< 18px` 禁 `100–300` 细字重、高层 CSS 属性优先于 raw tag、窄范围 `font-synthesis-*`、`text-box`、iOS `16px` 输入防缩放双方案、`from-font` 下划线、根级平滑与禁全域 `user-select: none`）、衔接核心“减列优先”与 Keep 清单的槽位三步修法及 `DA2` 标识符/解释语截断隔离、CJK 中英混排 **Orphan-Unit Binding**（「蓝牙耳机 Pro X2 限时 299 元」`390px` → `320px` 防孤字「元」、全角 `28–40` 字与 `1.6–1.8` 行高、`<bdi>`/`lang`/`dir`、禁全局 `word-break: keep-all`/手写空格/硬 `<br>`）、单页首次加载实际传输字体总预算 `<= 200 KB`（`1 KB = 1024 B`，`> 200 KB` 违规）与商业字体 Web 许可/零描摹红线、跨门禁冲突桥接（Gate `19` 仅数字范围 en-dash、Gate `54` 与 Gate `67` 三个独立触发条件与 `DECLARED['67']` 声明格式、Windows GPUI DirectWrite `400`/`600` 双字重且 `DA11` 标题指标守 `NORMAL (400)`）、信号驱动 10 维按需审计路由与 4 条防误报铁律。5 份既有参考接入轻量指针，Restyle 诊断流确立「间距 → 信息层级 → 侧边栏 → 排版系统 → 局部精修」顺序。
- **`validate` 3 条非阻塞排版规则、`<bdi>` 兼容与跨栈字体对齐**：`design_catalog.py validate`（内部 `design_doc.validate_design_file()`）新增 `typography-fixed-line-height`、`typography-scale-inversion` 与 `typography-body-floor`（`< 14px`，Web `1rem = 16px` 静态换算，安全跳过 `clamp()`/`calc()`/`em`/`%`/`vw` 与纯字体族映射，支持 `{group.key}` 解析与既有目录基线逐 token 豁免——覆盖全部 `207` 条上游与一方目录条目含 `style:riso` 默认 `0 ERROR` 且新规则 `0 WARN`，`--strict` 升为 `ERROR`），并将 `bdi` 补入 `HTML_TAGS` 消除裸写 `<bdi>` 占位符误报。同步对齐 GPUI、Windows GPUI（DirectWrite 双字重禁用 `500`、`DA11` 标题指标守 `NORMAL (400)`、`SEMIBOLD (600)` 仅限无更严上限文本、Locale `FontFallbacks`、`FontFeatures` `tnum`、`set_rem_size`）、Tauri（透明 WebView 对比度与 ClearType/灰度权衡）与 macOS Swift/AppKit（动态字体与光学尺寸），所有跨栈未实跑条目均标 `source` / `未验证`。
- **`signals` 隔离只读 Web 字体生态探测**：`scripts/design_catalog.py` 通过独立有界只读探测器扫描 `package.json`（`@fontsource/*`、`@fontsource-variable/*`、`@tailwindcss/typography`）、已扫 CSS 去注释 `@font-face` 及独立 24 文件 / 128 KB 预算的 Web 模板（`.html`/`.htm`/`.jsx`/`.tsx`/`.vue`/`.svelte`/`.astro`）去注释后的 `next/font` 与外链字库（Google Fonts、Adobe Typekit、Bunny Fonts、Fontshare），仅经既有 `notes` 通道提示 `references/typography-system.md`，零扰动共享 CSS 扫描器、`collect_signals` 9/10 顶层键与 `route()` 打分。
- **判断门禁 `DA14`（`Reflex` / `J`）、收窄复核提示与 `da14-waiver` 夹具**：在 `references/anti-slop.md` 与 `scripts/slop_check.mjs`（`TIERS`/`CLASSES` 零机械检测器，`IMPLEMENTED` 保持 `33`）注册 `DA14`，锁定 21 项既有门禁所有权（含 `DA3`/`DA11`/`55a`/`67`）与硬边界不可豁免（商业字体许可/洁净室、Windows GPUI 双字重、`DA11` `400` 及全部 Floor 门禁绝不可借 `DA14` 豁免或契约声明放行）；同步收窄 `references/review-prompt.md` 开头放行规则、保留精确题号 `1..10` 与原生 `11`、补齐按需 `320px`/中间视口/字体加载输入项与独立可选 `Unverified:` 记录行并同步原生第 7、9 问；配套 `tests/fixtures/slop/da14-waiver/` 锁定 `DA14` 豁免接受与 Floor `48`/`55a` 拒绝。
- **clean-room 归因、先例台账与诚实证据边界（`missing evidence`）**：线索源自 `@ianneo_ai` 原推（`2136024654666207449`）、TopInspo Typography 6 项 MIT 先例及 `@rch0618` 中文防孤字测试题，全程洁净室编写，零复制外部文本、源码或字体文件；`qiaomu-meta` 双目录先例核验（2026-12-24 只读，`rating evidence unavailable`）分列了 `jakubkrehel/skills@better-typography`（MIT，`2c72762`）、`wondelai/skills@web-typography`（MIT，`c85fda4`）、`mblode/agent-skills@typography-audit`（MIT，`62166b6`）、`dembrandt/dembrandt-skills@modular-scale-typography`（MIT，`28a409a`）的采纳/舍弃项，以及划入范围外的 `arla6ka/design.how@make-font` 与 `arla6ka/design.how@kinetic-typography`（MIT，`1ce5304`，已与无关同名仓 `iart-ai/kinetic-typography-skills` 去重隔离）。自动化契约测试、`validate`/`signals` 单测、waiver 夹具与 `evals.json` schema 校验不构成真实大模型排版渲染对比、人工阅读体感盲测、真机 iOS 缩放实测、真浏览器 `390px` → `320px` 渲染回归或 GPUI 实机字体采集，相关结论保持 `missing evidence` / `未验证`。

## NSH v0.11.0 适配、半透明最差 Alpha 对比度校验、GPUI v1.1/Tauri v0.9 刷新、跨引擎治理与 DA15 门禁（0.21.0）

0.21.0 遵守 `ADR-0013` 六条硬边界（保留全部 22 份既有参考路径与 `206` 可见 / `207` 全量离线目录相对 `0.19.0`/`0.20.0` 字节不变；根 `DESIGN.md` YAML frontmatter 维持轻量向后兼容，将 **UI Layer Boundary** 与 **Motion Inventory** 分别沉入 `@design/components.md` 与 `@design/motion.md` 可选伴生存根；`validate` 新增两条默认非阻塞告警并实施 `(fg_value, bg_value)` 成对基线豁免保持全部 `207` 条目录与色盘预设零新告警；`signals` 新增严格 `nsh` 只读探测并严守 9/10 顶层键与 `route()` 零扰动；`DA15` 仅为 `Reflex` / `J` 判断门禁且 `slop_check.mjs` 保持 `IMPLEMENTED = 33` 与退出码 `0`/`1`/`2` 不变；保持 Linux 跨栈 `Opaque` (`Solid`) 基线不变并将 `window-vibrancy v0.9.0` Wayland `ext-background-effect-v1` 仅记为上游 Tauri 宿主可选扩展说明）：

- **领域基线、跨引擎治理与 Native Shell（`longbridge/nsh v0.11.0`）第四原生栈适配**：在 `GLOSSARY.md` 新增 **UI Layer Boundary**、**Translucent Contrast Floor**、**Motion Inventory**、**Context Economy** 四项纯领域术语并立项 `ADR-0013`；在既有核心、模块化契约、桌面壳层与动效参考轻量融入窄接口封装（无样式行为归基座、视觉封装归应用 `src/ui/`）、桌面反 Web 惯性（命令按钮箭头光标、外链手型、`overscroll-behavior: none`、`Escape` 逐层归还焦点、子菜单侧向级联、单一 SVG 图标族禁 `▾`/`✕`、**Accent-Masked Hierarchy Check**、**No Double Padding**、禁透明 `backdrop_blur` 伪造元素模糊）、**Context Economy** 双语精简文案（去「管理/Management」「模块/Module」「操作/Operation」与泛化「确定/OK」）及跨 UI Skill 冲突裁决优先级；新建单源按需 `references/implementation-nsh.md`（Apache-2.0 `source`，运行态 `未验证`）覆盖 TSX/`nshm`/纯 Rust 三模式、单次执行信号隔离（禁解构 TSX `props`）、`<Text>` 包裹、`nsh/base` → `src/ui/`、`window.backdrop`/`glassEffect` 八端分层与 Android 13+ ~128 采样预算、`.style_when` 禁 `PointerEvents::None`、`nsh check/build/test/run` 及纯原生 NSH vs Web 产物 `slop_check.mjs` 分流；在 `design_catalog.py signals` 落地合法 JSON 对象 `nsh.json` 与精确四包白名单 `NSH_CARGO_PACKAGES` 探测。
- **半透明最差 Alpha WCAG 2.1 校验、`#RGBA`/`#RRGGBBAA` 告警与伴生存根升级**：`design_doc.validate_design_file()` 新增 `translucent-contrast-below-aa`（`bg_alpha < 1.0` 分别叠加 `#FFFFFF` / `#000000` 计算最差未舍入比值，在 `0.01` 网格倒扫给出严格安全后缀起点 `a*`，对非单调半透明前景如 `rgba(255, 255, 255, 0.459)` 叠 `rgba(0, 0, 51, a)` 返回 `min_safe_alpha = null` 与内部可行带提示）与 `ambiguous-hex-alpha`（拦截 `#RGBA`/`#RRGGBBAA` 建议改写 `rgba(r, g, b, a)`），对 `207` 目录及 `style:air-bloom` 10 套预设实施 `(fg_value, bg_value)` 成对豁免且单改前景/背景或伪造 provenance 即失效；`init --mode scratch --modules components,motion` 升级 `@design/components.md`（`## UI Layer Boundary`）与 `@design/motion.md`（`## Motion Inventory`）。
- **上游基线刷新：`gpui-kit v1.1.0` 与 `window-vibrancy v0.9.0` + 通用 Tauri `WKWebView` 避坑**：刷新 `implementation-gpui.md` 与 `gpui-windows.md` 至 `longbridge/gpui-kit v1.1.0`（`gpui = "=0.3.0"`、`gpui-fast = "0.1.24"`、Table/List/Tree 多选、`TabBar` 拖拽与底部 Dock、全标签组件 `accessibility_id`、14 语种含 `ko`、IME 失焦提交；严守 `ADR-0005` 与 `gpui_kit::driver` 非 Windows 边界）；刷新 `implementation-tauri.md` 与 `desktop-materials.md` 至 `tauri-apps/window-vibrancy v0.9.0`（`LiquidGlassOptions`、`clipsToBounds`、`.interactive(true)` 仅 macOS 27.0+、`DwmSetWindowAttribute` 错误传播、Windows 暗色显式刷新，并将 Wayland `ext-background-effect-v1` 记为上游 Tauri 宿主可选扩展而不改变 Linux `Opaque` 基线）；将 `implementation-tauri.md` 的 `WKWebView`/`WebView2` 宿主避坑（MIT 归因 `joeseesun/qiaomu-macos-dev`）放宽为**全部 Tauri 应用实现前加载**（原生背板仍按需）。
- **判断门禁 `DA15`（`Reflex` / `J`）、四栈复核分流与 `da15-waiver`**：在 `references/anti-slop.md` 与 `scripts/slop_check.mjs`（`TIERS`/`CLASSES` 零机械检测器，`IMPLEMENTED = 33`）注册 `DA15`，覆盖封装越权、桌面反 Web 惯性、精简文案与遮蔽强调色/禁多层折射模糊嵌套（精确豁免普通 alpha **Surface Wash**、`DA12` 托板与 `implementation-tauri.md` §5 限定浮层，绝不覆盖 Floor/许可/`ADR-0005`/GPUI 禁局部模糊/Track B）；升级 `references/review-prompt.md` 原生窗口变体第 7、9 问为 GPUI / Tauri（保留 WebView 检查 + 宿主核查）/ Swift/AppKit / NSH 四栈显式分流，收紧 `DA13`/`DA14`/`DA15` 清单切片边界并配套 `tests/fixtures/slop/da15-waiver/`。
- **`qiaomu-meta` 6 先例双目录证据台账（2026-12-24 只读核验；`skills.sh` 与 `SkillsMP` 均记 `rating evidence unavailable`）**：
  - `longbridge/nsh`（`v0.11.0`，GitHub ★5,538；`skills.sh`: `@nsh` 828 / `@nsh-design-guides` 794 installs；根 `LICENSE-APACHE` 为 Apache-2.0，API 报 `NOASSERTION`）：吸收跨引擎 **UI Layer Boundary**、桌面反 Web 惯性、遮蔽强调色自检、**Motion Inventory**、**Context Economy** 与 `v0.11.0` 单栈隔离适配；舍弃将单次执行信号/局部 `glassEffect` 泛化到 React/GPUI，零复制上游 `skills/` 原文。
  - `longbridge/gpui-kit`（`v1.1.0`，GitHub ★23,855；`skills.sh`: `@gpui-kit` 2.8K / `@gpui-kit-design-guides` 2.5K installs；根 `LICENSE-APACHE` Apache-2.0 + `website/` `LICENSE-DOCS.md` CC BY 4.0，API 报 `NOASSERTION`）：刷新 `v1.1.0` 源码基线；舍弃复制 `skills/` 文本或将 `gpui_kit::driver` 误作 Windows 截图方案。
  - `longbridge/nsh-longbridge`（`v0.1.0`，GitHub ★20；`skills.sh`: 28 installs；Apache-2.0）：借鉴单源阈值一致性测试意识；舍弃绑定 NSH 专属 MCP 校验运行时。
  - `joeseesun/qiaomu-macos-dev`（`v1.1.1`，GitHub ★17；MIT）：吸收 Tauri `WKWebView` `confirm/alert/prompt` 静默失效与高频重渲染点击失效避坑项；舍弃签名公证与 DMG 发布流水线。
  - `sthbryan/design-atlas`（`v4.5.2`，GitHub ★2；`skills.sh`: `@design-atlas` 9 / `@design-atlas-ui` 9 installs；`CC-BY-SA-4.0`）：仅借鉴多 UI Skill 并存时的跨技能优先级清晰化理念；严禁复制其任何文本、表格或六轴模板规则。
  - `ShintoKosei/nsh-miuix`（`v0.2.1`，GitHub ★31；`NOASSERTION` + 字体资产限制）：彻底拒绝复制代码、主题与字体；仅自主撰述“禁透明 `backdrop_blur` 蒙层伪造元素模糊”的通用光学原则。
  - 辅助生态锚点：`tauri-apps/window-vibrancy`（`v0.9.0`，GitHub ★1,048，Apache-2.0）与 `zed-industries/gpui`（`v0.3.0`）。
- **三层诚实证据边界区分**：① **可机械验证的确定性证据**：纯标准库半透明最差 Alpha WCAG 2.1 与 `0.01` 网格安全后缀（含非单调反例）、`#RGBA`/`#RRGGBBAA` 校验、`207` 目录及 `style:air-bloom` 10 套预设成对豁免、`nsh` 严格只读信号探测、`DA15` 注册表与 `da15-waiver` 夹具、206/207 目录字节不变、全仓改动追踪文件编码卫生与机械防开盒/禁入字体资产扫描；② **源码审阅级零复制证据**：对上游 `skills/`、`CC-BY-SA-4.0` 与 `NOASSERTION` 来源的零复制原创性判定归属源码审阅证据，不以自动化正则测试冒充替代；③ **`missing evidence` / `未验证` 实机与模型边界**：NSH `v0.11.0` 八端真机渲染、`gpui-kit v1.1.0` 与 `window-vibrancy v0.9.0`（含 macOS 26/27 `LiquidGlassOptions` 与 Wayland `ext-background-effect-v1`）实机表现、真实大模型端到端对比与人工盲审均保持 `未验证` / `missing evidence`。

## 配色方法与证据（0.22.0）

2026-12-25 的[先例调研](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/183)从[Ian 的原推](https://x.com/ianneo_ai/status/2136355859944931469)、[作者回复](https://x.com/ianneo_ai/status/2136355866337247600)和[Topinspo 的 Color 清单](https://www.topinspo.design/skills?category=Color)回到固定提交。七项来自五个仓库，同仓条目不算独立佐证。以下是源码审阅（source），未执行候选代码。借鉴方法，不移入第三方脚本、文案、字库或演示素材。

| 先例与许可 | 采用或调整 | 舍弃的做法与原因 |
| --- | --- | --- |
| [better-colors](https://github.com/jakubkrehel/skills/blob/2c72762dbc0c87b787ee4ec3e8c9de2579e57c5a/skills/better-colors/palette-generation.md#L5-L24) · MIT | 保留品牌原值，按用途区分功能色、边线与装饰。 | 不按色差合并，今天同值的图例与按钮在另一模式下可能不同。 |
| [color-palette](https://github.com/jezweb/claude-skills/blob/1260fa7439b36b18dbf16648ccc7fb44783f6c23/plugins/design-assets/skills/color-palette/SKILL.md#L118-L188) · MIT | 浅深模式都给按钮配独立字色。 | 不固定 HSL 档位。[速查表](https://github.com/jezweb/claude-skills/blob/1260fa7439b36b18dbf16648ccc7fb44783f6c23/plugins/design-assets/skills/color-palette/SKILL.md#L230-L249)里的对比度须对[实际 CSS](https://github.com/jezweb/claude-skills/blob/1260fa7439b36b18dbf16648ccc7fb44783f6c23/plugins/design-assets/skills/color-palette/assets/tailwind-colors.css#L21-L107)重算。 |
| [color-expert](https://github.com/meodai/skill.color-expert/blob/5bf7c7704d56bccc6aeea38c36bcf449abe56a6c/SKILL.md#L14-L23) · 原创文字 [CC BY 4.0，第三方材料另计](https://github.com/meodai/skill.color-expert/blob/5bf7c7704d56bccc6aeea38c36bcf449abe56a6c/THIRD_PARTY_NOTICES.md#L8-L38) | 分开处理色域映射、量化和最终对比度，记录调整原因。 | 不引入来源不清的算法，不上传色值，不拿 APCA 当 WCAG AA 判据。 |
| [algorithmic-color-palette](https://github.com/dembrandt/dembrandt-skills/blob/12b0e09ee5241a00ad42bc3b51e9235985b4b191/skills/algorithmic-color-palette/SKILL.md#L54-L145) · MIT | 中性色用低彩度，状态底与字色分开，品牌红与危险操作分工。 | 固定减亮度会把极暗按钮的悬停与按下压成同一种黑。 |
| [tailwind-theme-builder](https://github.com/jezweb/claude-skills/blob/1260fa7439b36b18dbf16648ccc7fb44783f6c23/plugins/frontend/skills/tailwind-theme-builder/assets/index.css#L15-L124) · MIT | 沿用项目变量，按[官方 Tailwind 变量引用](https://tailwindcss.com/docs/theme#referencing-other-variables)、[模式选择器](https://tailwindcss.com/docs/dark-mode)与 [shadcn 前景配对](https://ui.shadcn.com/docs/theming#token-convention)复核。 | 不套蓝色示例，不删配置。组件的 `accent` 可能只是悬停底。 |
| [color-mode-and-theme](https://github.com/dembrandt/dembrandt-skills/blob/12b0e09ee5241a00ad42bc3b51e9235985b4b191/skills/color-mode-and-theme/SKILL.md#L47-L154) · MIT | 分别确定支持的模式、默认值和切换方式，暗面靠亮度分层。 | 不反相，不强加切换器，不覆盖 OLED 纯黑或不透明回退。 |
| 对照：[theme-factory](https://github.com/anthropics/skills/blob/719bc4d770751e89b8937629f83a2f87bcdef070/skills/theme-factory/SKILL.md#L19-L41) · Apache-2.0 | 用相同数据和实际控件比较两种模式，再决定是否应用。 | 不引入主题包，也不让自动选色每次停下来等选择。 |

在 skills.sh 与 SkillsMP 分别查 `brand color palette`、`color contrast dark mode`、`semantic color tokens`，按仓库与技能去重得 234 个候选族。前者的安装量（[better-colors 55K](https://skills.sh/jakubkrehel/skills/better-colors)、[color-palette 3.9K](https://skills.sh/jezweb/claude-skills/color-palette)、[algorithmic-color-palette 1.4K](https://skills.sh/dembrandt/dembrandt-skills/algorithmic-color-palette)）与后者的仓库星数（[SkillsMP 的 theme-factory 条目](https://skillsmp.com/creators/anthropics/skills/skills-theme-factory)为 211434）口径不同，未命中不等于零，均不能推断质量（rating evidence unavailable）。Dembrandt 提交时间晚于采样日，仅以哈希定位。

本版让生成、契约检查与小样使用同一份角色证据。运行记录（run）只覆盖实际输入、浏览器和状态。`evals/evals.json` 的 137–160 是中英文请求对，161–166 检查边界；`just evals-check` 只验结构。模型评测须列模型、语言、实际操作和输出，不能用手选命令代替。未实跑的模型、原生设备与人工盲评均为 `missing evidence`。是否更美观、是否减少返工仍是假设。

## Anti-AI-slop

规则见 `references/anti-slop.md`，沿用 hallmark 的 gate 编号，分四级：

- **Floor**：可访问性、正确性、诚实性（焦点可见、reduced-motion、无横向滚动、对比度、不编造数据等），不可豁免。
- **House**：最常见的 AI 模板痕迹（eyebrow 小标题、大写字距标签、中点拼接、紫蓝渐变、卡中卡、emoji 图标、手绘浏览器窗口），默认失败；`DESIGN.md` 明确声明了该材质时自动豁免。
- **Reflex**：模型的默认习惯（Inter 做标题、Tailwind 默认色板、mono 当装饰等），修掉或在 `DESIGN.md` 写理由豁免。
- **Finish**：工艺细节，只报告。

`slop_check.mjs` 检查 33 个可机械判断的 gate；其余由 agent 按判断清单检查，并做一次新鲜上下文复核（`references/review-prompt.md`）。

一方判断项 `DA1`–`DA15` 只登记层级，由判断清单回答，不改变 `slop_check` 的退出码。gate 19 同时检查一组高精度中文套话和套路次要行动（与英文 buzzword 同为 House，可在 `DESIGN.md` 豁免）；页面因此被命中时，退出码会从 0 变为 1。这是 0.4.0 的有意变化。

## 类别概览

| 类别 | 数量 | 示例 |
| --- | --- | --- |
| AI 与大模型平台 / AI & LLM Platforms | 13 | claude, mistral.ai, ollama, x.ai |
| 开发者工具与 IDE / Developer Tools & IDEs | 7 | cursor, vercel, raycast, warp |
| 后端、数据库与 DevOps / Backend, Database & DevOps | 9 | supabase, sentry, posthog, clickhouse |
| 效率工具与 SaaS / Productivity & SaaS | 9 | linear.app, notion, cal, slack |
| 设计与创意工具 / Design & Creative Tools | 6 | figma, framer, miro, webflow |
| 金融科技与加密货币 / Fintech & Crypto | 9 | stripe, wise, revolut, coinbase |
| 电商与零售 / E-commerce & Retail | 6 | airbnb, nike, shopify, starbucks |
| 媒体与消费科技 / Media & Consumer Tech | 16 | apple, spotify, theverge, wired |
| 汽车 / Automotive | 7 | tesla, ferrari, bmw, renault |
| 复古网页 / Retro Web | 2 | dell-1996, nintendo-2001 |
| 极简与留白 / Minimal & Clean | 10 | minimal, clean, spacious, scandinavian |
| 编辑与印刷 / Editorial & Print | 9 | editorial, ink-paper, paper, terracotta |
| 产品与企业系统 / Product & Enterprise Systems | 11 | shadcn, material, ant, bento |
| 高对比与表现力 / Bold & Expressive | 11 | bold, brutalism, neobrutalism, gradient |
| 质感与空间深度 / Tactile & Depth | 9 | glassmorphism, claymorphism, neumorphism, airy-glass, native-glass, air-bloom |
| 科技与暗色 / Tech & Dark | 8 | cosmic, neon, matrix, codex |
| 复古与游戏 / Retro & Game | 7 | retro, pacman, sega, tetris |
| 亲和与手绘 / Friendly & Hand-drawn | 6 | friendly, doodle, sketch, lingo |
| 主题·编辑出版 / Editorial Themes | 20 | newsprint, riso, specimen, almanac |
| 主题·现代极简 / Modern Minimal Themes | 12 | cobalt, coral, dusk, wayfind |
| 主题·氛围沉浸 / Atmospheric Themes | 9 | lumen, terminal, darkroom, refract |
| 主题·活泼趣味 / Playful Themes | 9 | arcade, sticker, hum, werkstatt |
| 分析与 BI / Analytics and BI | 1 | bi |

前 10 类是品牌条目（`brand:*`），接着 8 类是通用风格（`style:*`），4 类是材质主题（`theme:*`），最后 1 类是业务场景（`scene:*`）。`style:riso` 已被 `theme:riso` 取代，默认隐藏（`list --all` 可见），仍可 `show`/`apply`。

## 独立复核

[复核提示](references/review-prompt.md)只接收原任务、明确的保留项和中立证据。先判断材料能否支持裁决。若关键证据不足，列出未验证项和补证动作后暂停。证据充分时，按任务是否完成和局部修正能否奏效，区分可交付 `ship`、局部修正 `fix` 与结构重做 `rebuild`。每轮最多五处，最多三轮。复核本身只读，原授权决定后续改动范围。本人回看须标为“自检，非独立复核”。[校准样例](reports/226.md)提供复跑方法。

## 输出

- 仅处理配色时按请求返回浅深角色报告、小样观察或只读诊断。以下是实施界面的交付项。
- 项目根目录的 `DESIGN.md`（必要时附旧文件备份）
- 一个 token 层（CSS 变量、Tailwind theme 或项目现有主题文件）
- 按 `DESIGN.md` 实现的组件与页面
- 运行时核对结果：桌面与移动端截图、键盘焦点、对比度、组件状态；GPUI 项目是默认窗口尺寸和最小宽度下的原生截图，浅色深色各一组
- anti-slop 结果：`slop_check` 汇总行、生效的豁免、复核结论
- 有精修改动时：适用项与 n/a 原因、状态/回退检查及证据路径；未运行项逐项列明

## 限制

- 品牌条目描述的是公开网页的视觉语言。实施时不复制 logo、wordmark、品牌名、品牌图片或专有字体文件，规则见 `references/brand-boundary.md`。
- 主题条目的颜色是 OKLCH；需要兼容旧浏览器时由项目自行加 hex 回退。主题预览图不随包提供，条目里的 `preview_url` 指向上游固定 commit。
- 主题是“材质”，不规定页面结构；hallmark 的页面构成库、图片库、截图采集与渲染层检查没有引入。
- `slop_check.mjs` 只做静态检查，不启动浏览器。
- `slop_check.mjs` 只读 `.css`、`.html`、`.jsx`、`.tsx`、`.vue`、`.svelte`、`.astro` 和 `tailwind.config.*`。路径下没有这些文件时（例如只有 `.rs` 的原生源码目录），脚本从 0.7.0 起以退出码 2 结束，stderr 写明 `no scannable files`，stdout 为空；此前是输出 `files 0` 并以 0 退出。这表示机械门禁没有运行，不是通过；此时按 `references/anti-slop.md` 第 3 节手动走每个 gate。
- GPUI 实施规范采用三态证据标注（`run` / `source` / `未验证`），`run` 有两个 MIT 锚点且只对各自的引擎、构建类型与 Windows 版本成立：`devsweep#5`（GPUI `gpui` 0.2.2，`zed-industries/zed` `322cd509`，debug，2026-11-16）实跑了部分 `style:airy-glass` 与窗口材质条目；`stock gpui-pre 0.3.15`（一方 MIT 项目的 GPUI 桌面控制台，未打补丁的 `gpui-pre =0.3.15` + `gpui-kit` `v0.12.0` 线，release，Windows 11 Build 26300 @ 125% DPI，2026-12-06）实跑了系统 Mica / Fluent 中性层、R1 材质表第 1/3/6 行、暗色同步读回、免重启 `Mica -> Opaque`、新增运行时陷阱与双轨验收；该锚点没有公开链接，`Last verified` 行引用机制所在的公开源码。其余 `style:ink-paper` / `semantic-ink` GPUI 表面、`gpui-kit` 指引中未标 `run` 的条目与 Windows API 符号只做到固定源码或 Microsoft Learn 一手核验（`source`）。以下保持「未验证」：未改动宿主系统设置而未测的 9 项 OS 开关（运行中切换系统浅/深色的首帧、关闭系统透明效果、开启高对比度、Windows 11 Bloom 默认壁纸上的对比度、Windows 10 / 11 21H2 的 release 回退、en-US 原生截图、150% 缩放、Snap Layouts 弹出层本身、开启动画效果）；`stock gpui-pre 0.3.15` 结果在 upstream `322cd509` 上的复现；第三方 patched `gpui-pre` 环境的运行期观察；macOS 与 Linux 全部条目。Rust 源码没有机械门禁（`slop_check.mjs` 对纯 Rust 目录以退出码 2 结束并输出 `no scannable files`），其他原生框架没有对应规范。
- 精修参考、4px 格式塔间距校验、0.16.0 信息层级参考与判断门禁（`DA10`/`DA11`）、0.17.0 工作台侧边栏架构参考与判断门禁（`DA12`）、0.18.0 Web 动效库选型清洗参考与判断门禁（`DA13`，手动豁免绝不覆盖 Tier 3 许可红线、`ADR-0005`、Track B 空闲帧预算或 Floor 门禁）、0.19.0 柔雾渐变色板引擎（`style:air-bloom`）、0.20.0 模数排版系统与混排防孤字参考、非阻塞排版校验、隔离 `signals` 字体生态探测及判断门禁（`DA14`，手动豁免与复核提示声明放行绝不覆盖商业字体许可/洁净室红线、Windows GPUI 双字重、`DA11` `400` 约束或 Floor 门禁）、0.21.0 NSH `v0.11.0` 适配与严格 `signals` 探测、半透明最差 Alpha WCAG 2.1 / `#RGBA`/`#RRGGBBAA` 校验、跨引擎治理与判断门禁（`DA15`，手动豁免绝不覆盖 Floor 门禁、许可/洁净室红线、`ADR-0005`、GPUI 禁局部元素模糊或 Track B 预算）、确定性包/CLI 测试及 `evals.json` schema 检查仅证明结构与命令契约，不证明生成效果更好；真实模型输出对比、人工审美/阅读体感盲测、真机 iOS 缩放实测、真浏览器 `390px` → `320px` 渲染回归、非 Web 原生柔雾渲染、NSH `v0.11.0` 八端真机表现以及 `gpui-kit v1.1.0` / `window-vibrancy v0.9.0`（含 Wayland `ext-background-effect-v1`）实机验证未运行时仍属 `missing evidence` / `未验证`。
- `gpui v0.3.0`（`531fd5df`）与 `gpui-kit v1.0.0` 在 0.15.0、0.18.0 动效扩展及 0.20.0 跨栈字体对齐中仅完成了公开源码一级核验（`**source**`），0.21.0 刷新后的 `gpui-kit v1.1.0`、`window-vibrancy v0.9.0` 与 `longbridge/nsh v0.11.0` 同样仅完成公开源码一级核验（`**source**`），尚无新的本地实机 `**run**` 锚点；`devsweep#5` 与 `stock gpui-pre 0.3.15` 仅作为历史实测基线保留，不得视为新版本已实跑，实机视觉渲染、动效停帧测量、外挂 DComp 冲突回退验证、`gpui_kit::driver` 实跑及大模型端到端对比均保持 `未验证` / `missing evidence`。
- 只审查页面时检查嵌入容器、焦点、输入和退路，不展开内部实现。只改外壳时保持嵌入物不变。明确要求[独立绘制或修改内部](references/effects.md#choose-a-write-boundary)时，可处理 SVG、着色器和交互式 3D 网页。通用三维建模、离线影视渲染、造字（`make-font`）、创意文字动效模板（`kinetic-typography`）和音视频制作仍在范围外。
- `DA1`–`DA15` 不改变 `slop_check` 退出码。纯 Rust GPUI、纯 Rust NSH 与非 Web 目标原生 NSH TSX 不运行面向 Web 的 `slop_check.mjs`（报告机械门禁未运行并走人工条款与原生命令核查；仅显式构建 Web HTML/CSS 产物时运行 `slop_check.mjs`）。gate 19 的中文套话命中会使退出码从 0 变为 1。
- 目录是离线快照，不自动跟随上游更新。

## 来源与许可

| 上游 | commit | 许可 |
| --- | --- | --- |
| [VoltAgent/awesome-design-md](https://github.com/VoltAgent/awesome-design-md) | `3b60532` | MIT, Copyright (c) 2026 VoltAgent |
| [bergside/awesome-design-skills](https://github.com/bergside/awesome-design-skills) | `f631a09` | MIT, Copyright (c) 2026 Bergside |
| [Nutlope/hallmark](https://github.com/Nutlope/hallmark) | `8f6969f` | MIT（主题、texture 配方，以及 anti-slop gate 与 sloplint 检查逻辑的移植） |
| [kepano/flexoki](https://github.com/kepano/flexoki) | `8d723ba` | MIT, Copyright (c) 2023 Steph Ango（`style:ink-paper` 旗舰 `flexoki` 精确子集） |
| [rose-pine/rose-pine-theme](https://github.com/rose-pine/rose-pine-theme) | `781bb84` | MIT, Copyright (c) 2023 Rosé Pine（`rose-pine` 预设 AA 校准参考） |
| [sainnhe/everforest](https://github.com/sainnhe/everforest) | `85a86eb` | MIT, Copyright (c) 2019 sainnhe（`everforest` 预设 AA 校准参考） |
| [rebelot/kanagawa.nvim](https://github.com/rebelot/kanagawa.nvim) | `bb85e4b` | MIT, Copyright (c) 2021 Tommaso Laurenzi（`kanagawa` 预设 AA 校准参考） |
| [nordtheme/nord](https://github.com/nordtheme/nord) | `1cef716` | MIT, Copyright (c) 2016-present Sven Greb（`nord-slate` 预设 AA 校准参考） |
| `rustyfiles` | — | MIT（Windows 桌面壳层、双栏设置页与外挂 DComp 架构观察参考，相关 patched `gpui-pre` 结论标 `未验证`） |
| [tomacco/amazing-glass](https://github.com/tomacco/amazing-glass) | — | MIT（实时光学折射/色散参数与液态控件思路参考） |

[LearnPrompt/vibecoding-humanizer](https://github.com/LearnPrompt/vibecoding-humanizer) commit `51f8b09`：思路参考；上游未附许可证，未复制文本。

[Jakevin 对 Kubai 设计技巧的二次整理](https://x.com/jakevin/status/2120416309859021185)（2026-11-11 阅读）：精修机制的思路参考，未复制原文或代码；原始实现和参数未独立核验。适用条件、取舍和标准链接见 `references/craft-polish.md`。

Google `design.md`、Vercel `design.md` 与 `@tanglele0318`（木渡川）：0.13.0 模块化设计契约、Spec-First 工作流与静态校验方法论的概念与思路启发；全程洁净室独立编写，未复制任何外部文本、模板或代码。

枯白（`@Kubai087`）与 Michael Filipiuk（`@MichaelFilipiuk`）：0.14.0 格式塔接近律、嵌套容器间距不变量与微调前间距分诊的概念致谢；双目录先例取舍参考了 `wshobson/agents@visual-design-foundations`（取其 4px 间距网格与双层 token 思路，不拆新 Skill）、`pbakaus/impeccable`（取其微调前结构排查与反箱化克制，不引入独立检测器）与 `julianoczkowski/designer-skills@design-tokens`（取其基础层/语义层分离原则，不扩充目录条目）；全程洁净室编写，零复制外部文本或代码。

0.16.0 B 端信息层级与表面分层（clean-room 归因与先例摘要，2026-12-16 源码核验，`rating evidence unavailable`）：观察材料取自公众号「随心系」转载的《【B端】如何让Ui界面赏心悦目？》（署名“优设AIGC”）中的 12 张跨行业展示稿（另有 1 张重复图），仅作为洁净室观察材料，未复制任何图像、文案或代码，作品版权归原作者所有；展示稿包装、特定强调色组合、贴纸与渐变营销按钮均列入 `Never Copy`，不作为默认规则。先例取舍：`wshobson/agents@kpi-dashboard-design`（MIT，借鉴 KPI 分级与 5–7 个上限，舍弃部门 KPI 百科与 SQL 排障）、`wondelai/skills@refactoring-ui`（MIT，借鉴尺寸/字重/颜色三杠杆与灰度优先，舍弃 10 分制评分）、`owl-listener/designer-skills@visual-hierarchy`（MIT，借鉴四级层级与 ≥1.5 倍字号差，舍弃泛化 F/Z 阅读叙述）、`pbakaus/impeccable@arrange`（仓库树中未定位到对应 `SKILL.md`，记为 `missing evidence`）。

0.17.0 工作台侧边栏架构与毛玻璃侧栏适配（clean-room 归因与先例摘要，2026-12-20 只读核验，`rating evidence unavailable`）：观察材料取自 `@LawrenceW_Zen` 原推（2026-12-18/19，含真实桌面客户端 `Selun` 截图与自述）及 `@dobroslav_dev` 10 套垂直工具 Sidebar 概念展示图（2026-12-18：`Quire`、`Voxwell`、`Splice`、`Roster`、`Pulse`、`Criterion`、`Accord`、`Parcel`、`Atrium`、`Tempo`），仅作洁净室观察材料，零复制图像/文案/代码/品牌资产，原作者保留全部版权；同一设计师的个人展示癖好（含撞车 Gate `64`/`67` 的 `10–11px` 全大写宽字距等宽分组头）已按 `qiaomu-meta` 泛化门槛列入 `Never Copy`。先例取舍：`github/awesome-copilot@macos-golden-gate-design`（MIT，借鉴侧栏为 Pane 而非 Card、玻璃集中于壳层而主内容平静与虚假容器剥离，舍弃 macOS 27 专属锁定）、`dembrandt/dembrandt-skills@app-shell`（MIT，借鉴壳层/内容分离、可折叠侧栏与 Footer 归属，舍弃重型企业多应用栏假设）、`MengTo/Skills@glass-dark-ui`（MIT，借鉴暗色玻璃 `inset 0 1px 0` 顶部镜面内高光，舍弃 `24px` 夸张圆角与紫蓝霓虹渐变描边）、`fengshao1227/ccg-workflow@liquid-glass`（MIT，舍弃所有卡片默认模糊、悬浮位移与弹跳弹簧曲线）、`thedaviddias/ux-patterns-for-developers@sidebar`（`NOASSERTION`，许可不明直接舍弃，未采纳任何规则或文本）。

0.18.0 Web 开源动效组件库优先选型、安装后清洗与 GPUI 动效基线（clean-room 归因与先例摘要，2026-12-22 只读核验，`rating evidence unavailable`）：线索源自 `@jackluos3lpo` 原推（2026-12-21）整理的 6 个前端 UI/动效生态，仅作发现线索与洁净室分析，所有许可分级（`ibelick/motion-primitives`、`nolly-studio/cult-ui`、`Jakubantalik/Libraries.dev`、`imskyleen/animate-ui`、`DavidHDev/react-bits`、`ui.aceternity.com`）与 GPUI 一手源码（`zed-industries/gpui@v0.3.0`、`longbridge/gpui-kit@v1.0.0`）均独立核验，零复制推文原文或第三方组件源码。先例取舍：`emilkowalski/skills@find-animation-opportunities` & `animation-performance`（MIT，借鉴按交互频率 `100+/day` 零动效 × 动效目的筛选与合成属性帧预算，舍弃纯只读报告限制）、`TryGhost/Ghost@shade-shadcn-install`（MIT，借鉴 `shadcn` CLI 安装防覆盖与安装后剥离原色重绑语义 token 清洗守则，舍弃仓库专属路径与 `pnpm` 硬编码）、`pbakaus/impeccable`（Apache-2.0，借鉴按 `Persuade` vs `Operate` 页面模式调节动效克制度，舍弃独立启动器 CLI）、`freshtechbro/claudedesignskills@animated-component-libraries`（MIT，舍弃大百科式炫技组件堆砌）、`philotheephilix/reactbits.dev-skill@react-bits`（`NOASSERTION`，许可不明直接舍弃，未采纳任何规则或文本）。

0.19.0 柔雾渐变与 10 组双模配色拨盘（clean-room 归因与先例摘要，2026-12-24 只读核验，`rating evidence unavailable`）：10 组亮色三停点十六进制色值观察自 `@guanmo_ai` 推文（2026-12-23，`https://x.com/guanmo_ai/status/2135919388473913687`，无显式开源许可），仅采用不可版权化的色标停点（`adoption: color-stops-only`），零复制原卡图像、水印标识或英文宣传标语，所有中文名、中性 slug（`peach-cloud`）、暗色微光停点、保护托板、WCAG 2.2 AA 强调色、CSS 配方与离线交互样张均为本仓一方 MIT 原创。先例取舍：`pbakaus/impeccable@colorize`（Apache-2.0，借鉴角色先于色卡袋与按页面意图控色）、`jakubkrehel/skills@better-colors`（MIT，借鉴实测对比度与原始/语义角色严格隔离）、`mengto/skills@mesh-gradient-dark-blue-clean`（MIT，借鉴渐变氛围层与内容壳层分离，舍弃纯暗色单主题与 WebGL 重依赖）、`dembrandt/dembrandt-skills@algorithmic-color-palette`（MIT，借鉴由核心色扩展 UI 状态角色并升级为确定性 OKLCH 门禁）、`meodai/skill.color-expert`（CC-BY-4.0，舍弃百科膨胀与非 MIT 文本）、`jezweb/claude-skills@color-palette`（MIT，舍弃 HSL 明度阶梯，坚持 OKLCH）。

0.20.0 模数排版系统、中英混排防孤字与 DA14 判断门禁（clean-room 归因与 `qiaomu-meta` 双目录先例台账，2026-12-24 只读核验，`rating evidence unavailable`）：线索源自 `@ianneo_ai` 原推（`2136024654666207449`）、TopInspo Typography 收录的 6 个 MIT 开源技能以及评论区 `@rch0618` 中文混排防孤字测试题（「蓝牙耳机 Pro X2 限时 299 元」，`390px` → `320px`），全程洁净室抽象编写，零复制上游文本、源码或字体文件。6 项一手 MIT 先例分列台账：`jakubkrehel/skills@better-typography`（MIT，`2c72762`，`skills.sh` 59.5K / TopInspo ★12.3k，借鉴 Measured-vs-Preferred、高层 CSS 属性优先、窄范围 `font-synthesis-*`、`text-box`、iOS `16px` 输入、根级平滑与 `<bdi>`，舍弃无条件 `0.05em` 大写追踪与英文词间破折号）；`wondelai/skills@web-typography`（MIT，`c85fda4`，`skills.sh` 12.3K / ★2.7k，借鉴 Two Contexts、字形辨识与商用许可、`<= 200 KB` 预算与 WOFF2/`preload`/`swap`/`unicode-range`，舍弃咨询话术与 10 分制）；`mblode/agent-skills@typography-audit`（MIT，`62166b6`，`skills.sh` 1.5K / ★210，借鉴信号驱动按需加载、规则级严重度、Audit ≠ Redesign 与 4 条防误报铁律，舍弃 78 份碎片文件搬运）；`dembrandt/dembrandt-skills@modular-scale-typography`（MIT，`28a409a`，`skills.sh` 1.3K / ★195，借鉴密度分档模数比例、`<= 4` 级与 `H1–H3`、Measure×Leading 联动、流式 `clamp()` 防收敛、槽位三步法与标识符/解释语截断隔离，舍弃私有引擎耦合与暗底一刀切升 `500` 字重）；`arla6ka/design.how@make-font`（MIT，`1ce5304`，`skills.sh` 908 / 310 同源镜像不叠加，★502）与 `arla6ka/design.how@kinetic-typography`（MIT，`1ce5304`，★502，已与同名无关仓 `iart-ai/kinetic-typography-skills` 10.3K 去重隔离）均明确划入范围外防火墙。

许可证原文在 `assets/catalog/LICENSES/`。维护者更新目录：

```bash
python skills/development-workflows/design-atlas/scripts/build_catalog.py --design-md <awesome-design-md-checkout> --design-skills <awesome-design-skills-checkout> --hallmark <hallmark-checkout> --out skills/development-workflows/design-atlas/assets/catalog
python skills/development-workflows/design-atlas/scripts/build_catalog.py --themes-only --hallmark <hallmark-checkout> --out skills/development-workflows/design-atlas/assets/catalog
```

主题去重结论在 `assets/catalog/overlays/dedup.json`，路由关键词在 `overlays/routing.json`，色板预设在 `overlays/palettes.json`，都是一方维护文件，重建时保留。
