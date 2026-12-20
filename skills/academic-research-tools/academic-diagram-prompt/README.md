# Academic Diagram Prompt

`academic-diagram-prompt` 将论文方法文字、结构草稿或参考图语法编译为符合顶刊视觉标准的紧凑英文生图提示词（附推荐宽幅比例与独立负向约束块），并按宿主能力在「原生 AI 生图初稿 + 四维 Veto 审计」与「网页端一键复制包」之间透明切换。

## 核心能力与 4+1 实证视觉预设

基于顶刊文献图片素材库 clean-room 实证样本（1,413 篇文献笔记、1,339 条架构图记录、596 条画法评注、482 份矢量复刻图——其中 **80.5%** 为 `>=1.5:1` 宽幅/超宽幅双栏图、**51.5%** `>=2.2:1`——以及覆盖 ICLR、ICML、NeurIPS、KDD、ACL、IEEE TII 与 IEEE JAS 的 10 张代表性原图目视审计），提供：

- **4 个入口模式（模式判定优先于能力探测）**：
  - `construct`：按领域/期刊线索自动选出 1 套最贴合预设 + Okabe-Ito 默认色板直接出结果，文末附其余 3 套预设供一轮切换。
  - `diagnose`：严格只读审计既有提示词，零文件写入、零生图调用，报出具体违规片段、后果与最小修正后立即停止。
  - `revise`：在锁定核心节点、有向边方向与布局不变量的前提下做增量修订（经 `check-delta` 校验）。
  - `from-reference`：以 `reference-led` 协议提取参考图构图、线型、填充与字体语法，严格隔离原图标签、数据与拓扑，随后衔接 `construct` 双模式交付。
- **4+1 套 Visual Grammar Preset**：`telescoping-blueprint`（逐级放大矢量蓝图）、`soft-zone-pastel`（柔彩分区流水线）、`token-flow`（高对比 Token 流图）、`closed-loop-grid`（净化版闭环系统网格）与 `reference-led`（参考图提取协议）。
- **7 类非纯数据学术构图范式**：`pipeline`、`neural-architecture`、`telescoping-mechanism`、`isomorphic-comparison`、`closed-loop-system`、`token-sequence`、`graphical-abstract`（默认匹配 `16:9` / `2:1` / `21:9` 宽幅双栏比例，警示避免无依据的 `1:1` 方图）。
- **零外部依赖、零 API Key 的确定性 Python CLI**：仅用 Python 标准库实现 `validate` / `compile` / `lint` / `check-delta`，强制执行 **Printable Glyph Form**、**Positive-Negative Isolation**、工程脚手架过滤与正/负分区作用域预检。

## 独立双轴能力探测与降级策略

本技能不绑定任何外部生图 API Key（无需 `OPENROUTER_API_KEY` / `GOOGLE_API_KEY` / `OPENAI_API_KEY`），而是独立探测两条能力轴：

| 能力轴 | 具备能力时 | 缺失能力时（透明降级） |
| --- | --- | --- |
| **Python CLI 轴** | 执行 `validate` / `compile` / `lint`（`revise` 附加 `check-delta`），退出码 `0` 后交付 | **`no_python_exec`**：显式标注「未运行 CLI 预检（manual checklist only）」，附人工核对清单与本机可复现 `lint` 命令，绝不虚报通过 |
| **原生生图轴**（仅限 `construct` / `revise` / 提取后的 `from-reference`） | 先输出可复制英文 Prompt；未声明「只写 prompt」时调用宿主原生生图产出初稿，并按 **Four-Axis Veto Audit** 执行至多 2 轮定向返修 | **`no_native_image_gen`**：明确声明能力降级，交付面向网页端（Gemini / Nano Banana、GPT-image 等）的一键复制包；用户声明「只写 prompt」时直接停止 |

## 安装

在本仓库根目录执行本地 live-link：

```bash
just install-projects
```

或通过 Skills CLI 从仓库安装：

```bash
npx skills add https://github.com/bahayonghang/my-ai-cli-toolkit --skill academic-diagram-prompt
```

> 远程发布与隔离环境实装验证目前仍为 `missing evidence`。

## 你可以直接这样说

