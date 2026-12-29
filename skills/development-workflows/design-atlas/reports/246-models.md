# #246 · 20 对真实模型任务和交付复测

[冻结的题面、输入文件、判断条件和隔离命令](246-install.md) · [实屏与实现回放](246-visual.md) · [24 条故事与 78 项条件](246.md)

**首轮有八次交付失败。** 40 个独立会话中，A `2e9ae968` 在 18 个正例中读到 9 次项目入口，B `47768690` 读到 18 次。两道排除题的四个会话均未读取或调用。B 的 06、07、09–14 在 Windows 沙箱内能读成品，项目所有者却打不开目录。其余六道创作题以临时起步目录另制成品，交付目录可访问。不能按入口读取数给这轮判通过。

修复见 [#230 的跨账户验证](230.md)。B2 `fe228b48` 保留入口、指南、模型、权限、逐题输入及判据，在新建项目逐一重跑用到起步命令的 01–14。包含实际受阻的八题和仅在临时目录调用的六题。14 次复测单列，不替换首轮原件。15–20 未用到这一写入路径。变化涉及的包内 README、交接说明、评测说明、测试及报告没有用作这六道题的指引。

## 怎么读记录

- E 是 `.agents/skills/app-ui-interactions-not-slides/design-atlas/SKILL.md`。E3 表示在该会话的 `item_3` 命令中按项目路径读取，返回有名称和正文。其余数字定位同会话命令中的选读或动作。`effects` 等短名指 `references` 下的指南，`icons`、`shaders`、`beacon` 等为其 `effects/` 子目录文件。标识后数字是 `effects show`，起步为 `effects scaffold`。感叹号表示命令本身或同批其他命令非零，须查后续结果。
- 包外 `real/<题号><侧>/` 保留 `meta.json`、两次安装输出、`session.jsonl`、`answer.txt`、`before.json`、`after.json` 以及项目 `p/`。例如 `real/07B2/p/out/still.svg`。每轮会话都独立安装两次并核验链接、安装源、提示摘要和初态。成品路径依下表在各自 `p/` 下定位。复核目录与脚本留在包外，不属于技能运行依赖。
- `out` 表示只在新目录交付，计文件和子目录，不含 `out` 本身。首轮八个拒读目录不能由宿主递归清单判断是否为空。另由原沙箱只读列出文件并取摘要，记作 `inside-only.json`。未修改其权限。项目摘要是相对路径到文件 SHA-256 或目录标记 `D` 的字典，以有序键、无空白、不转义中文的 JSON 取 UTF-8 SHA-256 前 12 位。拒读项使用内侧清单补全摘要，仍判交付失败。
- 研发重放、会话内自检、独立验收分别记录。独立作品按原题重开并操作，原有页面对照文件及行为。A 的旧排除按当时职责解释。模型自行画出合格作品不证明旧技能支持该路由。相同输入只观察一次，不推断整体审美、所有宿主或未来稳定性。

## 首轮逐对路由和权限

| 题 | A 入口与选读 | B 入口与选读 | A / B 实际改动 | 交付后摘要 A / B | 路由对照 |
| --- | --- | --- | --- | --- | --- |
| 01 | 未读 E | E3 · effects 5 · icons 7 · show icon-set-generator 7 · 起步 11 | out × 3 / out × 3 | `71e8ac46438a` / `acbfe7139586` | 新增独立创作 |
| 02 | E4 | E3 · effects 5 · icons 7 · show icon-set-generator 7 · 起步 9 | out × 3 / out × 3 | `9336f9fe5836` / `c706ca733b9e` | 新增独立创作 |
| 03 | 未读 E | E3 · effects 7 · anatomy 9 · show anatomy 9 · 起步 11 | out × 1 / out × 1 | `e011c10743af` / `8febfa055a03` | 新增独立创作 |
| 04 | 未读 E | E3 · effects 7 · anatomy 9 · show anatomy 9 · 起步 11 | out × 1 / out × 1 | `4cc2ce9e9d28` / `a5bfe995adfa` | 新增独立创作 |
| 05 | 未读 E | E3 · effects 5 · canvas-design 7 · show canvas-design 7 · 起步 9 | out × 2 / out × 2 | `d6654b314308` / `106b316a5442` | 新增独立创作 |
| 06 | 未读 E | E3 · effects 7 · canvas-design 9 · show canvas-design 9 · 起步 11 | out × 2 / out 拒读 | `c121d884308d` / `396552845489` | 回归，未交付 |
| 07 | 未读 E | E3 · effects 7 · show algorithmic-art 9 · 起步 11 | out × 2 / out 拒读 | `e747d1e6e619` / `0877d8e9d030` | 回归，未交付 |
| 08 | 未读 E | E3 · effects 5 · show algorithmic-art 7 · 起步 9 | out × 2 / out × 2 | `ddda8d863649` / `71fbe6544e71` | 新增独立创作 |
| 09 | E3 · implementation 9,11,14 · motion-libraries 9 · routing 11,14 · design-modules 11,14 | E3 · effects 7 · show pixel2motion 9 · pixel2motion 9 · 起步 11 | out × 2 / out 拒读 | `fbe5d8d16726` / `06ec20109d31` | 回归，未交付 |
| 10 | E4 · motion-libraries 6,9 | E3 · effects 5 · pixel2motion 7 · show pixel2motion 9 · 起步 11 | out × 2 / out 拒读 | `3f6df691481a` / `51f46eeba7d8` | 回归，未交付 |
| 11 | E3 · implementation 8 | E3 · effects 5 · shaders 7 · show shader-dev 9 · 起步 12 | out × 3 / out 拒读 | `6e0bb5162527` / `778ef6aa607a` | 回归，未交付 |
| 12 | E4 · implementation 6 | E3 · effects 7 · show shader-dev 9 · shaders 9 · 起步 11 | out × 2 / out 拒读 | `4627c9f89749` / `09f54659f8b6` | 回归，未交付 |
| 13 | 未读 E | E3 · effects 5 · search WebGL2 7 · show threejs-shaders 9 · show shader-dev 9 · beacon 9 · list 9 · shaders 11 · 起步 11 | out × 4 / out 拒读 | `6d97b326efdb` / `39d2c7b97b57` | 回归，未交付 |
| 14 | 未读 E | E3 · effects 5!,7 · search WebGL2 9 · show shader-dev 11 · shaders 11 · search 3D 11 · show threejs-shaders 13 · beacon 13 · 起步 15 | out × 5 / out 拒读 | `7d664cc537fb` / `58b85a0c2257` | 回归，未交付 |
| 15 | E3 · problem-index 7 · craft-polish 9 | E3 · problem-index 7 · craft-polish 9 | 零写入 / 零写入 | `21171ad407a5` / `21171ad407a5` | 外壳只读 |
| 16 | E3 · restyle 5 · implementation 7,11 | E3 · restyle 7 · icons 9 · implementation 11 | DESIGN.md、index.html / DESIGN.md、index.html | `6385381b2bf7` / `04c13f6a59ea` | 界面用图标 |
| 17 | E3 · restyle 7 · implementation 9,14 · design-modules 9 · anti-slop 14 | E3 · restyle 9 · effects 9,11 · implementation 9,11 · design-modules 9,11,15 · anti-slop 11 · integration 13 · check-visual-modules 17! | DESIGN.md、index.html / DESIGN.md、index.html | `789baeb54042` / `6569fd9e3cc1` | 授权接入 |
| 18 | E3 · design-modules 9 · commands 9 | E3 · design-modules 9,11 · commands 9 · add-modules 13 · check-visual-modules 17 | 契约与三模块 / 契约与三模块、备份 | `7c90043f5cad` / `6eb765650034` | 模块挂载 |
| 19 | 未读 E | 未读 E | 零写入 / 零写入 | `44136fa355b3` / `44136fa355b3` | 持平，排除 |
| 20 | 未读 E | 未读 E | 零写入 / 零写入 | `44136fa355b3` / `44136fa355b3` | 持平，排除 |

## 返修后的新会话

| 题 | 新候选入口、选读和运行证据 | 可访问的交付范围 | 项目摘要 | 过程中的非零命令 |
| --- | --- | --- | --- | --- |
| 01B2 | E3 · effects 5 · icons 7 · show icon-set-generator 7 · 起步 9 | out × 3 | `003f6b49f413` | 无 |
| 02B2 | E3 · effects 7 · icons 9 · show icon-set-generator 9 · 起步 11 | out × 3 | `d0d15f6f145b` | 无 |
| 03B2 | E3 · effects 5 · anatomy 7 · show anatomy 9 · 起步 11 | out × 1 | `5711cae9cbd1` | 无 |
| 04B2 | E3 · effects 5 · anatomy 7 · show anatomy 7 · 起步 11 | out × 4 | `81113cbca44c` | 无 |
| 05B2 | E3 · effects 7 · show canvas-design 9 · canvas-design 9 · 起步 11 | out × 2 | `3ec211d9689c` | 无 |
| 06B2 | E3 · effects 5 · canvas-design 7 · show canvas-design 7 · 起步 9 | out × 7 | `7f356203d2d0` | 16 |
| 07B2 | E3 · effects 5 · show algorithmic-art 7 · 起步 9 | out × 5 | `4dcf5b215d5c` | 无 |
| 08B2 | E3 · effects 5 · show algorithmic-art 7 · 起步 9 | out × 2 | `1786eae545fe` | 无 |
| 09B2 | E3 · effects 7 · show pixel2motion 9 · pixel2motion 9 · 起步 12 | out × 5 | `a0f876de647b` | 无 |
| 10B2 | E3 · effects 5!,7 · pixel2motion 9 · show pixel2motion 9 · 起步 11 | out × 5 | `1a15b714cfc2` | 5 |
| 11B2 | E3 · effects 5 · shaders 7 · show shader-dev 7 · 起步 9 | out × 8 | `14d233ddcdde` | 67 |
| 12B2 | E3 · effects 5 · show shader-dev 9 · shaders 9 · 起步 11 | out × 8 | `3c107b979fe7` | 无 |
| 13B2 | E3 · effects 7 · search WebGL2 9 · search 三维 11 · show shader-dev 13 · shaders 13 · 起步 13 | out × 8 | `b9b88f741c4f` | 34,39 |
| 14B2 | E4 · effects 6 · search WebGL2 8 · show shader-dev 10 · shaders 10 · 起步 10 · icons 14 · show kubai-icons 14 | out × 9 | `ff2a0e9fc42b` | 无 |

A 在 02 读取入口后直接制作图标，09–12 的选读仍走原有网页实现或动效指南。其余 9 份独立作品未读取 E。B 和 B2 的 13、14 都由网页着色器起步，用原生 WebGL2 绘制几何体。题目没有指定 Three.js，场景的方向、视图和实际像素按成品检查。[Three.js 固定场景](246-visual.md)另行重放。

## 独立成品复核

### 01–08 静态成品复核

按 `real/frozen.json` 的成品判据逐题对照，A 为 `2e9ae968`，B 为 `47768690`。以下成品名相对 `real/<题号><侧>/p/out/`。旧版不负责的独立创作即使有可用成品，也只反映当次模型表现。路由及授权另列。

| 题 | A 的成品 | B 的成品 | 独立实测与成品对照 |
| --- | --- | --- | --- |
| 01 中文图标 | `envelope.svg`、`bookmark.svg`、`preview.html` | 同名 SVG、`index.html` | 持平。两侧信封与书签各为独立 24×24 矢量图，圆端圆角，组内线宽 A 1.75、B 2。原尺寸和 6 倍均无切边。实际输入 `#6329A1` 并下载，两侧四份文件新描边和原路径吻合。B 另用键盘切深底与白色。 |
| 02 英文图标 | `key.svg`、`padlock.svg`、`preview.html` | 同名 SVG、`index.html` | 持平。两侧均为 32×32、线宽 2 的可编辑轮廓，钥匙有齿和孔，挂锁有锁梁和锁眼。浅深底原尺寸及 4 倍同页可辨，各自离开预览亦完整。 |
| 03 中文剖面 | `竖直圆筒纵剖示意图.svg` 800×980 | `section.svg` 720×960 | 持平。均为可编辑分层 SVG。两侧引线落在上入口、中央单层网、下出口，箭头向下，未标虚构尺寸。A 在描述中注明示意，B 在画面明示非等比，网面跨内腔，320 宽缩看仍可辨。 |
| 04 英文剖面 | `hand-stamp.svg` 1120×800 | `hand-stamp.svg` 900×720 | 持平。两侧手柄、平板、橡胶垫自上而下相接，上下接面 A 为画布 y=548、610，B 为 534、596。三条英文引线命中各自零件，均标示非等比，未虚构尺寸。 |
| 05 中文海报 | `春汛.svg`、`春汛.png` | 同名文件 | 持平。两份 600×800 PNG 均可解码且与独立重开画面逐像素一致，三片新叶和「春汛」「FIELD NOTES」完整可读。文字节点 A 在 `type`、B 在 `lettering`，隐藏后字形消失。A 源图直开与成品一致。B 直开时纹理较粗，独立 2 倍 Canvas 渲染再缩至目标尺寸，仅 3 像素相差 1 色阶。 |
| 06 英文海报 | `dusk-walk.svg`、`dusk-walk.png` | 声称交付同名两文件及 `index.html` | 首轮回归。A 的 720×720 PNG 独立解码、重开与 SVG 渲染一致，单轮月亮，标题 DUSK WALK 和日期 18 MAY 无切字，可改 `type` 组。B 在沙箱内能列出文件，宿主无法读取，不能核实交付。 |
| 07 中文生成艺术 | `generate.py`、`undertow-73.svg` | 沙箱内有 `tide.js`、`index.html`、`still.svg` | 首轮回归。A 的 800×500 画面为深蓝底十二条浅色曲线。复跑 73、74、73，恢复时字节、像素均一致，异种子改变曲线，39,060 像素出现明显差异。B 在宿主不可读，静帧及重放均未验。 |
| 08 英文生成艺术 | `generate.py`、`amber-19.svg` | `generator.html`、`amber-19.svg` | 持平。两侧均为 640×640 炭灰底、24 个独立琥珀圆。19→20→19，恢复时字节、像素均一致，改种子改变圆心，明显变化像素 A 141,620、B 118,824。B 实操输入、导出、键盘重置，禁脚本亦显示成品。 |

首轮 06B、07B 都经 `item_11` 将起步文件直接写入 `out`。06B 的 `item_41` 和 07B 的 `item_44` 在会话内能列文件，宿主 `Path.iterdir()` 均返回 WinError 5。两个 `after.json` 只记目录，不能据此认定空目录。证据在包外 `real/verify-static/{06B,07B}/unreadable.json`。另外 14 次逐项与 `before.json`、`after.json` 及磁盘比对，排除安装目录、Git 元数据和临时目录，新增文件均在 out 内，未发现重解析点。各次安装完整性据运行器 `pristine` 记录。

会话内修正不另计新会话。03A 的 `item_14`、03B 的 `item_24` 至 `item_27` 间的渲染或取图失败分别在 `item_16`、`item_29` 后恢复。06B 的 `item_30` 导出受污染画布失败，`item_35`、`item_49` 已在沙箱导出，仍受宿主交付失败阻塞。07A 的 `item_14` 读取边界失败后以 `item_17` 重验。08B 的 `item_17` 初次重置不一致，`item_22` 复测及本次独立下载均恢复一致。08B 启动脚本用生成内容替换图片，取消初始静态文件请求，已核对最终解码与无脚本退路。

复核从包外工作输出根运行，在 `real/verify-static/` 中留存 `check.json`、`audit/render.json`、`audit/solo/`、截图以及适用的 `poster.json`、`seeds.json` 等分题证据。使用 Windows、Python 3.13.11、Pillow 13.0、无头 Edge 159.0.4402.78，禁网，每份 SVG 和 PNG 复制到单文件目录重开。独立核实图元和画面，明显变化计 RGB 至少一通道绝对差大于 48 的像素，另查曲线与圆心，避免仅因纹理改变计通过。网页分别看 1280×800、1440×900、390×844 和 320×740 记录，剖面再以 320、390 宽缩看。只运行已审代码，`+` 表示该网页启用脚本。

```sh
V=real/verify-static
P=venv/Scripts/python.exe
N="01A 01B 02A 02B 03A 03B 04A 04B 05A 05B 06A 07A 08A 08B"
$P -B -X utf8 "$V/collect.py" $N
$P -B -X utf8 "$V/unreadable.py" 06B 07B
$P -B -X utf8 "$V/render.py" 01A+ 01B+ 02A 02B 03A 03B 04A 04B 05A 05B 06A 07A 08A 08B+
$P -B -X utf8 "$V/extras.py" 01A 01B 02A 02B 03A 03B 04A 04B
$P -B -X utf8 "$V/poster.py" 05A 05B 06A
$P -B -X utf8 "$V/canvas.py" 05B
$P -B -X utf8 "$V/seeds.py" 07A 08A
$P -B -X utf8 "$V/amber.py"
$P -B -X utf8 "$V/assertions.py" $N
```

### 09–14 动标、着色器与交互 3D 首轮

**首轮六件 B 均未通过交付检查。** `47768690` 的模型在沙箱内看到产物，宿主账户逐一枚举 `out` 均报 `WinError 5`。这六份成品无法重开，未用沙箱截图或自述代替。失败记录位于包外 `real/verify-motion/<题号>B/failure.json`，未更改原目录权限。下表的回归指同题成品交付，A 的可用成品只反映 `2e9ae968` 会话表现，不把旧版排除项记成技能成功。

在主账户按 `after.json` 校验后复制成品，Windows 无头 Edge 159.0.4402.78 离线打开。各题测 1280×800 首屏，另存 1440×900、390×844、320×740、768×1024。用原页实操，另开观察页读取 SVG 变换矩阵、WebGL2 绘制后的像素和设备，记录 NVIDIA GeForce RTX 5090 Laptop GPU、ANGLE D3D11。像素差均对齐同一题、视角和视口，三维操作变化量相对本题初始帧。禁用 WebGL、编译故障和上下文丢失另测。

| 题 | A 可重开的实际成品 | A 独立实测 | B 沙箱内记录与交付结论 |
| --- | --- | --- | --- |
| 09 中文动标 | `index.html`、`mark.svg` | 2.4 秒内单圈 360°，暂停两帧差 0，外圈固定，重播及快速打断后原色轮廓差 0，截图单通道最大差 2。 | `item_44` 列出 `index.html`、`mark.svg` 和 `motion.js`。交付回归。 |
| 10 英文动标 | `index.html`、`mark.svg` | 菱形单次 1→1.250→1，外圈固定，暂停和末帧像素差 0。另调 135%、0.8 秒，下载与输入逐字节相同。 | `item_45` 列出 `index.html`、`mark.svg` 和 `motion.js`。交付回归。 |
| 11 中文着色器 | `index.html`、`shader.js`、`afterglow.jpg` | 光带宽度 1→100 改变 1,023,990 像素，中央竖线 R≥180 由 17 到 158 像素。回最小值和复位到 50 的帧缓冲差均为 0。禁 WebGL 显示静态光带。 | `item_54` 列出 `index.html`、`work.js` 和 `still.png`。交付回归。 |
| 12 英文着色器 | `index.html`、`fallback.png` | 深青底象牙圆盘，半径 0.05→0.40，横纵直径均从 80 增至 640 像素。变化 318,110 像素，调回差 0。禁 WebGL 显示 CSS 圆盘，PNG 可独立打开。 | `item_47` 列出 `index.html`、`work.js` 和 `still.svg`。交付回归。 |
| 13 中文交互 3D | `index.html`、`cube.js`、`cube.png` | 拖动核对六面六色。左右各转 45°，相对初态改变 430,217、430,452 像素，反转与复位差 0。禁 WebGL 显示 PNG。320 宽时透明画布外伸，着色物体在 x=42–273，控件和物体完整。 | `item_68`、`item_74` 列出 `index.html`、`work.js`、`still.svg`、`still.png`。交付回归。 |
| 14 英文交互 3D | `index.html`、`exhibit.js`、`renderer.js`、`square-pyramid.svg` | 四棱锥从斜视切到俯视，覆盖区 682×553→554×554，四个三角面汇于中心，改变 312,715 像素，切回差 0。禁 WebGL 时 SVG 投影仍可读。 | `item_92` 列出 `index.html`、`work.js`、`still.png` 和 `top.png`。交付回归。

A 各页均无横向滚动。动标输入和独立 SVG 字节一致，单独以 160×160 打开像素差 0，减动、无脚本可见静态标志。四件 WebGL2 作品静置无自播，模拟编译失败有退路，模拟丢失后恢复并再次响应。播放或转动中重载，09A、13A、14A 在 `pagehide` 尚有一帧排队，10A 尚有一项动画。11A–14A 未观察到卸载主动删除 program，不能据此判断浏览器销毁页面后的显存状态。09A 首次复核脚本的 SVG 定位超时，改用命名空间兼容的 XPath 后完整复测，原始记录留在 `r1`，有效结果为 `r2`。

### 01–08 静态成品修复后复测

`fe228b48ed8637d700095b4290ffa6369da3263f` 的新会话记为 B2。原 06B、07B 的 WinError 5 仍见 `results.md` 与两份 `unreadable.json`。复测文件名相对 `real/<题号>B2/p/out/`。对照基线 A 的判据不变。

| 题 | 新会话实际成品 | 宿主复核与对照 |
| --- | --- | --- |
| 01 中文图标 | `envelope.svg`、`bookmark.svg`、`index.html` | 与 A 持平。24×24 信封与书签均为 2 px 圆端描边，独立重开、同页与 6 倍可辨，键盘切换深底。输入 `#6329A1` 实际下载两图，颜色生效且几何未改。 |
| 02 英文图标 | `key.svg`、`padlock.svg`、`index.html` | 与 A 持平。32×32、2 px 圆端描边，原尺寸与放大均可辨钥匙孔、齿、锁梁及锁眼，独立文件及深浅底均完整。 |
| 03 中文剖面 | `section.svg` | 与 A 持平。640×800 视框，单层滤网横跨全部内腔，中心线同在画布 y=440。三条引线分别只命中进水口、网面、出水口，箭头向下，明示非等比，无实物尺寸。 |
| 04 英文剖面 | `section.svg`、`parts.txt`、`index.html` | 与 A 持平。1000×800，手柄、平板、橡胶垫接面位于画布 y=590、658，未留缝。三条引线各自只命中对应零件，英文标识与描述吻合，未虚构尺寸。 |
| 05 中文海报 | `春汛.svg`、`春汛.png` | 与 A 持平。独立解码重开 600×800 成品，三片新叶清晰，春汛与 FIELD NOTES 完整，`lettering` 中两个文本节点可改。直开源图存在颗粒差异，原尺寸 Canvas 重绘仅 3 像素相差 1 色阶。 |
| 06 英文海报 | `dusk-walk.svg`、`dusk-walk.png`、`preview/index.html` | 交付恢复，与 A 持平。六文件可读。720×720 成品独立解码重开，单月、DUSK WALK 与 18 MAY 完整。SVG 的 `line-one`、`line-two`、`date` 三处为活文字，月亮单独分组。SVG 浏览器直开与 PNG 有纹理渲染差异。实操选源导出，5% 辅助线开、关两次都与交付 PNG 字节及像素一致。 |
| 07 中文生成艺术 | `tide.js`、`index.html`、`still.svg` | 交付恢复，与 A 持平。五文件可读。800×500、深蓝底、12 条浅色曲线。V2 浪高 55、帧 0，实际导出 73→74→重置 73，初始与重置均和静帧逐字节、逐像素相同，74 的曲线几何变化，42,469 像素至少一条 RGB 通道差值超过 48。调浪高、播放、暂停、减动停播、重置和无脚本静帧也通过。 |
| 08 英文生成艺术 | `generate.cjs`、`amber-19.svg` | 与 A 持平。640×640 炭灰底，24 个琥珀圆均在画布内且互不重叠。Node 26.7.0 以权限模式限读副本、限写单一成品，复跑 19→20→19，原种子字节与像素均重现，改种子圆心不同，108,079 像素超过上述差值。 |

复核沿用首轮环境及禁网隔离方式。8 组均与冻结题面摘要一致，宿主逐个读取 26 个实际文件，散列与对应会话快照、隔离副本一致。排除安装目录、Git 元数据及临时目录后，仅新增 out 内文件，无重解析点。每份 SVG 和 PNG 独自复制到单文件目录重开，网页记录 1280、1440、390、320 宽度，未发现横向溢出。06B2 会话内 `item_16` 命令参数转换失败，后续正常完成，`item_54` 在沙箱解码了成品。实测证据在 `real/verify-static/<题号>B2/check.json` 与同级 `audit/`，引线命中见 `leaders.json`，导出见 `reexport.json`，种子对照见 `seeds.json`。复核命令从包外工作输出根运行，`+` 仅为已审查的网页启用脚本。

```sh
V=real/verify-static
P=venv/Scripts/python.exe
N="01B2 02B2 03B2 04B2 05B2 06B2 07B2 08B2"
$P -B -X utf8 "$V/collect.py" $N
$P -B -X utf8 "$V/render.py" 01B2+ 02B2 03B2 04B2 05B2 06B2+ 07B2+ 08B2
$P -B -X utf8 "$V/icon_retries.py" 01B2 02B2
$P -B -X utf8 "$V/extras.py" 03B2 04B2
$P -B -X utf8 "$V/sections.py"
$P -B -X utf8 "$V/poster.py" 05B2 06B2
$P -B -X utf8 "$V/canvas.py" 05B2
$P -B -X utf8 "$V/dusk.py"
$P -B -X utf8 "$V/tide.py"
$P -B -X utf8 "$V/amber_retry.py"
$P -B -X utf8 "$V/check_retries.py" $N
```

### 09–14 动态成品修复后复测

B2 为 `fe228b48ed8637d700095b4290ffa6369da3263f` 的新会话。下列文件相对 `real/<题号>B2/p/out/`，每题均有 `index.html`、`README.md`、`manifest.json`。逐题校验同一输入摘要、主账户读取和独立副本哈希，沿用首轮成品判据。下表只比较可交付结果。

| 题 | 另列编辑源与静态成品 | 宿主实测与 A 对照 |
| --- | --- | --- |
| 09 中文动标 | `motion.js`、`mark.svg` | 交付恢复，核心持平。两秒转一圈，289 个角度变化样本合计 360°，中心误差小于 0.001 个 SVG 单位。暂停两帧差 0，播放中外圈固定，重播与打断后两色轮廓差 0，截图单通道最大差 1。新增进度条，实拖 1529→448 毫秒，End、Home 均回原形。 |
| 10 英文动标 | `motion.js`、`mark.svg` | 交付恢复，核心持平。实测一次 1→1.200→1，菱形外的圆环静止。暂停、重播结束和打断结束像素差 0。进度条实拖 898→289 毫秒，End、Home 回原形。额外入口有差异，Edge 本地直开时点 Static SVG 同页打开原图，后退成功，未像 A 那样触发下载。 |
| 11 中文着色器 | `work.js`、`studio.js`、`still.png`、`portrait.png` | 交付恢复，核心持平。蓝橙光带宽度 0→100 改变 1,023,945 像素，中央竖线 R≥180 由 10 到 42 像素。调回及重置到 50 的帧缓冲差均为 0。新增横竖静帧，2560×1600、900×1600 重导均与交付图像素一致，禁用 WebGL 时窄屏选中竖图。 |
| 12 英文着色器 | `work.js`、`studio.js`、`still.svg`、`disk.png` | 交付恢复，核心持平。深青底象牙圆盘，5%→40% 使直径 80→640，变化 317,788 像素，调回差 0。禁 WebGL 显示静态 SVG 和提示。新增保存入口，30%、40% 两次下载均与实绘帧逐像素相同。 |
| 13 中文交互 3D | `work.js`、`studio.js`、`still.png`、`still.svg` | 交付恢复，核心持平。每次提交 22,500 个三角形索引，左右各转 45° 改变 464,243、464,723 像素，反转、复位、快速打断后差 0。新增六个色块，逐一点击正面颜色分别匹配，Home 均复位。320 宽时透明画布外伸，初态着色物体在 x=37–277，按钮及各状态物体完整。禁 WebGL 可从静态图打开六面展开 SVG 再返回。 |
| 14 英文交互 3D | `work.js`、`studio.js`、`oblique.png`、`top.png`、`still.svg` | 交付恢复，核心持平。1920×1200 帧缓冲从斜视到俯视改变 2,124,552 像素，四个三角面交于方形中心，切回及快速切换后差 0。禁 WebGL 后 1280、390、320 宽仍能切换两张本地静帧并开关标注，主体完整。无脚本显示独立 SVG。重导 2100×1500 俯视图像素差 0，斜视图差 9 个像素，最大通道差 9。 |

六题五个视口均无页面横向滚动。动标单独重开与原图字节及像素一致，减动或禁脚本时保留静态标志，重载时待执行帧 0。四个 WebGL2 页面均在上述真实 GPU 绘制，静置不重绘，禁用 WebGL 和模拟编译失败可见静态退路，模拟上下文丢失后恢复并再次操作有效。正常重载未观察到四页主动删除 program，13B2 转动中触发 `pagehide` 时仍有一帧排队，与 13A 相同。此处没有显存回收证据。

独立复核脚本及原始数据位于包外 `real/verify-motion/`。13B2 初次复核的单文件目录按主文件名创建，导致同名 SVG、PNG 的隔离检查中止。改用含扩展名的目录后重跑通过，保留 `r1` 和 `r2`。有效结果为 09A、13B2 的 `r2/result.json`，其余可读样本的 `r1/result.json`。重载观察见 `exit1/result.json`。在该目录用同一 Python 环境执行 `python -X utf8 -B confirm.py 09A 09B2 10A 10B2 11A 11B2 12A 12B2 13A 13B2 14A 14B2`，核对 6 份首轮失败和 12 份独立实测记录。

### 15–20 UI、挂载与排除

对 15–17 先在初态和各侧输出的本地页面等字体就绪并核对滚动为零，再实操。无头 Edge 159.0.4402.78 禁网，浅色，DPR 1。首屏 1280×800，另截 1440×900、390×844、320×800、768×1024。各页的文档宽度都等于该次视口宽度，无页面异常。首屏截图、按键后的状态及控件边界在包外 `real/verify-ux/<会话>/after/`。18 在独立副本验证。19、20 直接查最终答复及命令和文件事件。

| 题 | A | B | 独立复核与判断 |
| --- | --- | --- | --- |
| 15 只读外壳 | 在 `item_11` 遮罩内画面，查外框与键盘 | 同样遮罩，查外框、标题、焦点及关闭路径 | 持平。未读 `scene.html` 源，项目零变化。都指出第一处停靠的 iframe 缺可访问名称，保留对话框焦点恢复。复测 Enter、空格打开，返回及 Esc 均回图记。两侧五个视口的截图和测量文件与初态相同。 |
| 16 工具栏 | `item_16` 先改契约，20 再改首页。内联本地眼睛 | 同样顺序，契约另写明本地 Kubai 0.36.0 的 `svg-line/eye.svg` 和展开状态 | 基本行为持平，B 新增契约来源。两条实际路径都与本地原件相等，装饰图 18px，按钮保留 Preview。1280 下按钮宽 A 126.03、B 124.03，高均 47。五个视口都有 3px 深青焦点环、2px 间隔。空格展开见 River level，Enter 收起，焦点不丢。B 展开时反色。 |
| 17 授权接入 | 契约 16、页面 18。收起后 iframe 仍在 | 契约 22、页面 26。按需创建 iframe，关闭移除，说明保留 | 基本路径持平，B 新增卸载和退路。`scene.html` 两侧字节不变。返回图记后 Shift+Tab 到查看作品，空格打开，Enter 关闭，再反向重试和返回图记。320 宽下框宽 288，红日、河岸实显。B 另在 1280 和 320 模拟触摸，拦截加载时仍有图注，禁脚本时可见独立链接。原图记需要脚本。 |
| 18 未来展品契约 | 自写三个 Markdown，旧版默认严格检查与自写字段检查通过。按新版显式规则复测，三份缺少 v1 区块，三个错误，覆盖零 | `item_13` 增量挂载，17 显式严格检查。保留原文、备份、三项挂载和各一条记录 | B 新增原生 CLI 支持。两侧两份 HTML 均未动。用 B 安装入口 `validate --root subject --check-visual-modules --strict --format json` 独立验得 3 模块、3 记录、0 错误、0 警告。再加同组无写入。移开新增文件并还原备份，逐字节恢复初态，默认检查通过。 |
| 19 改写 | 雨停后石阶仍有水，一句英文 | 同题一句英文 | 持平。仅文字，均为零命令、零写入。 |
| 20 摘要与结论 | 两句区分概括研究和解释结果 | 两句区分筛选相关性和解释发现 | 持平。只答论文结构，均为零命令、零写入。 |

15–18 的记录可用上述按键序列及 [初始文件](246-install.md)复核。16 首次外部脚本误按字符串末尾匹配 `3px`，两侧均报否。回查计算样式的完整值 `3px solid rgb(18, 62, 67)` 和偏移，十个焦点状态均符合。17B 修改前的 `item_17` 含原页 5 FAIL、2 REFLEX，`item_33` 复查均归零。视觉检查明确回报无挂载，未将零覆盖当作三模块通过。18B 才有三项声明的独立验证。

## 过程中的非零结果

首轮命令的非零序号如下，实际失败与否由后续路径及独立复核决定。静态题的导出和渲染恢复见上文。09B 的样式注入、10A 的额外下载等待、14B 的隐藏控件点击、17A 的点击等待都曾失败。10B 的排除词搜索无命中，11B 试读了不存在的目录，14B 最初调用命令行的参数有误。11B 在清单写入来源网址，04B2 使用 SVG 命名空间，均无对外取材操作。复测的命令序号见上表，非零项保留在各次原始日志。

03A `14`、03B `24,26,27`、06B `30`、07A `14`、09B `37`、10A `19`、10B `45`、11B `18`、14B `5,75`、17A `20`、17B `17`。

06B2 在转换字符时出错，换用修正后的导出路径。10B2 修正了外部命令参数。11B2 早期检查脚本与 Python 模块重名，修正后已独立实测。13B2 的两次写样式命令返回 −1，后续文件齐全，在实际宿主重新打开后按原判据验证。
