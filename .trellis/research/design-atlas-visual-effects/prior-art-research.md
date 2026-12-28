# Design Atlas · 独立视觉创作与实屏去模板味验收

## 当前结论

2026-12-28，Grilling 已确认范围与验收方式。[#228](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/228) 及 18 张子单已创建并回读，均为开放状态。**本轮完成研究与立项，尚未实现这些能力。** 以 [2e9ae968](https://github.com/bahayonghang/my-ai-cli-toolkit/tree/2e9ae968b7aceb97d548050ca423e216f6f74d79) 的 1.0.0 为基线，Skill 子树为 `10a456df209c907a7d4cd1a8357a4ba9946bf32d`。本次不改版本，不发布产品。

- **按交付物分流。** 同一入口可按需直接创作独立作品（Standalone Artwork），覆盖 16 项中的图标、技术剖面、海报、生成艺术、网页动标、着色器、交互式 3D 网页和局部效果。交付编辑源、预览和对应成品。只审查宿主 UI 时守住嵌入边界，明确要求才能修改内部。通用建模、游戏、电影渲染、视频、音频和忠实复刻不纳入。
- **设计契约与命令同时扩展。** 按 [ADR-0015](../../../docs/adr/0015-standalone-artwork-and-visual-modules.md) 规划 1+8、离线效果查询和显式起步命令。独立作品自成目录，获准加入项目才挂载。老项目无需迁移。保留现有 206 条可见设计（含历史替代项共 207）、30 项规范、既有检测与历史评测。
- **决定是否保留效果。** 用户任务、内容和品牌可以支持有辨识度的效果。关光后任务状态仍必须清楚。25 条逐项进已有判断流程，配允许保留和应当修正的对照。可运行网页实际检查九项，桌面和窄屏默认留证，布局切换、存在风险或用户要求时增加平板。原生按真实窗口，纯审查不自动动手。
- **图标选型。** 新选库时优先使用 [Kubai Icons](effects.md#kubai-icons)。与用户指定、已有统一图标体系或平台约束冲突时保留适合项目的方案并说明依据。库的使用授权与独立原创要求分开验证。
- **交付证据。** 16 个入口逐项查成品。七类作品加 UI、集成和排除共十类，每类中文与英文各一题，基线和候选分别在新会话完成，合计 20 对、40 次独立会话。真实模型、实屏、机械检查和缺证单列。该方案已确认，尚未执行对照。

| 实施时要回答的问题 | 对照材料 |
| --- | --- |
| 16 个来源各自做了什么，哪些做法要改 | [固定提交、机制、反例与许可边界](effects.md) |
| 25 条和 9 项该放到哪项判断，有哪些例外 | [逐条检查与实屏复测](checks.md) |
| 旧版触发、历史用例和零扫描发现能说明什么 | [22 条自然请求与回调试验](probes.md) |

## 与已交付功能的差异

[#191](../design-atlas-191/prior-art-research.md) 已有局部效果和桌面材质，[#206](../design-atlas-206/prior-art-research.md) 已把规范参考与设计条目分开。[#218 的立项记录](../design-atlas-anti-slop/prior-art-research.md)保留当时快照，现状以[交付索引](../../../skills/development-workflows/design-atlas/reports/227.md)为准。三份前置 Spec 都已关闭。当前的[局部效果](../../../skills/development-workflows/design-atlas/references/craft-polish.md#local-visual-effects)已经要求静态路径、焦点预算、减动和停绘。[#201](../../../skills/development-workflows/design-atlas/reports/201.md)的边光对照能支撑一部分做法，不能证明新作品的可用性。

**为何单独处理独立创作**　要求“制作一个交互式 3D 展厅”时，用户需要能运行的场景。要求“检查带展厅的产品页是否能用”时，改灯光会越界。只改入口关键词会同时破坏两条路径。先按交付物和写入范围分流，再加载所需资料。查资料、只审查、新建独立作品、集成产品分别验证其真实文件变化。

**为何拓展契约**　目前[命令契约](../../spec/backend/skill-helper-command-contracts.md)会拒绝 shaders 与 scenes。现状下 validate 对模块主要查路径和存在性，CSS 漂移不能证实着色器编译成功。[#231](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/231) 负责实际新建和增量接入，[#232](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/232) 负责内容与引用。实施时同步现有规则主文档，不能先把未来能力写成已上线。

| 责任 | 会员展览网页示例 | 检查失败时的动作 |
| --- | --- | --- |
| effects | 展品选中时做一次局部强调，指向指定材质。选择、错误和撤销由应用状态拥有 | 关闭表现层，保留清楚的选中、错误与操作 |
| shaders | 明确后端、纹理来源、参数范围和谁执行最终色彩转换 | 报告编译或资源故障，恢复原图。静态通过不能写 GPU 通过 |
| scenes | 记录展示对象、相机、章节、资源预算和可读的 DOM 路径 | 保留顺序、详情链接与返回位置，不锁滚动 |
| 已有模块 | 图标归 icons，时序归 motion，行为归 interaction，路由与组件各自引用 | 找到一个主责位置改动，重验引用与实际交互 |

已确认的接口由 [#230](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/230) 至 [#232](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/232) 实施。以下均为待交付接口。

| 场景 | 命令或格式 | 验收重点 |
| --- | --- | --- |
| 查询与起步 | `effects list`、`effects search <词>`、`effects show <id>`、`effects scaffold <id> --out <新目录>` | 查询只读。以同一份分项清单判断可用性，写入仅限新目录。 |
| 既有项目 | `init --add-modules <列表> --root <项目>` | 逗号分隔，只增补已授权内容。核查链接、目录越界、大小写冲突、部分失败与恢复。 |
| 挂载后校验 | `validate --check-visual-modules` | 三个新模块各自在 Markdown 中保存版本化 JSON，校验标识、带类型引用、单位、来源与退路。零覆盖单列。 |

CLI 不联网、不代装库、不执行外部模板。独立作品可用核实版本和许可的开源库，标清本地前提。项目改造默认复用现有依赖。保留旧版正常调用的输出与退出语义，仅将原先拒绝的三个新规范名纳入支持范围。

## qiaomu-meta-skill 2.8.1 分析

沿用 [Library 交接](../../../skills/development-workflows/design-atlas/reports/creation-handoff.md)。本次查阅第一帖、[第二帖](https://x.com/jedeeai/status/2137436091401802083)及作者推荐来源，另用严格模式查 [skills.sh](https://skills.sh/) 与 [SkillsMP](https://skillsmp.com/)。Windows 进程显式解析已安装的 npx.cmd。两套目录的三组查询全部成功，按仓库和 Skill 身份初步合并为 302 组，入选项再查实际路径和提交。没有合并镜像、翻译或同一仓库的安装量。

| 搜索意图 | skills.sh | SkillsMP |
| --- | ---: | ---: |
| visual effects web | 97 | 7 |
| shader animation | 95 | 8 |
| anti slop ui | 89 | 10 |

原帖优先于目录热度。16 项按规范仓库和入口名精确匹配时，仅 threejs-postprocessing 命中本次候选表，skills.sh 为 45,800 次安装。缺失不等于零。额外核读以下三个机制互补的入口。数字为 2026-12-28 查询快照。三者均未归档，未标记为 fork。未取得入选项的 SkillsMP 对应星数或用户评分（rating evidence unavailable）。GitHub 仓库星数、安装量和质量分开记录。

| 入口 | 安装量 / GitHub 星数 | 推送日和许可线索 | 采纳与拒绝 |
| --- | ---: | --- | --- |
| [impeccable](https://github.com/pbakaus/impeccable/blob/4216d6b1d942f86182a098b63badabaff4019138/.agents/skills/impeccable/SKILL.md#L27-L35) | 516,299 / 132,035 | 12-28 · Apache-2.0 | 区分展示、操作、阅读和体验，按页面任务选择强度。不引入外部启动器、升级或额外项目扫描。 |
| [antislop-ui](https://github.com/miqdadbadjuber/anti-slop/blob/52d3fb00f8a7b66d34e0fdafd381920914e59c41/skills/antislop-ui/SKILL.md#L12-L41) | 16,000 / 11,991 | 12-28 · MIT | 症状、影响和修法有助定位。补保留例子，不照搬固定玻璃数量、全局禁令或第二套门禁。 |
| [shader-glsl](https://github.com/iart-ai/webgl-animation-skills/blob/e4430a8537dbc7427941ba717a6af4b5e9ca8d32/skills/shader-glsl/SKILL.md#L143-L164) | 5,200 / 101 | 12-08 · MIT | 固定时间或进度检查中间帧，约束渲染分辨率。拒绝默认依赖远端 CDN 和无条件逐帧绘制。 |

### 贡献与证据等级

- **保留**　一个可发现入口，问题驱动的按需阅读，已有检查编号、授权、依赖、原生平台与真实数据约束。基线的描述、正文和接口提示分别使用 1015、11975 和 1005 个字符，接近严格小于 1020、12000、1024 的限制。压缩重复引导，避免把 16 套教学塞进入口。
- **改造**　把来源中的设计判断写成独立说明，固定输入和失败恢复进入测试，通用机制才提升为共享规则。把开关、渲染失败、任务结束与读者偏好分开。后端专用处理留在按需资料。
- **拒绝**　不导入 16 份包，不克隆品牌外壳，不把素材、音轨或外部脚本带入安装目录。不改用户全局规则，不按颜色或组件计数评分。不能以旧报告、演示录像或脚手架代替成品。
- **新增设计**　同一来源可作为独立创作起点或页面增强，按任务决定谁能写入。用一份作品验证多项技术但保留独立开关。以取消后旧回调重启边光为反例，串联视觉决策和产品状态。此为设计优势假设。
- **已验证的范围**　来源和提交、基线脚本表现、旧回调最小实验、GitHub 拆单及依赖可核实。尚无新版本模型、设备及用户偏好方面的优势证据。实施时同步入口、接口、文档、触发、Skill IR、安装和输出报告，按入口、行为和真实成品分别评估。

## 修订依据

2026-12-28，使用 tickets-review 和 AGY 的 Gemini 4 Neon（xhigh）审阅父单与全部子单。对照当前实现、测试、历史样本和实际命令后，将审阅资料缺失与产品缺口分开处理。修订前结论为 0 项阻断、11 项应修、1 项提示，含用户追加的 Kubai 优先规则。

- [#229](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/229) 附 16 项有序来源及提交，负责入口压缩、历史保留和中英路由。起步作品各自登记，分票留证，避免并行改写一份清单。
- [#233](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/233) 维护产品选库和原创两条路径。基线 30b 检查能检出 Heroicons 与 Lucide 混用，却漏掉 Kubai React 与 Lucide。由 [#244](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/244) 在同一检查补齐，也由该单负责九项实屏格式和按风险加测平板。两组逐项对照见 [checks.md](checks.md)。
- [#243](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/243) 用同一 Web 项目检查授权、回退和原生边界。[#246](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/246) 复用 [#227 的隔离安装先例](../../../skills/development-workflows/design-atlas/reports/227-models.md)做真实对照，核心缺证时保留开放。评审模型的回执不计入作品实测。

## 交付图

[#228](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/228) 下共 18 张子单、25 条直接阻塞边和 78 项验收条件。父单使用 `enhancement` 追踪进度，18 张子单保留 `ready-for-agent`。首批可开始 [#229](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/229)、[#231](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/231)、[#244](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/244)、[#245](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/245)。独立作品不依赖项目契约改造。最后一张通过传递依赖覆盖其余 17 张。

| 子单 | 可验收的交付 | 直接前置 | 用户故事 |
| --- | --- | --- | --- |
| [#229](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/229) | 离线查找 16 种视觉做法，区分创作、嵌入和审查 | 无 | 1、2、23、24 |
| [#230](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/230) | 从新目录起步，生成可复现的种子艺术作品 | #229 | 2–4、23 |
| [#231](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/231) | 为新旧项目安全挂载 1+8 设计契约模块 | 无 | 5、6、24 |
| [#232](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/232) | 在 validate 中检查效果、着色器和场景的引用与降级 | #231 | 5–7、24 |
| [#233](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/233) | 生成可编辑的成组 SVG 图标并校准小尺寸表现 | #230 | 3、8、19 |
| [#234](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/234) | 制作有事实依据、可编辑的技术剖面图 | #230 | 3、9、21 |
| [#235](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/235) | 交付可编辑海报和实际重开的 PNG 或 PDF | #230 | 3、10、21 |
| [#236](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/236) | 用授权标志制作可中断、末帧可核对的网页动标 | #230 | 3、11、21 |
| [#237](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/237) | 运行可调着色器和液态金属字，检查失效与回退 | #230 | 3、12、23 |
| [#238](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/238) | 制作同一 Three.js 场景中的自定义材质与可切换后处理 | #230 | 3、13、23 |
| [#239](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/239) | 把同一场景做成可往返、可跳转的交互式 3D 网页 | #238 | 3、14、23 |
| [#240](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/240) | 验证指针拖尾和图片水波不会拦截链接 | #230 | 3、15、22 |
| [#241](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/241) | 控制全息卡与局部粒子的作用范围、减动和停绘 | #230 | 3、16、22 |
| [#242](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/242) | 让 Agent 边光跟随真实请求，覆盖取消、失败和重试 | #230 | 3、17、20、22 |
| [#243](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/243) | 将独立作品接入已有项目，验证三模块协作与回退 | #232、#237、#239 | 2、5–7、12–14、18、24 |
| [#244](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/244) | 用同角色实屏对照诊断圆角、间距和布局（1–12） | 无 | 19、22、24 |
| [#245](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/245) | 核验层级、装饰、非颜色状态和产品辨识度（13–25） | 无 | 17、20–22、24 |
| [#246](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/246) | 逐项验收 16 个成品、25 条规范、九项实屏检查及安装回归 | #233、#234、#235、#236、#240、#241、#242、#243、#244、#245 | 1–24 |

本表记录创建时的关系。实时状态以 GitHub 原生父子和阻塞关系为准。实施验证应使用仓库候选提交隔离安装，在真实会话中记录实际加载路径，不能用同名全局副本推断。
