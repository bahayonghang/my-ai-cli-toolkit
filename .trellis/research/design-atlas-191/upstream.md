# Design Atlas 库版本核查与追踪方案

[研究结论](prior-art-research.md) · [刷新基线 #202](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/202) · [只读追踪 #203](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/203)

## 研究时点与当前依据

以下记录 2026-12-27 对 `53fc6145`（0.22.0）的核查。该提交引用的 Native Shell 0.11.0 是历史值。#202 已在 [Native Shell 指南](../../../skills/development-workflows/design-atlas/references/implementation-nsh.md) 更新至 0.11.1。各组件的现行引用与核查时间以[版本清单](../../../skills/development-workflows/design-atlas/assets/upstream-versions.json)为准。上游元数据和源码核查不能替代用户项目锁定值或宿主实测。

手动与月度只读查新的配置、实查记录与上线状态见 [#203 报告](../../../skills/development-workflows/design-atlas/reports/203.md)。普通使用和常规 CI 不依赖查新网络。

## 原生桌面

| 对象 | `53fc6145` 历史引用 | 核查日的稳定来源 | 具体判断 |
| --- | --- | --- | --- |
| GPUI | 0.3.0，531fd5df | [v0.3.0 Git 标签](https://github.com/zed-industries/gpui/tree/v0.3.0) · [gpui 0.3.0](https://crates.io/crates/gpui/0.3.0) | 12 月 9 日。平台、Windows、Apple、Web、D3D11 等拆分组件需配套确认。仓库最新发布可能是着色器。[主分支样本](https://github.com/zed-industries/gpui/commit/dae5f99965b8da7f845223060411f6ad9058de72) 版本文字相同但提交不同，不能继承实跑证据。 |
| gpui-kit | 1.1.0 | [v1.1.0](https://github.com/longbridge/gpui-kit/releases/tag/v1.1.0) · [约束](https://github.com/longbridge/gpui-kit/blob/v1.1.0/Cargo.toml) | 12 月 21 日。gpui-component、gpui-base 与套件同版。核对精确 GPUI 0.3.0、可选 gpui-fast 0.1.24 和宏别名 gpui-pre-macros 0.3.16。后两者为组合的依赖约束。 |
| Native Shell | 0.11.0 | [v0.11.1](https://github.com/longbridge/nsh/releases/tag/v0.11.1) · [nsh-core](https://crates.io/crates/nsh-core/0.11.1) · [nsh-cli](https://crates.io/crates/nsh-cli/0.11.1) | 12 月 26 日修复版。上游称未增删 API。适配约束与回退见 [Native Shell 指南](../../../skills/development-workflows/design-atlas/references/implementation-nsh.md)。[同名 nsh](https://crates.io/crates/nsh/0.4.2) 属于其他项目。 |
| Tauri | v2 系列 | [核心 2.13.1](https://github.com/tauri-apps/tauri/releases/tag/tauri-v2.13.1) · [JS API 2.13.0](https://github.com/tauri-apps/tauri/releases/tag/%40tauri-apps/api-v2.13.0) · [CLI 2.13.1](https://registry.npmjs.org/@tauri-apps%2fcli/2.13.1) | 核心与 CLI 发布于 12 月 12 日，JS API 为 11 月 28 日。跟踪包级发布，排除 driver alpha。WebView 的滤镜能力还取决于宿主。 |
| window-vibrancy | 0.9.0 | [正式版](https://github.com/tauri-apps/window-vibrancy/releases/tag/window-vibrancy-v0.9.0) · [crate](https://crates.io/crates/window-vibrancy/0.9.0) | 12 月 22 日。旧地址重定向时确认归属。一次调用成功不保证目标系统能显示预期材质。 |

保留旧 GPUI 运行证据与对应系统、版本和缩放条件。不得把早期 gpui-pre 0.3.15 或旧提交的测试换上新版本名。Apple 框架与 Windows 系统能力按系统和 SDK 核对，无统一包号。参考 [GPUI 指南](../../../skills/development-workflows/design-atlas/references/implementation-gpui.md)、[Tauri 指南](../../../skills/development-workflows/design-atlas/references/implementation-tauri.md) 与 [Native Shell 指南](../../../skills/development-workflows/design-atlas/references/implementation-nsh.md)。

## Web 动效来源

[现行动效指南](../../../skills/development-workflows/design-atlas/references/motion-libraries.md) 的六组来源需要四种核查方式。库有更新并不意味着用户项目需要安装，也不改变原有许可证分层。

| 来源 | 核查日依据 | 后续比较对象 |
| --- | --- | --- |
| [Motion Primitives](https://github.com/ibelick/motion-primitives/commit/120f64f6ca60348e251f929e9c81f11ccbe45eda) | 09-28，120f64f6 | 未找到正式标签。比较所用组件的源码快照。 |
| [Cult UI](https://github.com/nolly-studio/cult-ui/commit/d71b1428b811c2779d46ea41b7ef8c9f9c9991c2) | 10-29，d71b1428 | 未找到正式标签。关注组件和注册表差异。 |
| [Libraries.dev](https://github.com/Jakubantalik/Libraries.dev/tree/3ea7a872c6d1e4ce0176c52925307891dde8d855/packages) | 12-24，3ea7a872 | 多包。按实际 npm 发布核验，见下表。 |
| [Animate UI](https://github.com/imskyleen/animate-ui/releases/tag/v2.4.6) | 11-15，2.4.6 | 正式版与 [12-21 主分支](https://github.com/imskyleen/animate-ui/commit/43ac1f4d356eb0c2fd162a45d0b4e735a948a5fb) 分列。 |
| [React Bits](https://github.com/DavidHDev/react-bits/commit/7b3b7c299dcb84a213443be19245cbdf9df617a4) | 12-26，7b3b7c29 | 未找到正式标签。只提示复核，继续执行既有再分发限制。 |
| [Aceternity](https://ui.aceternity.com/changelog) | 12-27，Prism Sweep | 更新日志信号，需区分免费和付费内容，不虚构版本号。 |

**Libraries.dev 的实测陷阱**　上游最新 GitHub Release 指向 voice-glow 0.2.0，npm 已有 0.5.0。源码清单中的 border-beam 1.6.0、img-fx 0.5.2 暂无对应 npm 正式发布。以下为当日可查的 npm 版本。

| 包与注册表 | 版本 | 包与注册表 | 版本 | 包与注册表 | 版本 |
| --- | --- | --- | --- | --- | --- |
| [border-beam](https://registry.npmjs.org/border-beam/1.4.1) | 1.4.1 | [thinking-orbs](https://registry.npmjs.org/thinking-orbs/0.3.2) | 0.3.2 | [liquid-gooey](https://registry.npmjs.org/liquid-gooey/0.2.2) | 0.2.2 |
| [voice-glow](https://registry.npmjs.org/voice-glow/0.5.0) | 0.5.0 | [voice-ring](https://registry.npmjs.org/voice-ring/0.2.0) | 0.2.0 | [distortion-waves](https://registry.npmjs.org/distortion-waves/0.1.0) | 0.1.0 |
| [bot-avatars](https://registry.npmjs.org/bot-avatars/0.2.2) | 0.2.2 | [metal-fx](https://registry.npmjs.org/metal-fx/2.0.11) | 2.0.11 | [img-fx](https://registry.npmjs.org/img-fx/0.5.1) | 0.5.1 |

**生态识别与复用**　[Tailwind v3](https://registry.npmjs.org/tailwindcss/3.4.19) 3.4.19 与 [v4](https://registry.npmjs.org/tailwindcss/4.3.5) 4.3.5 分线，旧项目不因查新隐式迁移。[shadcn CLI](https://registry.npmjs.org/shadcn/4.24.1) 4.24.1 与[主题文档](https://ui.shadcn.com/docs/theming) 分开核对。若项目已用 [motion](https://registry.npmjs.org/motion/15.0.3) 或 [framer-motion](https://registry.npmjs.org/framer-motion/15.0.3)，各为 15.0.3。[gsap](https://registry.npmjs.org/gsap/3.15.1) 为 3.15.1。识别 [Base UI 旧名](https://registry.npmjs.org/@base-ui-components%2freact/1.0.0-rc.0) 的弃用提示与[新包](https://registry.npmjs.org/@base-ui%2freact/1.10.0) 1.10.0。Radix 等作用域按具体包查，不能对整个作用域报一个版本。

## 查新应怎样工作

1. **登记身份。** 标明是否实际推荐、仅识别或历史证据。按生态、官方仓库、包名、发布通道和标签前缀唯一识别。给出兼容范围、约束来源、锁定版、引用版、已实跑组合与日期。无实跑值就明确留空。
2. **分开查证。** 手动和每月任务走同一只读流程。排除预发布、已撤回和无关组件。无版本的源记录提交或文档日期，绝不与包版本比较大小。限制公开来源、超时、分页与重试。发布记录只作为数据，不执行其中的命令。
3. **区分发现与采纳。** 报告相同、兼容更新、需评估、源码变化、未知或失败。按真实约束处理 0.x、跨主版、同仓多包和组合冲突。失败展示上次可信值与日期，禁止用缓存冒充本次成功。输出可读差异和机器可读结果。
4. **验证后再采纳。** 复查相关 API、许可证与项目锁定范围，重跑受影响的示例和测试，再更新引用。无兼容路径时列出原因、保留版和回退方法。默认不自动写库、不改用户项目、不发外部消息。
5. **证据分开。** 固定响应做离线回归，联网只核查公开元数据。手动实跑、定时配置校验和真正发生过的月度执行分别记录。常规使用和 CI 都不等待外部服务。

用以上反例验收。手动查询能正确区分 GPUI 着色器、Tauri driver、Native Shell 同名包和 Libraries.dev 未发布版本，且在断网时保留不确定性，才有资格据此刷新引用。
