# Design Atlas · 设计规范索引与排版诊断研究

## 当前结论

**2026-12-28 规划与交付对照。** 在 [1.0.0 基线 911ecd16](https://github.com/bahayonghang/my-ai-cli-toolkit/tree/911ecd163cdaf6a1ff1bf5f3c2cc8af074e025ef) 上审计。经 Grilling 确认，规划阶段交付研究和 GitHub [#206](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/206) 及其 11 张子单。保留 206 个可见设计，新增能力在原 Skill 内按需访问。随后在原入口实现了[离线规范](../../../skills/development-workflows/design-atlas/references/systems.md)与四个排版样例。旧目录、安装器和版本不变。各故事的验收结果及限制见[安装复核](../../../skills/development-workflows/design-atlas/reports/217.md)。

- **规范选择**　[Topinspo 的 30 项](https://www.topinspo.design/systems) 包含平台指南、产品与组件系统、品牌及公共服务。10 个主体有同品牌条目，Material 另有通用风格，余 19 个缺直接关联。30 个全名中仅 6 个在现有搜索里有文本命中。详见[逐项来源、目录关联和采用建议](systems.md)。
- **排版**　[Cuvii](https://cuvii.dev/notes/zh/typography/) 的价值主要体现在改变一个因素后重新观察。现有排版规则已覆盖不少原则，新工作集中在视觉字号、中文断行、密集层级与字体加载四条可操作的诊断路径。
- **范围**　独立只读的 `systems` 支持中英检索、按场景筛选和比较。规范仅作有出处的参考。选择和应用设计语言条目的权限保持原状。关系定义见[领域词表](../../../GLOSSARY.md)和 [ADR 0014](../../../docs/adr/0014-design-system-references.md)。
- **验收**　核对用户可见的 CLI 结果、模型输出与可操作样例。只有原生行为改变时实测对应核心路径。此次网站阅读和基线复查不能替代候选实现验收。
- **字体预算（2026-12-28 用户确认，[实测与边界记录](../../../skills/development-workflows/design-atlas/reports/216.md)）**　[#216](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/216) 两项分别验收，均须通过。A 用真实浏览器冷缓存按页面语言实测首载字体传输，保留实际字节数，无须恰好命中边界。B 用确定性输入独立验证同一预算判定，204800 B 通过、204801 B 超限。[#217](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/217) 分别复核实测记录和边界测试结果，二者不能互替。

## 问题从哪里来

[目录](../../../skills/development-workflows/design-atlas/assets/catalog/index.json)有 84 个品牌、71 种风格、50 个主题和 1 个场景，含已被替代项共 207 条。品牌中 74 条为 stitch，10 条为 legacy。后者也有正文排版规则，例如 [Spotify](../../../skills/development-workflows/design-atlas/assets/catalog/brands/spotify.md)。格式差异不足以认定缺少排版建议。

[品牌边界](../../../skills/development-workflows/design-atlas/references/brand-boundary.md)说明来源以网站视觉为主。[搜索与解析](../../../skills/development-workflows/design-atlas/scripts/design_catalog.py)分别使用字段子串匹配、精确 ID 或唯一 slug。[资源指纹](../../../skills/development-workflows/design-atlas/tests/_contract_helpers.py)还保护整个目录。若直接增加品牌别名，会混淆三件事。

| 用户请求 | 现有证据 | 新行为应怎样选择 |
|---|---|---|
| 让 Mac 窗口支持常用命令 | [Apple 条目](../../../skills/development-workflows/design-atlas/assets/catalog/brands/apple.md)描述网站外观 | 查 [macOS HIG](https://developer.apple.com/design/human-interface-guidelines/designing-for-macos)，从键盘、菜单和窗口恢复检查入手。无需换肤 |
| 比较 Carbon 报表与 Garden 的保存失败提示 | [IBM](../../../skills/development-workflows/design-atlas/assets/catalog/brands/ibm.md)明确提到 Carbon，[Garden](../../../skills/development-workflows/design-atlas/assets/catalog/themes/garden.md)是园艺出版主题 | 比较数据表达和错误恢复这两个任务。保留已有产品色板，给出复测步骤 |
| 新 MongoDB 功能是否选择 LeafyGreen | [MongoDB 官网风格](../../../skills/development-workflows/design-atlas/assets/catalog/brands/mongodb.md)不能说明组件系统维护状态 | [官方提示](https://www.mongodb.design/)已进入维护模式，指引新功能查 Via。旧项目仍可查询，禁止自动迁移 |
| 给图片流使用 Pinterest 的精确间距 | [Gestalt 首页](https://gestalt.pinterest.systems/)只支持对公开范围的判断 | 本次 Foundations 指向内部登录。参数标为未验证，优先使用项目已有间距进行对照 |

[Primer](https://primer.style/) 本身就将产品、品牌和品牌工具分开。Wise 的 [Direction](https://wise.design/direction) 可读，但其 Docs 入口带锁。品牌资料只支持公开范围内的判断。可迁移的方法、需要额外证据的行为和禁止复制的素材分别表达。

## 排版逐节取舍

基线以[排版指南](../../../skills/development-workflows/design-atlas/references/typography-system.md)、[层级指南](../../../skills/development-workflows/design-atlas/references/information-hierarchy.md)和 [ADR 0012](../../../docs/adr/0012-typography-system-cjk-orphan-binding-validate-and-da14-gate.md)为准。下表左列链接定位到 [Cuvii 的章节](https://cuvii.dev/notes/zh/typography/)。右列保留规划时的验收动作，执行结果按上方验收记录查阅。

| 章节 | 已有能力 | 需要补的判断和反例 | 验收 |
|---|---|---|---|
| [排版与层级](https://cuvii.dev/notes/zh/typography/#排版与层级) | 亲密性、节奏和主次关系 | 先固定字号、字重和颜色，仅调整组内外间距。必要的分隔和语义结构仍保留 | [#215](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/215) 看标题是否仍明确归属 |
| [间距与阅读](https://cuvii.dev/notes/zh/typography/#间距与阅读) | 中英文行宽与行高已有区间 | 区分 0 字宽与表意文字度量，核实字体缺字回退。行宽变化后检查降部裁切、行间空白和扫读 | [#215](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/215) 窄中宽、200% 和文字间距覆盖 |
| [段落排版](https://cuvii.dev/notes/zh/typography/#段落排版) | 短标题平衡、正文渐进优化、防孤字 | 检查上一行造成的大空隙。固定短语只保护必要部分，动态文本优先自然换行 | [#214](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/214) 改一个断点后复查后续整段 |
| [挑选字体](https://cuvii.dev/notes/zh/typography/#挑选字体) | 已查 Il1、O0、rn 与 m，字体许可和真实字重 | 在实际字号、语言和控件中比较字形。展示样张的偏好不能直接决定正文字体 | [#213](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/213) 代码、数字、汉字和缺字回退 |
| [字号与视觉大小](https://cuvii.dev/notes/zh/typography/#字号与视觉大小) | 已提 x 字高和混排基线 | 加入行内代码与正文的光学对照。拉丁 x 字高不能代表汉字字面，也不能保证等宽 | [#213](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/213) 校准前后核对行盒、换行和复制值 |
| [中英混排](https://cuvii.dev/notes/zh/typography/#中英混排) | 语言及方向、局部单位绑定、渐进自动间距 | 全角句号影响视觉重心时，先确认短标题、方向与实际字体。避免固定负偏移、双重间距和改写原文 | [#214](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/214) 320、390 和宽容器，含 URL、单位、双向文本 |
| [字号体系](https://cuvii.dev/notes/zh/typography/#字号体系) | 按密度选比例，已有页面保留例外 | 分辨标签、日志、标题和长回答的任务。案例里的细字阶不能降低 14px 正文下限，也不能覆盖原生字重约束 | [#215](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/215) 同内容切换分组，保持操作可达 |
| [字体加载](https://cuvii.dev/notes/zh/typography/#字体加载) | 已含度量匹配、分片与 200 KB 首载预算 | 区分字体外观改变和实际位移。对照仅多一个汉字的英文页，检查选择器是否引入整片请求 | [#216](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/216) 冷缓存计量、失败回退与邻接控件位置 |
| [最后](https://cuvii.dev/notes/zh/typography/#最后) | 工具按需采用 | 段落级优化可留作特定内容的选项。此次不引入额外排版引擎或自动改写 | [#217](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/217) 复查零写入与安装依赖 |

**Ego Browser 实际观察**　读取正文和交互控件。首次切换未确认状态，重新加载并在目标控件就绪后复测。相同 16px 的示例里，页面对四种字体标注的 x 字高依次为 8.7、7.9、7.3、7.1px。切换后均标为 8.7px，字号分别是 16、17.6、19.2、19.8px。键盘将行内代码从 16 调到 15，正文样例不变。视觉补偿和保护词语均确认切换为选中，后者出现局部不换行片段。这些是页面标注与状态观察，没有独立测量字形轮廓、视觉最优值、真实首屏位移或字体传输量。

[CSS Values](https://www.w3.org/TR/css-values-4/#font-relative-lengths)、[CSS Text](https://www.w3.org/TR/css-text-4/)、[CSS Fonts](https://www.w3.org/TR/css-fonts-5/)用于追溯单位、断行与度量语义。规范草案不能证明目标引擎已支持。项目验收时应在实际宿主检查，缺证据时给退路。保持每语言页面首载实际字体传输 ≤ 204800 B，不能以资源标称体积或缓存命中替代。

## Qiaomu Meta Skill 评估

采用现有 Library 定位。按意图、边界、可重复行为和证据组织改进。2026-12-28 UTC 运行 2.8.1 的双目录调研，工具本地日期为 12-27。Windows 的 Python 首次未解析 npx，改为显式解析已安装的命令路径后严格模式两库均成功。以仓库与技能身份合并为 275 个候选族，再按源码路径选 4 项。只阅读公开源码及仓库信息，没有安装候选或执行其脚本。

| 查询 | skills.sh 候选 | SkillsMP 候选 |
|---|---:|---:|
| brand design system tokens | 97 | 4 |
| chinese typography | 67 | 9 |
| typography audit | 97 | 8 |

下表安装量为 skills.sh 页面显示值，星数为 SkillsMP 记录的仓库级指标，破折号表示无对应读数。四仓库核查时均未归档。日期按 GitHub 返回的仓库最近推送日（UTC），源码链接固定到核查版本。无可比用户评分、第三方安全审计或公平效果对照。

| 候选源码 | 安装量 / 仓库星数 | 许可与最近推送 | 吸收与舍弃 |
|---|---|---|---|
| [pbakaus/impeccable · impeccable](https://github.com/pbakaus/impeccable/blob/4216d6b1d942f86182a098b63badabaff4019138/.agent/skills/impeccable/SKILL.md) | 515.2K / 130278 | Apache-2.0 · 12-28 | 采纳产品任务区别和实际尺寸复查。其入口可调用外部命令，本轮不引入执行链或扩大只读授权 |
| [nextlevelbuilder/ui-ux-pro-max-skill · design-system](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/blob/336a501bafa5d34c3d91f39b45d35636d410252b/.claude/skills/design-system/SKILL.md) | 81K / 168928 | MIT · 12-27 | 借鉴原始值、语义、组件的关系。舍弃幻灯片分支和自动生成脚本，查询不生成 CSS |
| [skywt2003/chinese-web-typography · chinese-web-typography](https://github.com/skywt2003/chinese-web-typography/blob/db840604472b5bd81357dc89bb7d91045b7aea45/skills/chinese-web-typography/SKILL.md) | 35 / — | MIT · 10-13 | 采纳真实容器、最小词组保护与光学复查。保留原文，不引入自动插空格依赖或机械偏移 |
| [mblode/agent-skills · typography-audit](https://github.com/mblode/agent-skills/blob/340e829872be0f85363f0e863ba966bcd5be287f/skills/typography-audit/SKILL.md) | 1.5K / — | MIT · 12-24 | 保留按信号审计、按证据定位、修后复查。避免复制整套规则或把字体偏好变成违规 |

**机制取舍**

- **保留**　单入口、按需参考、只读查询和现有排版责任边界。触发判断、可重复检索、设计建议及样例分别验证。
- **改造**　将官网案例转化为「任务、依据、借鉴、限制、如何复测」的决策依据。可用性和来源分开记录，公开首页不会自动证明组件细节。
- **排除**　全量复制规范、外站指令、未经授权的字库或品牌资产、自动更新目录、全站强制格式化、增加独立排版 Skill。
- **新增设计**　规范与设计条目可关联但不互相替代。用同名误匹配、跨组选择、单字触发分片和复制一致性检验行为。模型选择见 [#217 双语对照](../../../skills/development-workflows/design-atlas/reports/217-models.md)，结论限于记录的宿主设置与样本。

**基线核查**　Qiaomu 的静态触发评测通过 44/44，含正例 30、反例 8、相邻任务 6，与包内报告一致。通用 `validate_skill.py` 退出 2，缺包级 `manifest.json` 和 `compatibility.adapter_targets`。既有[交接约定](../../../skills/development-workflows/design-atlas/reports/creation-handoff.md)明确这两项不属于本仓库的接口契约。保留唯一元数据入口、现有三字段接口和项目自己的安装测试。不能把通用校验记为通过，也不用它替代[真实模型测试](../../../skills/development-workflows/design-atlas/reports/205-models.md)。

## 交付图

2026-12-28 规划审查时回读，父单以 `enhancement` 汇总，11 张子单均开放且有 `ready-for-agent` 标签，14 条原生阻塞边与确认的设计一致。下表保留当时的依赖关系。#207–#216 已合入本地集成分支，#217 逐项核对安装结果。

| 可开始条件 | 交付 |
|---|---|
| 无前置 | [#207](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/207) 查询及比较，[#213](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/213) 视觉字号，[#214](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/214) 中文混排，[#215](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/215) 密集层级，[#216](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/216) 字体加载 |
| #207 完成 | [#208](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/208) 平台 5 项，[#209](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/209) 开发与云 7 项，[#210](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/210) 大型产品 7 项，[#211](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/211) 产品 5 项，[#212](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/212) 品牌与公共服务 4 项 |
| #208–#216 完成 | [#217](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/217) 复查 30 项、安装、旧命令、真实模型和互动样例 |

实施时按同模型、相同工具权限和原题做前后对照。必须提供逐题证据，特别是不能把受限文档写成已验证、不能把查询变成修改、不能把排版修复变成改稿。
