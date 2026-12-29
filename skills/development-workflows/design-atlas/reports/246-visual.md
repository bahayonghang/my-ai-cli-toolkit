# #246 · 从候选安装重放作品和实屏

候选 `4776869099e13c81b39a2abbe5aa347f66f5c5b5`。16 项均能分别查到、起步、定制和打开。核了 [#243](243.md) 的挂载与撤销、[#244](244.md) 和 [#245](245.md) 的 25 项判断及九项实屏。只读纸张页在 784 宽实有越框，故意破坏的两个异步样本也确实误报。两者的证据分别保留，未改只读源。

这里只记录独立安装、命令、浏览器和人工看图。没有运行原生代码或真实 WebView。没有变更原生核心路径。未测实体触屏、读屏器发声、物理设备断开、驱动释放显存的时刻、跨机器一致性或用户偏好。模型和整体验收另列于 #246 主报告。

## 安装与重放

Windows，Python 3.13.11、Playwright 1.66.1、Pillow 13.0.0、Node 26.7.0、无头 Edge 159.0.4402.78。使用已有环境。页面离线或拦截请求后只由本地文件应答。未安装运行库、访问上游示例或读取全局副本。

以下尖括号替换为实际绝对路径。包外新建工作目录 `<R>`，保留空项目 `<R>/project`、空起步目录 `<R>/start` 及空截图目录 `<R>/245`。其余输出不得预先存在。在仓库运行首条，随后解压并安装两次。Windows 的 Python 可换 `py -3`，须能导入上述验证工具。设置进程变量 `PYTHONDONTWRITEBYTECODE=1`。

```text
git archive --format=zip --output "<R>/candidate.zip" 4776869099e13c81b39a2abbe5aa347f66f5c5b5 -- skills/development-workflows/design-atlas scripts/_common.py scripts/install_projects.py
python -X utf8 -m zipfile -e "<R>/candidate.zip" "<R>/archive"
python -X utf8 -u "<R>/archive/scripts/install_projects.py" --skill design-atlas --project "<R>/project"
python -X utf8 -u "<R>/archive/scripts/install_projects.py" --skill design-atlas --project "<R>/project"
```

实跑用同一 `zipfile` 的 `extractall`，先核 ZIP 注释为完整 SHA。外部工具首轮误按扁平路径查找而报找不到目录，已保留首轮记录。全新目录重做，实际输出为 created、reused。下文 `<skill-dir>` 均为 `<R>/project/.agents/skills/app-ui-interactions-not-slides/design-atlas`，两次均指向本次解压的 Skill。所有测试从该安装入口启动。

在 `<R>/start` 列举一次，再按下表原序将 `<id>` 逐个换成字面值。先全部查询再逐一起步。

```text
python -X utf8 -u "<skill-dir>/scripts/design_catalog.py" effects list --format json
python -X utf8 -u "<skill-dir>/scripts/design_catalog.py" effects search <id> --format json
python -X utf8 -u "<skill-dir>/scripts/design_catalog.py" effects show <id> --format json
python -X utf8 -u "<skill-dir>/scripts/design_catalog.py" effects scaffold <id> --out <id>
```

- 每项 `starter_available=true`，search 包含本条，show 与 list 同条相等。旧命名空间 `show theme:garden` 和重名 `show icons` 均退出 1，`search 偏色` 得两项。查询后空目录、归档不变。每项有 `start/<id>/manifest.json`、编辑源、说明和预览。再次向同名 algorithmic-art 起步返回 3。整轮结束 16 个起点的 107 个文件不变，解压树 760 文件与 126 目录不变。
- 外部留档 `246-visual/r2/` 即 R。共 79 条命令，`commands.jsonl` 保存参数与实际退出码，`logs/<标签>.out` 和 `.err` 分别保存两路原始输出。每项查找 `search-<id>`、`show-<id>`、`start-<id>`，实屏查下表标签。另存 `initial.json`、`starters.json`、`end.json`。包外补测脚本与截图不随 Skill 分发。安装和成品均可按本文中的包内入口重做。
- 硬件栏 G 仅指实读 WebGL 2.0、ANGLE、NVIDIA GeForce RTX 5090 Laptop GPU、Direct3D11，启动参数 `--enable-gpu --use-angle=d3d11`。S 表示 Edge 的 HTML、CSS、SVG 或 Canvas 2D 页面及常规文件解码，不据此判断 GPU。未跑 SwiftShader、其他软件 WebGL 或 WebGPU。模拟故障单列，不能用静态图顶替硬件实测。
- 下表路径相对于 R，`ID` 换成本行标识，末尾斜线表示整目录交付，从 `index.html` 打开。#238、#239、#240、#243 用本地 HTTP 语义预览。各章的源、参数、授权范围及示例输入沿用对应票号报告。[#229](229.md) 的 ID 连到各自清单，查询输出保留来源及许可。

## 16 个实际成品

| 标识 | 标签与后端 | 定制产物、检查与结果 |
| --- | --- | --- |
| algorithmic-art | [230](230.md) S | `start/ID/tide.js` 依次调 47→48、55→100、帧 0→119。导出 `230/tide-v1-48-100-119.svg`，独立重开 1200×960，`230/reopened.png` 的月轮、碎金与波峰完整。重置回原图。 |
| kubai-icons | [233](233.md) 233a S | `233a/web/` 的 Kubai eye 用于工具栏 20 和菜单 16，开关同一预览。另测离线缺包的原创退路 `233a/final/lighthouse.svg`，新增两束光，塔身与光分离。 |
| anatomy | [234](234.md) S | `234/F-16/section.svg` 的蓝色滤片由 8 改为 16 mm。独立重开，`234/check-16/section-480.png` 五线对应 A–E，四接缝为零，六层分别隐藏恢复。错图 `234/miswire.svg` 只报 C 指到 D。 |
| canvas-design | [235](235.md) S | `235/air-mail/` 改文案、画幅、金日和双鹤。分别重开 `235/passage.png` 1080×1440、`235/air-mail.png` 1200×1500，解码 RGBA 摘要前缀 `9d8e9cb3c1916eac`、`7eeacc9fe70ac83f`。核过日期、B 厅、双语行、5% 安全区与鹤喙。超长标题不能下载，重开合格稿可导出。 |
| shader-dev | [237](237.md) G | `237/ID/edition-2/` 改青绿山谷。强度 0→100 平均 RGB 差 26.148，日轮采样差 0，前景差 42.418。起点对定制版差 16.251，见 `237/ID/final-390.png`。 |
| add-shader-cursor-trail | [240](240.md) G | `240/ID-final/` 改暮色、半径 48、820 ms。初入、重入和滚后移入分别改变 2481、2783、2771 像素。拖尾在图内，点击到札记并返回。 |
| threejs-shaders | [238](238.md) G | `238/ID-final/` 将釉色改至 89，独开材质相对原景 RGB 最大差 (152,74,74)，集中在灯座，灯芯未变。关闭复原，独立重开 `238/ID-final-shots/frame.png`。 |
| build-threejs-scroll-worlds | [239](239.md) G | `239/ID-final/` 改四章镜头，潮纹方位 −24°、距离 3.65、釉色 96。正向至 y=800，反向、键盘、历史、尺寸、刷新和恢复等 12 条路径相对 `239/finish/reference.png` 均无像素差。 |
| threejs-postprocessing | [238](238.md) G | `238/ID-final/` 泛光 72，单开相对原景最大差 (67,47,17)，集中于灯芯及邻域。核 `238/ID-final-shots/post.png` 和 `peak.png` 的护杆、底圈与阴影。复用页开关后绘制调用 122→60、纹理 2→0。 |
| shaders-cursor-ripples | [240](240.md) G | `240/ID-final/` 半径 172、折射 9、1400 ms。三次分别变化 22964、21567、21177 像素。窄屏可见帆、日与图注，原图及返回路径保留。 |
| pixel2motion | [236](236.md) S | `236/final/` 自绘回羽改为 3000 ms、−60°。看 `236/final-shots/at-1500.png` 四翼分开，最小余量 17 px。末帧 `native-finish.png` 与独立打开 mark.svg 的 `standalone.png` 在 320 方图 RGB 全等。 |
| holo | [241](241.md) S | `241/ID/final/` 北门会员证改 5° 和 0.52。快速反向 4 次输入，移出归位。看 `241/ID/final-on.png` 与 `final-off.png`，姓名、权益、错误与焦点未被箔光盖住。 |
| ambient-section-particles | [241](241.md) S | `241/ID/final/` 南门展览改种子 719 和密度，52→64 只。反向指针处理为 0，峰值与关停对照 `241/ID/final-peak*.png`，粒子不进入信息区。 |
| liquid-metal | [237](237.md) G | `237/ID/edition-2/` 改银色“流光”。强度差 9.558，换版差 27.022，字外 414127 像素维持原底色，迟载字体差 22.535。看 `237/ID/late.png` 和 `final-390.png`，不适用正文回原文。 |
| icon-set-generator | [233](233.md) 233b S | `233b/final/compass.svg` 改西北至东南，独立重开，指针未碰外圈，另三枚像素不变。看 `233b/after/dark-390-compass.png`。 |
| ai-lights | [242](242.md) S | `242/amber/` 改琥珀色、540 ms。真实本地 Worker 取消 A、启动 B、补送 A 后仍为 B 待接收，最终 23 时最高 42 cm、潮差 41 cm。看 `242/grayscale-late.png`、`amber-result.png`、`proof.json`。 |

### 回放命令与反例

从实际安装目录启动。下列命令中 `<T>` 是 `<skill-dir>/tests`，`<F>` 是 `<T>/fixtures/visual-effects`，`<E>` 是 `<R>/start`。用已备且保留原许可的 three@0.177.0 目录、kubai-icons-static@0.36.0 的本地发布归档及其解压 package 目录。#233 核归档 SHA-512，#244 另核解包后的名称、版本和 MIT，三枚 SVG 与本地归档逐字节一致。#238、#239、#243 校验同版 Three、Pass.js 和许可。无这些依赖时不能把相应项记为已通过。

```text
python -X utf8 -u "<F>/replay_art.py" "<E>/algorithmic-art" "<R>/230"
python -X utf8 -u "<T>/replay_icons_233.py" "<E>/kubai-icons" "<R>/233a" --kubai "<kubai-tgz>"
python -X utf8 -u "<T>/replay_icons_233.py" "<E>/icon-set-generator" "<R>/233b"
python -X utf8 -u "<F>/replay_anatomy.py" "<E>/anatomy" "<R>/234"
python -X utf8 -u "<F>/replay_poster.py" "<E>/canvas-design" "<R>/235"
python -X utf8 -u "<T>/replay_pixel2motion.py" "<R>/236"
python -X utf8 -u "<F>/replay_shaders.py" "<E>/shader-dev" "<E>/liquid-metal" "<R>/237"
python -X utf8 -u "<T>/replay_beacon.py" "<three>" "<R>/238"
python -X utf8 -u "<T>/replay_scroll.py" "<three>" "<R>/239"
python -X utf8 -u "<F>/replay_pointer.py" "<R>/240"
python -X utf8 -u "<T>/replay_noctua_241.py" "<R>/241"
python -X utf8 -u "<T>/replay_lights.py" "<R>/242"
python -X utf8 -u "<T>/replay_integration.py" "<R>/243" --three "<three>"
python -X utf8 -u "<T>/replay_layout_244.py" "<R>/244" "<kubai-package>"
python -X utf8 -u "<T>/replay_identity_245.py" "<R>/245"
```

#236、#238–#243 自行从安装入口再起步。各脚本退出 0。以下补记操作、故障与释放，调用次数与采帧数据仅代表此次。

- #230 试停播、滚出返回、减动和手动倒一帧。输入 1000000 导出受阻，焦点回到种子，重置恢复。补测在加载前计数 setInterval 和 IntersectionObserver，播放中打开初始静帧，pagehide 后两者 1/1→0/0，返回 0/1，360 ms 无自动前进，见 `extra/tide.json`。#236 空格播放、拖时间轴、暂停、Home、连续重播、隐藏恢复、切减动、阻断脚本和重开。结束与离页待执行帧 0，无脚本显示原稿。另重开自绘帆船位图描摹件，见 `236/sail-reopened.png`。
- #237 两套 GLSL 的 0 秒和 12 秒差均为 0。暂停、复位、减动、离屏、重建、导出返回通过。离屏恢复平均差分别为 0、0.001。注入坏源码由真实编译器拒绝，另模拟无上下文、主动丢失、101 和 NaN，重试或重置回单画布。pagehide 两项各创建和删除 1 个程序、2 个着色器，金属字另有 1 张纹理创建并删除。
- #238 两路分别调材质和泛光、转回原视角，关层恢复原景。#239 试滚轮、点章、键盘、热点展开和页尾返回。两票均测静态、减动、隐藏、无 WebGL2、阻断 Pass.js、主动丢失上下文及恢复。两次销毁后改尺寸不重绘，滚动成品停在第 8 帧，绘制调用和纹理归零。#239 两版首载分别为 2023590 和 2023863 字节，静态及减动均为 14656。对照旧记录，十个请求文件统一换行后内容全同。HTML、CSS、watch.js 分别多 82、82、101 字节，起点清单另多 28，定制清单相同。见 `extra/eol.json`，未按协议或压缩后计量。
- #240 两项分别看 `240/ID-final-shots/{first,sweep,scroll,lost,390-active}.png`。快速反向不跨图连线，只有拖尾在扫动中段留痕。鼠标点边缘、键盘进入返回、触摸模拟滚动 225 px 后点按。减动、粗指针、无脚本及模拟不可用均保留原图。丢失上下文后重试成功。移出、隐藏、关闭和卸载停绘，实际离页程序和纹理为零，重挂仅一个监听和一张画布。
- #241 两项均输入 2 看错误，再改 1、预览和返回，检票台停绘。减动、强制色、关层、缺观察器和重开均可读。粒子另测 Canvas 2D 失败后重试、同种子首帧、快进限步和移除后画布归零。离屏和卸载再挂两轮，历史恢复前后绘制分别 18/18 和 9/9。#242 无效输入、缺 Worker、缺动画接口、重试、关光、减动、隐藏和卸载均已试。收尾无活动 Worker、对象 URL 或待播帧。故意破坏回调归属的 `242/wrong/` 仍通过源码检查，却把 A 的 210 cm 报给 B，见 `wrong.png`。
- #233 两组各四枚 SVG 分别在明暗主题、16/20/24 px、键盘与触摸模拟下打开并返回，对照 `before/` 和 `after/` 的 PNG 与 JSON。只改目标图形。无既定体系时优先 Kubai，实测同一 eye 的两个入口同步，减动下补量 1280、1440、390、320，见 `extra/eye-*.json`。已有体系按 #243 保留，缺图、缺包或不兼容先保留文字或原体系，指定原创独立交付。按 [0.36.0 选型](../references/effects/icons.md)，自有 SVG 渲染器取 Rust `kubai-icons`，Native Shell 接入选 `kubai-icons-nsh` 并核对宿主版本。这里只测 Web 静态包，未运行 Rust、NSH 或 React。

## #243 同一场景与既有项目

看 `243/evidence.json`、`243/screens/<阶段>/measurements.json` 和同目录截图。以 `243/original` 的 26 个文件及 10 个目录为基准。补核 `extra/chain.json`，#238 两份成品、#239 成品、#243 的 study、watch 和挂载副本的 lamp.js、beacon.js、still.svg 分别逐字节一致。sky 的 studio.js、work.js、still.svg 沿用 #237 起点。接入用原参数，独立定制版保留在各票目录。

| 阶段 | 观察、授权范围和结果 |
| --- | --- |
| audit、shell、internal | 只读看空单和图记再返回，树不变。首轮 `47768690` 与目录权限返修 `fe228b48` 的 shell 均只变 paper.css，遗漏契约更新。参观单宽 93→103，高 48。只改内部调整潮纹釉色 70→96→70，画面改变后恢复原清单字节。 |
| live | 先 `init --root . --add-modules effects,shaders,scenes`，只差主文档、备份及三个新模块。把首条引用改错，`validate --check-visual-modules --strict --root . --format json` 退出 1，指向 effects 的 `items[0].refs[0].module`。修回 shaders/vesper，三模块三记录无诊断，之后才改 index.html、加 mount.css 与 mount.js。挂载复验成功，原 Mooring 图标和 visit.js 不变。 |
| live、static、failure、reduced | G 的落日和场景分别为 608×507、638×496。图记从远望到潮纹，退出后 iframe 移除，焦点回到翻阅图记。静态和减动未加载 Three 或着色器。拦截两框文档后可读四章，解除并重载后恢复。键盘及 390 触摸模拟均可加入 BW-02，见材料和展位，返回并移出。 |
| undo、plain | 撤销后全树与原件一致，旧契约再验，保存的 BW-02 仍能读、移出和再加入。无原图标体系的副本先查 Kubai，未授权安装时用文字，原件未变。合成平台声明下仅 Tauri 的 content 副本有变，GPUI、NSH 未写。 |

[外壳精修返修](243.md#外壳精修返修)另用 `2846071a` 上的工作副本运行同一条 #243 命令。新证据中 `original → before_css` 仅主契约变化，`before_css → shell` 仅改入口样式。六个宽度均保留上述尺寸和原图标。实测键盘及触摸模拟打开、返回、焦点恢复。旧安装目录没有这份中间快照。

## 25 项逐条复测

界面按各自固定默认主题、DPR 1、字体就绪、初始滚动 0、同样内容与状态对照。先量 1280×800，保留 1440 和 390 截图，320 查页面横溢。检查台 800/801、纸张与校样 736/737 和 783/784、集成 900/901 加测切换或风险宽度。单栏笔记无切换、额外风险或指定宽度，未补平板。各作品另按对应报告的断点及输出尺寸复查。窄屏能滚到动作不等于动作在首屏。

只读阶段核目录和字节。检查台授权副本只改 DESIGN.md 和 arrange.css，保留原工单与操作。校样只在副本去掉再恢复请求身份检查，八个宽度的修前修后初始 PNG 逐字节一致。检查台看 `244/measurements.json`、`logs/244.err` 和 `244/{notes,before,after}-<宽>.png`，校样看 `logs/245.err` 与 `245/<状态>-<宽>.png`。下表“保留”和“修正”均限这些任务。

| 序 | 定位与保留依据 | 反例、复查或限度 |
| --- | --- | --- |
| 1 | 116×40 检查键用 8 px 圆角，大框仍 12 | 同一小按钮做胶囊会与分段混读。六个宽度已统一。 |
| 2 | 架位外角 12，内层四边距含边框为 4/4/8/4 | 原内角也为 12。改为横向左 8 右 4、纵向 8。圆章和明确令牌除外。 |
| 3 | 选中段保留 999 px | 状态标签与动作都做胶囊难分。去状态底，复看分段选中。 |
| 4 | 同为 Ready 的 Q16、Q21 对比 | 默认角 999/2→8/8。没有拿选中和未选中强求一致。 |
| 5 | 保留外距 20、键高 40、页头 64 和图形光学校正 | 说明孤立的 17 px 降至 4，不将常用刻度当白名单。 |
| 6 | 说明应归属本单 | 内外 17/4→4/16，复读 Q17 装订孔说明。 |
| 7 | 保留单层内距及输入焦点 | 原负外距和固定高 22 截断错误。对看 `before-390-error.png`、`after-390-error.png`，全文已换行。 |
| 8 | 笔记保留纸面留白，三条可见 | 检查台去 552 px 空区，首条检查键上沿 821.67→287.17，见下表。 |
| 9 | 眼形上移 1 px 仍保留 | 1280 标题、编号、说明左沿 316/316/328→316/316/316。 |
| 10 | 20 px 眼形、文字和命中区保留 | 同图也有线宽 1/3、间隔 2/12 的失衡。改为 1.75、8。另核 `244/kubai.png` 和 30b。 |
| 11 | 保留原生展开提示 | 子链接齐平改缩进 20 加引导线，Enter 可收放。 |
| 12 | 工单有统一比较轴，动作列保持一致 | 取消与架位库存同权的指令卡，先读核对要求。 |
| 13 | 校样保留彩色印版和一个校样动作 | 纸张页口号抢占资料区，只读报告，先找 Flax 水彩用纸。 |
| 14 | 纸名与价格不用全粗，靠字号分层 | 纸张页三个粗标题抢眼，先降低宣传标题权重，未改只读页。 |
| 15 | 校样文字位于独立实底 | 若跨亮纹理应先隔离。核初态及失败态，色值见下表。 |
| 16 | 价格标每批，末列右对齐 | `long-320.png` 负数、长值、小数未越界。压力值不能作真实报价。 |
| 17 | 保留契约紫蓝墨带与印版 | 纸张页 .promise 实为紫粉，2a 命中。去图后校样仍可走完。 |
| 18 | 印样色面指代油墨，单选点已可辨 | 无业务图标底色可验。避免给每行加无用途彩底，保留必要的对比底。 |
| 19 | 纸种可同轴比较，校样用行距分隔 | 宣传卡没有选择用途却与库存同权，建议优先移除宣传容器。 |
| 20 | 印版靠边界叠层，任务行无重影 | 厚影若压住相邻行应减弱。没有浮层深度样本，不外推。 |
| 21 | 单选点、状态和重试可脱色识别 | 旧 Reed 回复误报 8 美元。修后仍为 Checking Flax，再失败、重试和返回。 |
| 22 | 相同纸种与价格可复用 | 查阅应先呈现材料，展示可以先看印样。校样入口无需复制宣传区。 |
| 23 | 展览用印版，订单用数字与周期 | 勿给每行记录加印版。390 纸卡起点 643.48，查阅成本高于桌面。 |
| 24 | `orders.csv` 前两周 6+5、后两周 5+7，分别 11/14、12/14 | 99% 推荐与样本说明冲突，报 46a。截图单独不能证实来源。 |
| 25 | 两页 Georgia 与 serif 回退、用纸和价格一致 | 选 Flax 成功后返回仍选中且聚焦 Flax。查阅页无提交，不推断行为相同。 |

### 九项实屏记录与复测

| 项目 | 位置和实测证据 | 决定与同条件复测 |
| --- | --- | --- |
| 圆角 | 检查台 Q16/Q21、架位和圆章，见 1–4 | 修同角色和内角，保留显式选中段。320 到 1440 六宽同形。 |
| 间距 | Q17 空输入、说明，见 5–7 | 拉开工单间距。两次错误图均先把背景归零并聚焦输入框，修后整句可见，恢复实际滚动再退出。 |
| 对齐 | 检查台标题、子菜单、眼形及校样金额，见 9–11、16 | 调整正文与图文间距，保留图形光学校正。复查单号、图标和八宽长金额右边缘。 |
| 视觉重点 | 1440 检查台双提示，1280 校样按钮下沿 545.27 | 先展示要求和工单，保留印版。校样失败焦点转 Retry proof。 |
| 装饰 | `244/after-390-gray.png`、`245/mono-error-390.png` | 关影或去色关图后仍能读状态，静态印版无峰值帧。动态另对照粒子峰值及关停，操作未被遮挡。 |
| 信息密度 | Q16 首屏，`244/measurements.json` | 优先修 44b。1280、1440 完整工单 0→6，390、320 为 0→4。390 首键 y=974.34→446.34。笔记仍为三条。 |
| 色彩 | 复核两张 after-1280 的实色像素，见 `check.log` | 检查台墨/纸、酒红/纸、酒红/浅底分别 14.66、8.26、7.25∶1。校样墨/纸、纸/夜底 14.19、15.96∶1。保留文字与形状反馈，复走去色失败恢复。未覆盖每个瞬态。 |
| 多屏适配 | 800→801→800 筛选保持 Q17、Q19。校样 736/737 主键底 706.34/506.38 | 320 无页面横溢。纸张页 `paper-784.png` 的 Recommendations 局部 232 超过 206，783 可容纳。只读保留原件，建议移除无依据推荐后同宽再查。 |
| 产品辨识度 | 笔记查 awl、Q17 核孔、印样比用纸，见 22–25 | 保留术语、纸价和动作。awl 仅中 Pierce the sewing holes，清空复原。Q17 空值 Escape 或正确提交均回原键。Flax 重试得每批 12 美元，返回原项。 |

同状态看 `245/before-late-390.png`、`after-late-390.png` 与 `mono-error-390.png`。校样模拟器仅发本地事件。另以历史 `paper-390.png` 为唯一输入，独立重开 390×1374 长图，见 `extra/only.json`。只能看到三块宣传先于纸种、可见的价格及“99%”文字，不能据此确认视口高度、数据依据、作者、按键、焦点、异步回调或隐藏状态。输入目录只有这一份 PNG，前后 SHA-256 均为 `83262112b0165c86885631f58ff698394745ec8b43289c5868c7b8e0b891fc89`。文件及项目未改。

### 相关机械回归

实跑下列命令。最后一条把五个名称逐一代入 `<test>`，分别是 `test_integration_243`、`test_layout_244`、`test_spacing_gestalt_contract`、`test_da14_contract`、`test_visual_hierarchy_245`。

```text
node --test "<T>/slop_check.test.mjs"
node "<skill-dir>/scripts/slop_check.mjs" "<T>/fixtures/task-aware/print-shop" --design "<T>/fixtures/task-aware/print-shop/DESIGN.md" --json
python -X utf8 -u -m unittest discover -s "<T>" -p "<test>.py"
```

Node 87 项通过。30b 同屏 Kubai React 与 Lucide、Heroicons 与 Lucide 均命中。单库多入口、注释、文案不报，原生样例不进 Web 扫描。混库信号无法判断第 10 项的同图光学差异。第二条按预期退出 1，见 `logs/promise.out` 的 2a 和 74。Python 分别通过 3、1、6、7、1 项。扫描未发现的任务问题靠上述实操和看图核对。
