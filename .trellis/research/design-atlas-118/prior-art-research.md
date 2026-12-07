# design-atlas 0.12.0 先例检索（跨平台原生玻璃、Tauri 材质与 macOS AppKit）

- 检索日期：2026-12-07
- 模式：`qiaomu-meta` `Library`；按仓库约定在 Windows 下通过 Git Bash 直接运行 `npx --yes skills find`，并仅执行单次 `search_skillsmp.py` 探测，不修改用户全局 `qiaomu-meta`。
- 查询：
  - skills.sh（3/3 成功）：`tauri native window vibrancy`、`macos liquid glass appkit`、`windows mica acrylic desktop`
  - SkillsMP（单次尝试成功，日配额余 49/50）：`windows mica desktop ui`（`--limit 20 --sort stars`，raw 20 / dedup 19）
- 指标语义与评分证据：`rating evidence unavailable`。skills.sh `installs` 反映安装采纳，SkillsMP `repo_stars` 属于源 GitHub 仓库星标；二者分列、不相加、不称为用户评分或质量分。

## 许可门禁（先于阅读）

严格遵守洁净室红线：先以 `gh api repos/<owner>/<repo> --jq .license.spdx_id` 核验许可，拒绝无许可 / `NOASSERTION` / AGPL 源。

| 候选 | 来源与指标（2026-12-07） | SPDX 许可 | 处置与说明 |
| --- | --- | --- | --- |
| `yetone/native-feel-skill@native-feel-cross-platform-desktop` | skills.sh 728 installs | `MIT` | 许可通过（跨平台原生桌面体感参考；本仓坚持自研分层契约，未复制正文） |
| `rshankras/claude-code-apple-skills@liquid-glass` | skills.sh 58 installs | `MIT` | 许可通过（macOS Liquid Glass 术语锚点，API 以 Apple 官方文档核验） |
| `github/awesome-copilot@macos-golden-gate-design` | skills.sh 39 installs | `MIT` | 许可通过 |
| `makgunay/claude-swift-skills@appkit-bridge` / `@liquid-glass` | skills.sh 27 / 20 installs | `MIT` | 许可通过 |
| `markmals/mac-dev-skills@appkit-design` / `@appkit-liquid-glass-concentricity` | skills.sh 10 / 8 installs | `MIT` | 许可通过 |
| `umutc6230/ui-design-skills-pack@fluent-windows-11-ui` | skills.sh 14 installs | `MIT` | 复用 0.11.0 核验结论（已记录） |
| `f0d010c/stark@windows-design` | skills.sh 10 installs | `Apache-2.0` | 复用 0.11.0 核验结论（已记录） |
| `agmmnn/desktop-feel@window-chrome` | skills.sh 3 installs | `MIT` | 许可通过 |
| `gordon1210/agent-goodies@add-tauri-native-window-effects` | skills.sh 2 installs | `MIT` | 许可通过（Tauri 窗口效果定位参考；本仓独立实现 `implementation-tauri.md`） |
| `affaan-m/ECC@windows-desktop-e2e` | SkillsMP repo stars 315,531 | `MIT` | 复用 0.11.0 核验结论（已记录） |
| `petekp/agent-skills@macos-app-design` | skills.sh 449 installs | `NONE` | 拒读（无许可） |
| `designnotdrum/skills@macos-hig-designer` | skills.sh 128 installs | `NONE` | 拒读（无许可） |
| `sxhxliang/gpui-liquid-glass@gpui-liquid-glass` | skills.sh 4 installs | `NONE` | 拒读（无许可） |

### 去重说明

- `tomlord1122/tomtom-skill@native-feel-cross-platform-desktop`（12 installs）与 `winoooops/vimeflow@native-feel-cross-platform-desktop`（1 install）与 `yetone/native-feel-skill@native-feel-cross-platform-desktop` 同名，按镜像/副本折叠，不累加指标。
- `petekp/claude-code-setup@macos-app-design`（38 installs）与 `petekp/agent-skills@macos-app-design` 同作者同名折叠，且无许可拒读。
- `fenzel999/dotnet-artisan@dotnet-ui`（2 installs）与 `novotnyllc/dotnet-artisan@dotnet-ui`（274 installs）同名折叠（偏 .NET 框架，非本仓三栈）。
- SkillsMP 单次查询命中多条通用仓库技能（`openclaw/openclaw`、`anomalyco/opencode`、`microsoft/vscode`、`deepseek-ai/deepseek-harness`），除 0.11.0 已记录的 `affaan-m/ECC@windows-desktop-e2e` 外均与桌面玻璃/Tauri/AppKit 设计系统无关，予以排除。

## 取舍台账（keep / adapt / reject / invent）

- `keep`：0.11.0 既有两层 GPUI 路由（`implementation-gpui.md` + `gpui-windows.md`）、两个 MIT `run` 锚点（`devsweep#5`、`stock gpui-pre 0.3.15`）、`slop_check.mjs` 纯原生目录退出码 2 诚实机制、以及 0.11.0 全套洁净室防火墙与 `evals.json` ID 1–64（含 ID 37 逐字保留）。
- `adapt`：借鉴桌面原生体感与窗口框架分层思路，将 Windows 11/10、macOS 26/13–15、Linux 能力差异沉淀为独立的 `references/desktop-materials.md`；将 Tauri 原生窗口材质拆到按需加载的 `references/implementation-tauri.md`（不破坏 Web CSS/Tailwind token 层与 `implementation.md` 边界）；结合 MIT 项目 `rustyfiles`（双栏设置页与外挂 DComp 观察，patched `gpui-pre` 观察严格标 `未验证`）与 `tomacco/amazing-glass`（MIT，实时玻璃五参数命名）提炼中立规范。
- `reject`：不复制任何无许可 / `NOASSERTION` / AGPL 候选或第三方技能正文；不在不支持的系统展示无效占位 **HyperGlass** 滑块；不为视觉磨砂去 fork 或 patch 上游 GPUI；不为了迎合 `validate_skill.py` 在技能包内伪造与本仓契约冲突的 `manifest.json` 或改坏 `agents/interface.yaml` 三键结构。
- `invent`：
  - `native-glass` 6 组 WCAG 2.2 AA 色板拨盘引擎（17 规范角色 × 6 精选预设 + 全 360° 色相推导 × Light/Dark/OLED Pure Black `#000000` + 3 组 `alpha == 1.0` 不透明回退 + fail-closed `--format css`）；
  - 离线零外链交互预览页 `assets/reference/native-glass/index.html`（通过 `slop_check.mjs` 零告警）；
  - `signals` 对 `tauri`（`src-tauri` 例外）与 `swift-appkit` 的确定性探测；
  - Windows 10 `< 22621` 分层降级 + 弹窗强制不透明、macOS 无录屏权限分层及 opt-in **HyperGlass** 外挂合成总纲。

## 缺失证据

- 端到端 provider-backed 模型路由与输出评测、人工视觉盲评：`missing evidence`。
- skills.sh 与 SkillsMP 均无用户质量评分字段：`rating evidence unavailable`。
- Windows 10 实机发布版回退、macOS 26 / 13–15 实机窗口渲染、Tauri 多端实机窗口截图、Swift/AppKit 实机渲染、实机 **HyperGlass** GPU 管线及第三方 patched `gpui-pre` 外挂 DComp 观察：均标 `未验证`（`missing evidence`）。
