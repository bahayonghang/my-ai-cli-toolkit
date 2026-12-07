# design-atlas 0.11.0 先例检索（GPUI 系统云母与 Fluent 中性层）

- 检索日期：2026-12-06
- 模式：qiaomu-meta `Library`；Windows 下按 `skill-authoring-conventions.md`「qiaomu-meta prior-art runner on Windows」直接在 Git Bash 跑目录查询，不修改用户全局 `qiaomu-meta`。
- 查询：`gpui desktop ui`、`windows fluent mica design system`、`native desktop design tokens`
- 目录：skills.sh（`npx --yes skills find`，3/3 成功）、SkillsMP（`search_skillsmp.py --limit 20 --sort stars`，3/3 成功，日配额余 41/50）
- 评分证据：`rating evidence unavailable`。两个目录都不提供用户评分或评价；下文 installs 与 stars 分列，不相加、不改名为评分。

## 许可门禁（先于阅读）

净室规则：先用 `gh api repos/<owner>/<repo>` 读许可，只有宽松许可才读 `SKILL.md`。

| 候选 | 来源与指标（2026-12-06） | 许可 | 处置 |
| --- | --- | --- | --- |
| `affaan-m/ECC` `windows-desktop-e2e` | SkillsMP repo stars 315,531（两次命中） | MIT | 已读 |
| `umutc6230/ui-design-skills-pack` `07-fluent-windows-11-ui` | skills.sh 14 installs | MIT | 已读 |
| `f0d010c/stark` `windows-design` | skills.sh 10 installs | Apache-2.0 | 已读 |
| `destro01400/windows-native` | skills.sh 6 installs | MIT | 已读 |
| `longbridge/gpui-kit` `gpui-kit`、`gpui-kit-design-guides` | skills.sh 2.2K / 2K installs；SkillsMP repo stars 21,955 | `NOASSERTION` | 拒读（硬红线） |
| `gpui-ce/gpui-component` 同名两项、`AprilNEA/OpenLogi` `gpui-kit*` | skills.sh 7 / 6 installs；SkillsMP repo stars 26,529 | 同名 `gpui-kit` 技能的副本，来源许可不明 | 拒读（视同 `NOASSERTION` 源） |
| `zed-industries/zed` `gpui-test`、`gpui-bench` | SkillsMP repo stars 96,371 | `NOASSERTION`（仓库含 AGPL 文件） | 拒读 |
| `gitbutlerapp/gitbutler` `gpui-screenshots` | SkillsMP repo stars 22,075 | `NOASSERTION` | 拒读 |
| `aprilnea/gpui-skills` `gpui` | skills.sh 95 installs | 无许可 | 拒读 |
| `it00021hot/skills` `gpui-ui-design` | skills.sh 5 installs | 无许可 | 拒读 |

去重：`gpui-ce/gpui-component` 与 `AprilNEA/OpenLogi` 的 `gpui-kit*` 与 `longbridge/gpui-kit` 同名同描述，按镜像折叠，不作独立证据。`terraphim` 三个 `gpui-components` 同名，仓库 404，未读。SkillsMP 第二、三组查询主要命中与主题无关的高星仓库（openclaw、ECC 其他技能、mattpocock），只保留 `windows-desktop-e2e`。

## 学到的机制与落点

- **ECC `windows-desktop-e2e`**：UIA 优先、截图只做兜底；每张截图记录 `GetDpiForWindow(hwnd) / 96`；进程级 DPI 感知可能与被测应用自身的 DPI 处理冲突。落点：`references/gpui-windows.md` §4 轨 A/B——DPI 感知只设在**取证宿主进程**（`PER_MONITOR_AWARE_V2`），不改被测应用；每张截图与缩放比、客户区尺寸一起记录。
- **`fluent-windows-11-ui`**：Mica/Acrylic 只留在窗口底与 chrome，密集表格与表单用不透明表面；原生目标用平台主题/资源机制，不用 Web CSS。落点：`references/implementation-gpui.md` §4 `System-backdrop Fluent/Mica surfaces` 的「图表与密集数据面实色」与「不把 CSS 玻璃变量搬进 GPUI」。拒绝：表面上 `backdrop-filter: blur(20px)`、12–24 px 圆角、卡片 `box-shadow`。
- **stark `windows-design`**：主窗用 Mica，层级靠色调阶梯不靠 CSS 阴影；控件 4 px、窗口 8 px 圆角；选非原生方案时「一句话说明保真损失」。落点：§4 双轨决策门——用户点名合成 `style:airy-glass` 时，必须一句话列出 4 项 GPUI 权衡。拒绝：「开工前必须问用户选哪条轨」（design-atlas 的约定是直接取第一名并说明如何切换）；「Acrylic 用于浮层」（GPUI 没有元素级 Acrylic/模糊，浮层改实色）；「禁止普通 Segoe UI」（本技能按 `resolve_font` 探测后回退）。
- **`windows-native`**：OS 构建号矩阵守卫（含 `22621`）、`ClientAreaAnimation` 尊重减少动效、`PerMonitorV2` 在 100/125/150% 下核验、`--strict` 静态审计脚本。落点：R1 真值表首行的 `22621` 守卫、`SPI_GETCLIENTAREAANIMATION` 行、§9 的项目自有 `tests/style_guard.rs`。拒绝：把 Rust 静态审计器打包进本技能（`slop_check.mjs` 保持 Web 静态扫描定位，Rust 项目用自己的 `cargo test`）。

## 取舍台账

- `keep`：两层按需 GPUI 路由；204 条目目录与 `style:airy-glass` 的 `devsweep#5` A–F 合成记录；`slop_check.mjs` 对纯 Rust 目录退出码 2；净室防火墙。
- `adapt`：一方 MIT 实证（`quanergy_client_rs`，stock `gpui-pre =0.3.15` + `gpui-kit =0.12.0`）抽象成领域中立的 System-backdrop Fluent 适配；`tests/style_guard.rs` 与双链 WCAG 单测抽象成清单；§4 验收改双轨；证据政策扩为双 MIT `run` 锚点。
- `reject`：本轮不新增 `style:fluent-mica`；不在 `slop_check.mjs` 写 Rust 扫描器；不出现 `ref/Argus` / `ref/repo/Argus`；不为 `validate_skill.py` 新建 `manifest.json`；不读 `NOASSERTION` / 无许可 / AGPL 候选。
- `invent`：GPUI 玻璃态双轨决策门、R1 六行真值表、`RootPlugin` + `Tokens::opaque()` 免重启切换、四时机无条件 DWM 暗色同步、全表面 OS 强调色守卫、11+ 项 stock 陷阱矩阵（机制均在 `gpui-pre 0.3.15` / `gpui-component 0.12.0` 本地 crate 源码与 `zed@322cd509` 公开源码逐项复核）。

## 缺失证据

- 端到端 provider-backed 输出评测、人工盲评：`missing evidence`。
- 两个目录均无评分字段：`rating evidence unavailable`。
- 被拒读候选的机制未比较；本技能与它们的效果优劣无公平对比，不作「更好」宣称。
