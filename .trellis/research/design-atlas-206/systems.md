# 30 项设计规范逐项核查

## 当前结论

2026-12-28 对照 Design Atlas 1.0.0，公开入口全部可读。10 个主体已有品牌条目，Google 另有通用 Material 风格，19 个没有这两种直接关联。基线没有独立的规范记录类型。现可用 [systems](../../../skills/development-workflows/design-atlas/references/systems.md) 查询这 30 项。原目录的命中数仍按 1.0.0 计算。详见[研究与已确认范围](prior-art-research.md)及 [#206](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/206)。

按 [Topinspo](https://www.topinspo.design/systems) 的当次展示顺序编号。Ego Browser 逐一打开 30 个外链，并读取可访问的相关章节。表中的来源说明已按 #207–#212 实施时的公开复核补充。表中「入口」指 Topinspo 的实际目标，规范名链接指向本次判断使用的官方页面。来源栏只概述公开材料，后一栏是 Atlas 的应用建议和反例。本文没有验证各家组件实现、内部资料或品牌资产的再分发许可。

**读表方法**　关联列按现有条目身份核对。「无」仅指没有同主体品牌或直接对应风格。命中数来自以完整展示名调用原有 `search`，结果是文本匹配次数。所有记录只归属一张功能票，首票的 Carbon 和 Garden 各自计入原分组一次。

| 序 | 主体与规范 | 目录关联 | 命中数 | 公开证据 | 如何借鉴和复测 | 子单 |
|---:|---|---|---:|---|---|---|
| 1 | [Apple](https://developer.apple.com/design/human-interface-guidelines) · [Human Interface Guidelines](https://developer.apple.com/design/human-interface-guidelines/designing-for-macos) | `brand:apple` | 0 | macOS 指南讨论窗口调整、菜单栏和键盘快捷键。 | 核对窗口缩放后命令能否由键盘触达。Apple 营销页的留白无法证明平台操作习惯。 | [#208](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/208) |
| 2 | [Google](https://m3.material.io/) · [Material Design 3](https://m3.material.io/styles/typography/overview) | `style:material` | 0 | M3 的 Typography 区分角色、字阶与令牌，另有编辑性用字。 | 先映射标题、正文与标签，再核实目标平台。通用 Material 不能代表 M3 版本与全部行为。 | [#208](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/208) |
| 3 | [Shopify](https://shopify.dev/docs/api/polaris) · [Polaris](https://shopify.dev/docs/api/polaris/using-polaris-web-components#layouts) | `brand:shopify` | 0 | Polaris 按商家后台、结账和账户等扩展场景提供组件。 | 先确定宿主扩展位置，比较受控输入校验和默认输入行为。保留商家的操作流程。 | [#211](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/211) |
| 4 | [Vercel](https://vercel.com/geist/introduction) · [Geist](https://vercel.com/geist/typography) | `brand:vercel` | 7 | Geist 的排版样式成组规定字号、行高、字距和字重。 | 把角色作为组合比较。只换成同名字体无法说明按钮、数据和标题的层级。 | [#209](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/209) |
| 5 | [IBM](https://www.carbondesignsystem.com/) · [Carbon](https://www.carbondesignsystem.com/building-blocks/data-visualization/overview) | `brand:ibm` | 2 | Carbon 把图表类型、图表设计和开发资源分开组织。 | 面向数据任务先选图表表达，再核实图例和替代文本。IBM 营销页的配色无法说明图表读数。 | [#207](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/207) |
| 6 | [Microsoft](https://fluent2.microsoft.design/) · [Fluent 2](https://fluent2.microsoft.design/components/web/react/) | 无 | 0 | Fluent 2 分列 Web、iOS、Android 和 Windows，React 文档有组件职责。 | 区分树形导航和普通列表，核对键盘行为。不能因选用 Fluent 就开启原生 Mica。 | [#208](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/208) |
| 7 | [Adobe](https://spectrum.adobe.com/) · [Spectrum](https://spectrum.adobe.com/foundations/attention-hierarchy) | 无 | 1 | Spectrum 解释页面注意力的分配和高强调组的竞争。 | 多工具界面先确定当前任务的主操作，避免所有按钮同时抢焦点。 | [#210](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/210) |
| 8 | [GitHub](https://primer.style/) · [Primer](https://primer.style/product/) | 无 | 0 | Primer 分 Product UI、Brand UI 和品牌工具，产品端另有基础令牌和流程。 | 代码审阅优先产品工作流。营销页的强调方式须单独判断。 | [#209](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/209) |
| 9 | [Porsche](https://designsystem.porsche.com/v4/) · [Porsche Design System](https://designsystem.porsche.com/v4/) | 无 | 0 | Porsche 的 v4 站点提供设计、开发及 Web Components 入口，已标为旧版。 | 对照组件适配和版本边界，独立检查窄屏表现。不得把商标和品牌专用素材当默认资产。 | [#212](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/212) |
| 10 | [Wise](https://wise.design/) · [Wise Design](https://wise.design/direction) | `brand:wise` | 0 | Direction 公开列出品牌、语气、颜色和字体等方向，Docs 入口带锁，复核时跳转到 /404。 | 可定位公开品牌资料。转账确认、失败重试和金额对齐规则仍需独立证据。 | [#211](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/211) |
| 11 | [Atlassian](https://atlassian.design/) · [Atlassian Design System](https://atlassian.design/foundations/tokens) | 无 | 0 | Atlassian 有设计令牌库、语义用法和迁移入口。 | 把状态映射到语义角色，再检验主题切换。不要把某个原始色值当作稳定的状态语义。 | [#210](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/210) |
| 12 | [Radix](https://www.radix-ui.com/) · [Radix Themes](https://www.radix-ui.com/themes/docs/overview/getting-started) | 无 | 0 | 官网并列 Themes、Primitives、Colors。Themes 有主题、间距、字阶和组件。 | 区分预设外观与底层行为。要求键盘可达时实际复查焦点，不能由主题外观推断。 | [#209](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/209) |
| 13 | [Uber](https://base.uber.com/) · [Base](https://base.uber.com/6d2425e9f/p/47a65e-system-principles) | `brand:uber` | 15 | Uber Base 的原则页分列内容与产品包容性，部分设计内容仍待补。 | 以完整主体识别 Base。对照内容层级，不能由强对比宣传页推断全套控件令牌。 | [#210](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/210) |
| 14 | [Pinterest](https://gestalt.pinterest.systems/) · [Gestalt](https://gestalt.pinterest.systems/) | `brand:pinterest` | 0 | Gestalt 公开首页介绍基础、组件和无障碍，Foundations 入口在本次访问转至内部登录。 | 可定位 Pinterest 产品资料。内部参数留空，区分格式塔分组原则。 | [#211](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/211) |
| 15 | [Dropbox](https://brand.dropbox.com/) · [Dropbox Brand](https://brand.dropbox.com/typography) | 无 | 0 | Dropbox 品牌排版展示字宽、字重和明暗背景的视觉调整。 | 借鉴展示字在不同背景下的辨识度复查。不能沿用专有字库或推断产品表单行为。 | [#212](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/212) |
| 16 | [Coinbase](https://cds.coinbase.com/) · [Coinbase Design System](https://cds.coinbase.com/components/typography/Text/) | `brand:coinbase` | 0 | CDS 的 Web Text 区分展示、标题、正文、标签和说明等角色。Label 与 Caption 默认使用等宽数字。 | 先分清金额、说明和状态层次，再实测数字变化。其他角色和项目字体是否启用等宽数字仍需核实。 | [#211](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/211) |
| 17 | [GitLab](https://design.gitlab.com/) · [Pajamas](https://design.gitlab.com/get-started/uik-components/) | 无 | 0 | Pajamas 的组件工作指南分离品牌资产与产品实现。 | 核对开发工具中已有组件是否满足任务，补看缺失状态。不要从 GitLab 标识推断表单规范。 | [#209](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/209) |
| 18 | [Amazon](https://cloudscape.design/) · [Cloudscape](https://cloudscape.design/patterns/) | 无 | 0 | Cloudscape 的模式覆盖资源列表、筛选、密度、未保存更改和错误恢复。 | 比较空结果与请求失败时的恢复动作，复查筛选是否保留。避免把它泛化成 Amazon 零售风格。 | [#210](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/210) |
| 19 | [GOV.UK](https://design-system.service.gov.uk/) · [GOV.UK Design System](https://design-system.service.gov.uk/styles/typeface/) | 无 | 0 | GOV.UK 将服务模式与字型使用范围分开，对非指定域的公开服务提示替代字体。 | 保留表单、错误定位等服务任务，核对字体适用条件。避免造成官方身份误认。 | [#212](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/212) |
| 20 | [Samsung](https://developer.samsung.com/one-ui) · [One UI](https://developer.samsung.com/one-ui/largescreen-and-foldable/designing_for_foldable.html) | 无 | 0 | Samsung 指南讨论折叠屏连续性、响应布局与 Flex mode。 | 核对折叠前后任务、输入和焦点。单纯放大手机画布无法证明状态延续。 | [#208](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/208) |
| 21 | [MongoDB](https://www.mongodb.design/) · [LeafyGreen](https://www.mongodb.design/component/typography/live-example) | `brand:mongodb` | 0 | MongoDB 官网明确将 LeafyGreen 标为维护模式，指引新 MongoDB 产品和功能使用 Via。 | 旧项目保留查询。新项目提示官方方向并重新核实，不自动迁移，也不把 Via 计作第 31 项。 | [#209](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/209) |
| 22 | [Zendesk](https://garden.zendesk.com/) · [Garden](https://garden.zendesk.com/patterns) | 无 | 1 | Zendesk Garden 的模式含错误处理、筛选、保存和表格。 | 用客服表单保存失败检验恢复路径，避免命中无关的园艺主题。 | [#207](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/207) |
| 23 | [Salesforce](https://www.lightningdesignsystem.com/) · [Lightning 2](https://www.lightningdesignsystem.com/2e1ef8501/p/8184ad-transition-to-slds-2) | 无 | 0 | 迁移页分列全局与组件级样式钩子。[LWC 指南](https://developer.salesforce.com/docs/platform/lwc/guide/create-components-css-custom-properties.html)注明 SLDS 2 尚不支持组件级 `--slds-c-*`。 | 先确认产品版本与作用域，再检查局部覆盖对其它主题的影响。 | [#210](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/210) |
| 24 | [Discord](https://discord.com/branding) · [Discord Branding](https://discord.com/branding) | 无 | 0 | Discord 的 Branding 入口列出标志、颜色和品牌素材的使用边界。 | 只作为品牌资料。聊天输入、未读状态、读屏提示需另找依据，不搬用吉祥物。 | [#212](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/212) |
| 25 | [HashiCorp](https://helios.hashicorp.design/) · [Helios](https://helios.hashicorp.design/foundations) | `brand:hashicorp` | 0 | Helios 的基础页涉及焦点环、令牌、主题和排版，也提到与 Carbon 对齐的主题。 | 比较云工具中可交互元素的焦点。相关主题不会把两个系统变为同一个系统。 | [#209](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/209) |
| 26 | [eBay](https://playbook.ebay.com/design-system) · [Evo](https://playbook.ebay.com/design-system/tokens) | 无 | 11 | eBay Playbook 的 Evo 令牌说明区分背景、前景和边框等用途。 | 按用途审查交易状态及文字对比，避免把包含 evo 的普通子串当作产品别名。 | [#210](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/210) |
| 27 | [Monday.com](https://vibe.monday.com/) · [Vibe](https://vibe.monday.com/?path=/docs/catalog--docs) | 无 | 0 | Vibe 的 Storybook 目录可见 AlertBanner 与 Label。复核时 Status 只出现在示例表头，不能确认有独立组件。 | 区分流程状态与需立即处理的告警，复测无颜色条件下的可读性。仅由目录不能确认实现质量。 | [#211](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/211) |
| 28 | [Grafana](https://grafana.com/developers/saga/) · [Saga](https://grafana.com/developers/saga/about/overview/) | 无 | 0 | Grafana Saga 把基础、组件、模式与插件开发资源联系起来。 | 仪表盘先核实已有面板组件和重复交互。告警阈值和业务含义由项目决定。 | [#209](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/209) |
| 29 | [LINE](https://designsystem.line.me/) · [LINE Design System](https://designsystem.line.me/LDSM/foundation/typography-ex-en) | 无 | 0 | LINE Messenger 排版按系统字体、语言、字重和字号层级组织，字阶有建议属性。 | 用实际语言核对可用字重、回退和基线。不能把日文示例或平台点数硬套为中文网页像素。 | [#210](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/210) |
| 30 | [Mozilla](https://acorn.firefox.com/latest) · [Acorn Design System](https://acorn.firefox.com/latest/desktop/desktop-overview-Bk9yD5aM) | 无 | 0 | Firefox Acorn 分桌面、移动、内容和基础，桌面页列出令牌、样式与组件。 | 区分浏览器外壳和网页正文，复查工具栏紧凑布局及键盘操作。 | [#208](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/208) |

## 为什么 6 个非空结果仍要核实

- **Geist**（7）　`brand:vercel`、`theme:coral`、`theme:kiln`、`theme:lumen`、`theme:rim`、`theme:specimen`、`theme:studio`。
- **Carbon**（2）　`brand:ibm`、`brand:nintendo-2001`。
- **Spectrum**（1）　`theme:refract`。
- **Base**（15）　`brand:airtable`、`brand:clickhouse`、`brand:coinbase`、`brand:composio`、`brand:hashicorp`、`brand:mongodb`、`brand:oracle`、`brand:posthog`、`brand:sanity`、`brand:sentry`、`brand:supabase`、`brand:warp`、`style:roku`、`style:spacious`、`theme:cobalt`。
- **Garden**（1）　`theme:garden`。
- **Evo**（11）　`brand:clickhouse`、`brand:composio`、`brand:hashicorp`、`brand:mongodb`、`brand:oracle`、`brand:posthog`、`brand:revolut`、`brand:sanity`、`brand:sentry`、`brand:supabase`、`theme:terminal`。

例如 IBM 的品牌条目确实提及 Carbon，Vercel 也使用 Geist，这两种关系值得保留。Garden 与 Spectrum 则只命中既有主题。Base 的 15 个结果中没有 `brand:uber`。将这批命中直接当成规范的唯一 ID，会把用户引向错误的对象。

## 对照和复算

在仓库的 [1.0.0 基线](https://github.com/bahayonghang/my-ai-cli-toolkit/tree/911ecd163cdaf6a1ff1bf5f3c2cc8af074e025ef/skills/development-workflows/design-atlas) 中，从 Skill 根目录调用 `python scripts/design_catalog.py list --format json`。本轮逐项比较使用同一 CLI 的 `main` 入口，参数为 `search "<表中英文规范名>" --format json`，仅统计默认可见结果。另以主体名查询并核对目录身份。用外部进程抽查 Garden、Material Design 3、Carbon、Fluent。未以缩写、译名或相关正文充当全称命中。

| Topinspo 分组 | 数量 | 本表序号 |
|---|---:|---|
| Platform | 5 | 1、2、6、20、30 |
| Product | 6 | 3、10、14、16、22、27 |
| Dev & Cloud | 7 | 4、8、12、17、21、25、28 |
| Big Tech | 8 | 5、7、11、13、18、23、26、29 |
| Brand & Public | 4 | 9、15、19、24 |

采样未追踪站点后续增删。引用页移动时应核实同一主体及版本，保留原始入口、可读范围和核查日。不能把内部登录页的链接作为内部组件参数的证据。