- 「把这段双流频域去噪方法文字编译成顶会风格的英文学术架构图提示词，只写 prompt，不要生图。」
- 「帮我画一张 LLM 多模态稀疏对齐 Token 流架构图初稿，宽幅双栏排版。」
- 「参考这张上传的论文图风格，帮我做一张投 IEEE TII 的闭环工业控制架构图（只借风格，不要抄原图文字和结构）。」
- 「只读诊断这段生图提示词为什么总渲染出 `F_{\theta}` 反斜杠乱码和黑底，不要写文件也不要生图。」
- 「在保留原有编码器和核心箭头方向的前提下，给我的架构图加一个 Residual Calibrator 模块并切换到 `soft-zone-pastel`。」
- "Compile my dual-encoder method section into a compact top-venue architecture diagram prompt for Gemini / Nano Banana (prompt only)."
- "Audit this existing diagram prompt for LaTeX leaks, negation pollution, and engineering scaffolding without modifying any files."

## 前置条件与本地验证

- **前置条件**：CLI 脚本（`scripts/diagram_prompt_cli.py`）仅需 Python `>= 3.10` 标准库（零第三方包、零 API Key）；运行包元数据契约单测与仓库校验时亦可在纯标准库或安装 `PyYAML` 的仓库环境中执行；原生生图初稿能力由宿主 Agent 可选提供。
- **确定性验证命令**（在仓库根目录运行；Windows PowerShell 先设 `$env:PYTHONUTF8 = '1'`）：

```bash
python "skills/academic-research-tools/academic-diagram-prompt/scripts/diagram_prompt_cli.py" --help
python -m unittest discover -s "skills/academic-research-tools/academic-diagram-prompt/tests" -p "test_*.py" -v
just skills-check
just python-check
just python-test
just evals-check
just ci
```

## Troubleshooting

- **正向提示词出现 `raw_latex_*` 报错**：将 `\theta`、`F_{\theta}`、`\mathbb{R}` 改写为 **Printable Glyph Form**（如 `italic F with subscript θ`、`ℝ^(N×D)`）。
- **合法负向排斥词被误判**：确认所有排斥项仅放在 `[NEGATIVE_CONSTRAINTS_START]`…`[NEGATIVE_CONSTRAINTS_END]` 分区内，不要在正向 Prompt 中写 `do not draw ...`、`no gradients` 或 `black background`。
- **`revise` 后 `lint` 通过但 `check-delta` 报错**：词法检查无法发现拓扑丢失；说明修改误删了 `locked: true` 节点或反转了锁定有向边方向，请恢复锁定拓扑后重编译。
- **无 Python 执行环境的宿主**：接受明确标注 `未运行 CLI 预检（manual checklist only）` 的草稿，按附带的人工清单核对，或在本机运行附带的 `lint - --json` 命令复验。
- **2 轮 Veto 返修后仍有文字细节瑕疵**：按上限立即停止并如实列出残留缺陷，将已定型构图转交下游 `.drawio` / TikZ / SVG 矢量工具做精确文字排版。

## 风险、不做清单与证据边界

**不做清单（Out of Scope）**：

- 不绘制基于 CSV/数值矩阵的实验统计图（折线/柱状/箱线/热力图/期刊导出合规交由 `academic-figure`）。
- 不负责单篇论文精读（交由 `literature-mentor`）；文献综述仅在同时提供论点与 BibTeX 时路由至 `idea-bib-review`，一般多篇文献综合保持在本技能之外。
- 不内置 `.drawio` XML、Mermaid、SVG、TikZ 或 PPTX 矢量代码生成后端；初稿定型后的可编辑精修交由下游矢量工具。
- 不集成需要 API Key 的远程生图 SDK；不复制任何论文原图或私人笔记原文。

**证据边界（Deterministic Verified vs `missing evidence`）**：

| 验证项 | 当前状态 | 说明 |
| --- | --- | --- |
| Python CLI 契约（`validate`/`compile`/`lint`/`check-delta`）、35 组预设×范式编译回读、正负分区隔离、三层 clean-room/隐私检查、静态双向路由锁与全仓 `just ci` | **已验证（本地确定性测试）** | 仅证明包结构、词法/拓扑规则与文档一致性 |
| 词法触发烟雾测试（`reports/trigger-eval.json`） | **已验证（词法烟雾）** | 仅检验描述词面覆盖，不代表真实 LLM 路由准确率 |
| 真实生图模型出图对比（Gemini / Nano Banana、GPT-image 等） | **`missing evidence`** | 尚未执行多模型实图对比实验 |
| 人工审美盲测评分 | **`missing evidence`** | 尚未开展双盲人工评估 |
| 真实模型路由准确率评测 | **`missing evidence`** | 尚未执行端到端模型路由评测 |
| 宿主 Agent `diagnose` 真实零写入工具调用轨迹 | **`missing evidence`** | 已验证 CLI 层零写入快照，尚无宿主工具轨迹测试夹具 |
| 与私人外部文献笔记的逐行文本比对 | **`missing evidence`** | 遵循 clean-room 纪律，私人原件不入库 |
