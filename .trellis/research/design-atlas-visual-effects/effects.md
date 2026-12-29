# 16 个视觉效果 Skill 的源码对照

## 阅读范围

2026-12-28 通过 Ego Browser 读取[原帖](https://x.com/ianneo_ai/status/2137406585421140017)，沿[作者回复](https://x.com/ianneo_ai/status/2137406591578304518)打开 [Topinspo Effects](https://www.topinspo.design/skills?category=Effects)。按帖中顺序匹配 16 个 GitHub 入口，9 个仓库各浅克隆一次，多入口仓库采用稀疏检出。逐一读取入口，抽查模板、脚本、许可证与引用。名称、文件 Git 对象和工作树均已核对。下面的左栏指向固定提交，右栏为 [#228](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/228) 的设计目标。按原序查[清单、成品与实测边界](../../../skills/development-workflows/design-atlas/reports/246.md)。

| 序 | 来源与主责 | 源码中值得借鉴的机制 | Atlas 的独立设计与反例 |
| ---: | --- | --- | --- |
| 1 | [algorithmic-art](https://github.com/anthropics/skills/blob/719bc4d770751e89b8937629f83a2f87bcdef070/skills/algorithmic-art/SKILL.md#L139-L209) · #230 | 用同一随机种子控制噪声和随机数，作品能重现。固定侧栏和宿主品牌只是演示外壳。 | 独立生成艺术保留可调参数、重置、导出与静态帧。同版本、种子、尺寸和采样时刻比较构图。拒绝强加宿主品牌或承诺异构 GPU 像素完全相同。 |
| 2 | [kubai-icons](https://github.com/kubai087/kubai-icons/blob/5db9e369e1a7f49594adef4860360eff8399870e/SKILL.md#L17-L63) · #233 | 分层、双色与线性图标有不同网格。检查静止、过渡中间帧、悬停和小尺寸，找接缝、偏心与遮挡。 | 同一功能在工具栏和菜单并排比光学重量、点按范围和焦点。触屏不依赖悬停。需要选库时执行[图标优先规则](#kubai-icons)。 |
| 3 | [anatomy](https://github.com/wheresryan22/anatomy/blob/1482e8469b0a9e0d8cc18ea2740a01423d29ae80/SKILL.md#L54-L78) · #234 | 先核实数字与因果，再让技术剖面承载解释。连线端点和交界处要在实际尺寸和放大后都看。 | 交付可编辑的剖面 SVG 和可读说明。放大查虚接和遮挡，交互版隐藏图形后也能顺序理解。缺参数用示意标注，研究论文生图提示词另走专门流程。 |
| 4 | [canvas-design](https://github.com/anthropics/skills/blob/719bc4d770751e89b8937629f83a2f87bcdef070/skills/canvas-design/SKILL.md#L100-L130) · #235 | 先定构图、边缘和留白，再精修输出。海报可以让文字退居其次。 | 独立海报给编辑源和 PNG 或 PDF，实际打开查裁切、字体替代和安全区。用于 UI 时不把价格、操作或正文烘进图片，字体许可另核。 |
| 5 | [shader-dev](https://github.com/MiniMax-AI/skills/blob/02853d885acb1abc157477ce00c4d98a8ed14a71/skills/shader-dev/SKILL.md#L143-L219) · #237 | 从症状分到 WebGL2 适配、着色器编译、缓冲及采样，再用坐标或中间结果定位故障。 | 交付可运行着色器和静帧。先查上下文、尺寸和编译，再独立观察中间输出。编译失败显示可操作诊断，静态回落不计 GPU 通过。 |
| 6 | [add-shader-cursor-trail](https://github.com/MengTo/Skills/blob/e822e1e038c94172ed35ecf986c81249795bb7a8/agent-skills/web-design/add-shader-cursor-trail/SKILL.md#L10-L34) · #240 | 先判细指针、可见、焦点与动态偏好，再加载重模块。追踪方式决定谁接收指针事件。 | 正文和链接优先，装饰不独占输入。验证真实命中和移动端无脚本首帧。拒绝强装依赖或照搬固定节点链。 |
| 7 | [threejs-shaders](https://github.com/CloudAI-X/threejs-skills/blob/9dd1234d3a3bbc23be6d0d46bce63c2962b940c6/skills/threejs-shaders/SKILL.md#L66-L118) · #238 | 区分材质管线、uniform 更新、输出色彩转换和 WebGPU 节点。 | 独立材质样例或获准的场景先识别渲染器和输出所有者，调一个参数复现偏色。避免逐帧重建材质或对同一输出重复转换。 |
| 8 | [build-threejs-scroll-worlds](https://github.com/MengTo/Skills/blob/e822e1e038c94172ed35ecf986c81249795bb7a8/agent-skills/web-design/build-threejs-scroll-worlds/SKILL.md#L172-L231) · #239 | 原生滚动映射可逆进度，语义章节和热点有对应 DOM。 | 实作连贯的交互式 3D 网页，验证接地、光影、正反滚动、键盘、页尾和返回。失去 3D 或减动仍有完整章节。不能锁滚轮或把滚轮增量当作进度。 |
| 9 | [threejs-postprocessing](https://github.com/CloudAI-X/threejs-skills/blob/9dd1234d3a3bbc23be6d0d46bce63c2962b940c6/skills/threejs-postprocessing/SKILL.md#L51-L90) · #238 | 独立检查渲染步骤、选择性泛光、最终输出和缓冲实际分辨率。 | 逐层关闭定位模糊或发灰，核对缩放后的成本。光效隔离在画面内，不能冲淡标题和焦点，不能用示例取代目标机测量。 |
| 10 | [shaders-cursor-ripples](https://github.com/MengTo/Skills/blob/e822e1e038c94172ed35ecf986c81249795bb7a8/agent-skills/web-design/shaders-cursor-ripples/SKILL.md#L106-L150) · #240 | 原图保留语义与裁切，增强层就绪后接管表现，避免双重追踪和重复画布。 | 静态、就绪、失效三态同裁切。扫过边缘再点链接。核实全局事件假设，拒绝默认遥测、双重遮罩和只测 API 存在。 |
| 11 | [pixel2motion](https://github.com/nolangz/pixel2motion/blob/ac0077c429d44b415ad16fe8ab463f892d00d413/SKILL.md#L227-L249) · #236 | 拆分标志的语义部件，比较过程帧和受认可的末帧。面积重合不能证明曲线质量。 | 用自有或获准标志制作可中断的网页动标。原尺寸查边缘、静态回落、过场跳动和循环接缝。保留品牌形状，不自动加声或输出视频。 |
| 12 | [holo](https://github.com/arla6ka/design.how/blob/1ce5304466db2ba47a7a7524603e86df77c702bd/vault/holo/skill/SKILL.md#L30-L38) · #241 | 卡体和箔层响应有相对滞后，印刷内容单独分层，减动可放平。示例空闲时会自漂移。 | 只让允许的画面倾斜，身份信息和操作保持稳定。离开归位、触屏可直接读；不采用常驻漂移或整页彩虹高光。 |
| 13 | [ambient-section-particles](https://github.com/MengTo/Skills/blob/e822e1e038c94172ed35ecf986c81249795bb7a8/agent-skills/web-design/ambient-section-particles/SKILL.md#L38-L80) · #241 | 按区域分层，按时间步长更新，长暂停限步，离屏和卸载释放资源。 | 按实际成本选渲染方式，固定种子对照密度。切后台再返回不爆发、离屏停绘。粒子数建议不作为跨设备门槛。 |
| 14 | [liquid-metal](https://github.com/arla6ka/design.how/blob/1ce5304466db2ba47a7a7524603e86df77c702bd/vault/liquid-metal/skill/SKILL.md#L28-L38) · #237 | 用字形高度场表现反射，字词、字体或尺寸变化才重建，减动可停在一帧。 | 真实标题保留文本与层级，测试中文、字体晚到、缩放、无 GPU 和减动。禁把关键数字、长文或按钮标签变成不可读材质。 |
| 15 | [icon-set-generator](https://github.com/jezweb/claude-skills/blob/1260fa7439b36b18dbf16648ccc7fb44783f6c23/plugins/design-assets/skills/icon-set-generator/SKILL.md#L119-L175) · #233 | 同一图标组统一网格、描边和留边，圆形与复杂轮廓要做光学校正，预览实际大小、放大和暗底。 | 为缺失图标生成可编辑 SVG 和整组预览。接入项目时沿用已有风格，按同角色同状态检查文字间距、可访问名称和选中态。 |
| 16 | [ai-lights](https://github.com/arla6ka/design.how/blob/1ce5304466db2ba47a7a7524603e86df77c702bd/vault/ai-lights/skill/SKILL.md#L10-L35) · #242 | 示例用一组节拍编排边光、内容和形变。轮播与实际任务进度无关。 | 用当前请求驱动语义状态和一次性反馈。关光、断网、取消、失败重试及旧回调到达后检查状态和操作。不能让灯光代替进度。 |

## 容易误用的四处细节

1. **边光与进度**　[引擎](https://github.com/arla6ka/design.how/blob/1ce5304466db2ba47a7a7524603e86df77c702bd/vault/ai-lights/skill/assets/template/engine.ts#L38-L70)用随机色相和计时器发起下一次脉冲，[组件](https://github.com/arla6ka/design.how/blob/1ce5304466db2ba47a7a7524603e86df77c702bd/vault/ai-lights/skill/assets/template/card.tsx#L100-L115)把展示卡放在辅助技术树之外。这适合循环展示。真实产品里先由请求标识决定状态归属，再让边光响应。仅视觉层隐藏，取消、错误和重试保持可读。用[旧回调对照](probes.md#取消后到达的回调)复查。
2. **拖尾与水波**　[拖尾的第 5 步](https://github.com/MengTo/Skills/blob/e822e1e038c94172ed35ecf986c81249795bb7a8/agent-skills/web-design/add-shader-cursor-trail/SKILL.md#L14-L18)先确认输入来自哪一层。[水波的第 111 行](https://github.com/MengTo/Skills/blob/e822e1e038c94172ed35ecf986c81249795bb7a8/agent-skills/web-design/shaders-cursor-ripples/SKILL.md#L106-L114)假设库已监听全局事件。将其中一句全局化会造成不跟手或遮挡。Atlas 先保持内容可点，再用实际链接测试局部或全局输入。没有可行路径就保留原图。
3. **材质与后处理**　[材质输出](https://github.com/CloudAI-X/threejs-skills/blob/9dd1234d3a3bbc23be6d0d46bce63c2962b940c6/skills/threejs-shaders/SKILL.md#L76-L87)和[合成输出](https://github.com/CloudAI-X/threejs-skills/blob/9dd1234d3a3bbc23be6d0d46bce63c2962b940c6/skills/threejs-postprocessing/SKILL.md#L51-L61)各自讨论不同路径。已有最终输出步骤时先核对是否执行了重复转换。可固定镜头、光线、输入色与视口，分别关掉材质和画面处理。独立开关让偏色问题可以定位。
4. **可重放与静止**　[种子初始化](https://github.com/anthropics/skills/blob/719bc4d770751e89b8937629f83a2f87bcdef070/skills/algorithmic-art/templates/generator_template.js#L41-L57)同时固定两种噪声来源。[全息卡的帧调度](https://github.com/arla6ka/design.how/blob/1ce5304466db2ba47a7a7524603e86df77c702bd/vault/holo/skill/assets/template/tilt.ts#L50-L78)允许未触碰时继续漂移。前者还需固定采样时刻、尺寸和运行条件。后者移入产品时要重新决定何时停止，展示循环不能直接套给工作台。

## 来源、去重与信任边界

按仓库和入口路径归并。内部样式子入口、语言镜像和同仓的演示不另计。GitHub 查询时这 9 个仓库均未归档，未被标记为 fork。下表日期为克隆的提交日，星数只表示查询时的仓库关注度。许可为本次看到的文件标识，不推定字体、标志、演示图片或其依赖可以再分发。

| 仓库 | 固定提交 | 提交日 | 指定入口 | GitHub 星数 | 许可线索 |
| --- | --- | --- | ---: | ---: | --- |
| anthropics/skills | [719bc4d7](https://github.com/anthropics/skills/tree/719bc4d770751e89b8937629f83a2f87bcdef070) | 2026-12-22 | 2 | 213,032 | 两个入口各有 Apache-2.0 文件 |
| kubai087/kubai-icons | [5db9e369](https://github.com/kubai087/kubai-icons/tree/5db9e369e1a7f49594adef4860360eff8399870e) | 2026-12-28 | 1 | 2,432 | [图标与常规包 MIT，另有分项许可](https://github.com/kubai087/kubai-icons/blob/36e20347985596e43e062bcfbe90c250aa62b98b/LICENSING.md) |
| wheresryan22/anatomy | [1482e846](https://github.com/wheresryan22/anatomy/tree/1482e8469b0a9e0d8cc18ea2740a01423d29ae80) | 2026-10-18 | 1 | 33,348 | MIT |
| MiniMax-AI/skills | [02853d88](https://github.com/MiniMax-AI/skills/tree/02853d885acb1abc157477ce00c4d98a8ed14a71) | 2026-11-10 | 1 | 14,036 | MIT |
| MengTo/Skills | [e822e1e0](https://github.com/MengTo/Skills/tree/e822e1e038c94172ed35ecf986c81249795bb7a8) | 2026-12-21 | 4 | 14,452 | MIT |
| CloudAI-X/threejs-skills | [9dd1234d](https://github.com/CloudAI-X/threejs-skills/tree/9dd1234d3a3bbc23be6d0d46bce63c2962b940c6) | 2026-12-23 | 2 | 5,792 | MIT |
| nolangz/pixel2motion | [ac0077c4](https://github.com/nolangz/pixel2motion/tree/ac0077c429d44b415ad16fe8ab463f892d00d413) | 2026-12-24 | 1 | 2,839 | MIT |
| arla6ka/design.how | [1ce53044](https://github.com/arla6ka/design.how/tree/1ce5304466db2ba47a7a7524603e86df77c702bd) | 2026-11-17 | 3 | 728 | MIT |
| jezweb/claude-skills | [1260fa74](https://github.com/jezweb/claude-skills/tree/1260fa7439b36b18dbf16648ccc7fb44783f6c23) | 2026-10-09 | 1 | 1,164 | MIT |

- **区分库与创作工具**　允许优先选用下文的图标库。图标创作教程与起步样例由项目独立编写，维持不移植外部 Skill 的边界。其他项目也不直接复制模板、着色器、字体或品牌身份。
- **依赖和动作**　有的来源要求安装库、复制目录、启动浏览器、执行导出脚本或接入远程依赖。pixel2motion 还有按需声音流程。这些都不是本次研究授权的执行步骤。克隆没有安装、启用或运行第三方 Skill。未对全部仓库做供应链审计。
- **区分证据**　本次确认了源码行为线索及入口来源。没有运行这 16 个上游示例，没有核实演示帧率、交互流畅度或所有后端兼容性。后续验收的是本项目原创作品。

## Kubai Icons

**用户确认的选型规则（2026-12-28，[#233 已实施](../../../skills/development-workflows/design-atlas/reports/233.md)）**　Design Atlas 在产品界面、项目接入和独立作品中需要选图标时，优先使用 **Kubai Icons 图标库**。先看用户指定、项目设计契约与实际依赖。没有冲突且平台可用，先匹配该库现成图标。已统一使用其他图标体系的项目保留原体系，不默换或混用。缺图、平台不兼容、离线缺包或要求原创时，说明原因并沿用已有体系或提供同风格原创静态 SVG。优先选择不等于授权安装、联网或替换。只读审查只说明取舍。

核验对象为[上游最新发布 0.36.0](https://github.com/kubai087/kubai-icons/releases/tag/kubai-icons%400.36.0)，标签指向 `36e20347985596e43e062bcfbe90c250aa62b98b`。在 crates.io 核对两包均为未撤回的最新稳定版，按注册表校验和核对发布包，在内存中检查其清单和生成文件。此前浅克隆的两份包清单、README、许可证、NSH 导出清单和分项许可共八个文件的 Git 对象与发布提交一致。

| 目标 | 入口与已核实能力 | 使用时的边界 |
| --- | --- | --- |
| Web 与静态导出 | [库和各框架包](https://github.com/kubai087/kubai-icons/blob/36e20347985596e43e062bcfbe90c250aa62b98b/LICENSING.md#the-icons-mit) | 沿用宿主框架与锁定版本。一个图标组统一视觉语言，装饰隐藏语义，图标按钮由宿主提供名称和焦点。 |
| Rust | [kubai-icons 0.36.0](https://crates.io/crates/kubai-icons/0.36.0) · [用法与限制](https://github.com/kubai087/kubai-icons/blob/36e20347985596e43e062bcfbe90c250aa62b98b/packages/rust/README.md) | Rust 1.82 起。输出静态或指定时刻的 SVG，宿主负责绘制。核对遮罩、重复实例 ID、线条与停帧。不能推定特定 GPUI 渲染器已验证。 |
| Native Shell | [kubai-icons-nsh 0.36.0](https://crates.io/crates/kubai-icons-nsh/0.36.0) · [清单](https://github.com/kubai087/kubai-icons/blob/36e20347985596e43e062bcfbe90c250aa62b98b/packages/nsh/Cargo.toml) · [Rust 与 TSX](https://github.com/kubai087/kubai-icons/blob/36e20347985596e43e062bcfbe90c250aa62b98b/packages/nsh/README.md) | Rust 1.97 起，nsh-core ≥0.11，清单记录上游测试版 0.11.1。Rust 与 TSX 使用原生矢量路径。核对了三个 TSX 导出及对应文件，勿混淆 NSGo、同名 Shell 或 WebView。 |

两个包都有线性、双色、分层与悬停支持。核对[分项许可](https://github.com/kubai087/kubai-icons/blob/36e20347985596e43e062bcfbe90c250aa62b98b/LICENSING.md)及随包许可、第三方声明。图标和两个 crate 标注 MIT，创作 Skill、风格引擎和网站另有条款。不能把整个仓库当成 MIT 资源。以上为发布与源码证据，未编译或运行 Rust、NSH 应用，不锁定未来版本。

[返回研究与子单](prior-art-research.md)
