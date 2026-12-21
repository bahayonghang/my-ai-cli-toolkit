# Feature Map Contract & Template（特性地图规范与模板）

用于行为驱动轨（`behavioral`）在 `<skills>/verify-<app>/features/` 下建立可持续维护的用户视角特性地图。

> **根入口隔离提醒**：本模板文件位于 `references/` 下，示范生成物结构时使用 Markdown 章节示例，**绝不在本技能包根目录之外创建精确命名的 `SKILL.md` 文件**，防止多宿主安装器把示例误激活为独立技能。

## 1. 目录结构契约

```text
<skills>/verify-<app>/
├── SKILL.md                 # 生成的项目本地验证技能（含 6 大必备章节）
├── scripts/                 # 可选，可执行驱动/doctor/cleanup 辅助脚本
└── features/
    ├── README.md            # 特性总索引（基线、约定、证据规则、4-H2 契约、链接清单）
    ├── <feature-1>.md       # 核心用户功能 1（建议初始覆盖 3–5 个核心功能）
    ├── <feature-2>.md       # 核心用户功能 2
    └── <feature-3>.md       # 核心用户功能 3
```

## 2. `features/README.md` 必备结构

`features/README.md` 必须包含以下 5 个 H2 区块，全部落地为目标项目真实值（无占位符）：

1. `## Baseline preconditions`：隔离启动地址、独立数据目录环境变量（如 `<APP>_DATA_DIR=/tmp/<app>-verify-$RUN_ID` 或 Windows `%TEMP%` 对应路径）、种子数据清单、Doctor 预期输出、禁止驱动非本轮启动实例的硬规则。
2. `## Driving conventions`：始终从基线态起步、稳定句柄优先原则（ARIA / `data-*` / 结构化 CLI JSON 输出）、字面命令不可随意改写、变更后恢复种子数据且清理绝不删证据目录。
3. `## Proof and skip reporting`：同时留存动作与结果、UI 证据含 ARIA 快照与带身份标识截图、CLI 证据含命令/stdout/stderr/退出码、写操作证据含只读二次复查、不可达路径必须上报尝试命令与未满足前置条件（禁止把跳过入口包装成经由其他路径已验证）。
4. `## Feature entry contract`：声明每个功能文件必须以 1 个 H1 + 1 段用户可见行为简介开头，紧接**精确 4 个 H2**（按固定顺序）。
5. `## Features`：指向每个同级 `<feature>.md` 的相对 Markdown 链接与一句话覆盖范围（必须与目录内实际 `.md` 文件双向一致，无死链、无孤儿文件）。

## 3. 单个 `<feature>.md` 的严格 4-H2 契约

每个特性文件**禁止塞入内部实现细节**（不写内部函数名、私有状态字段），只写用户路径、稳定句柄、前置条件、精确命令与可观测结果，且必须按顺序包含以下 4 个 H2：

1. `## Sub-features`：短 ID + 一行用户行为说明（例如 ``- `create-save` persists a title and body.``）。
2. `## How to get to it (user POV)`：穷举用户能触达该功能的全部真实入口（工具栏按钮、快捷键、CLI 子命令等）。
3. `## Driving it with <harness>`：
   - 以 `Preconditions:` 列表开篇（实例健康、隔离数据目录与所需种子态、Doctor 通过）；
   - 随后用带粗体步骤标签的列表逐条配对「**用户动作 + 精确可执行命令 + 可观测结果**」，末项为 **`**Proof.**`** 明确落盘证据路径。
4. `## Gotchas`：记录容易导致验证浪费或失真的陷阱（焦点冲突、防抖等待策略、过滤默认项、清理测试数据但保留证据、前置种子缺失原因等）。

## 4. 精简标准范例（虚构 Notes 应用参考）

以下仅作结构参照，生成真实项目时必须完全替换为目标仓库实测信息：

```markdown
# Create a note

Create note lets a user save a titled note from the browser or CLI, cancel an unfinished draft, and confirm persistence from a second user-facing view.

## Sub-features

- `create-open` opens a blank editor from each browser entry point.
- `create-save` persists a title and body.
- `create-cancel` discards an unfinished browser draft.
- `create-cli` creates the same note shape from the terminal.

## How to get to it (user POV)

- Choose the `New note` button in the browser toolbar.
- Press `n` in the browser while focus is outside an editable field.
- Run `notes create --title <title> --body <body>` in a terminal.

## Driving it with control-notes

Preconditions:

- Notes is healthy at `http://127.0.0.1:4173`.
- No note is titled `Release checklist`.
- `control-notes doctor` reports the expected URL and disposable data directory.

- **Open editor.** Choose `New note`. Run `control-notes browser click --role button --name "New note"`. A form named `Note editor` appears with focus in `Title`.
- **Save note.** Fill title/body and click `Save note`. A status `Note saved` appears and the heading reads `Release checklist`.
- **Confirm persistence.** Return to `All notes` and reopen `Release checklist` to confirm both saved fields render from storage.
- **Proof.** Capture ARIA snapshot and screenshot under `artifacts/create-note/` showing the app identity and saved titles.

## Gotchas

- Pressing `n` inside a textbox inserts the letter instead of opening a new editor.
- A save toast alone is insufficient proof; always reopen the saved note from the list.
- Remove created test notes during fixture cleanup, while retaining proof artifacts under `artifacts/create-note/`.
```
