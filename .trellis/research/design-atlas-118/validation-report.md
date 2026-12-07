# design-atlas 0.12.0 包校验与触发评测报告

- 校验日期：2026-12-07
- 目标包：`skills/development-workflows/design-atlas`（`version: 0.12.0`）
- 本报告位于 `.trellis/research/design-atlas-118/`，不污染技能包目录；输出中所有本机绝对路径均已脱敏为仓库相对路径。

## 1. `qiaomu-meta` `validate_skill.py` 实测结果与有意偏离说明

执行命令（已脱敏）：

```bash
python <qiaomu-meta>/scripts/validate_skill.py "skills/development-workflows/design-atlas"
```

退出码：`2`（`ok: false`）

脱敏 JSON 摘要：

```json
{
  "ok": false,
  "root": "skills/development-workflows/design-atlas",
  "failures": [
    "missing required file: manifest.json",
    "agents/interface.yaml missing compatibility.adapter_targets"
  ],
  "warnings": [
    "README may be missing natural examples",
    "README may be missing verification commands",
    "README may be missing troubleshooting",
    "adapter target not declared: openai",
    "adapter target not declared: claude",
    "adapter target not declared: generic",
    "adapter target not declared: agent-skills-compatible",
    "evals/trigger_cases.json missing; recommended for production/library packages",
    "script has no argparse help or internal-module marker: palette.py"
  ]
}
```

### 有意仓库契约偏离披露

1. **`missing required file: manifest.json`**：本仓库的技能根目录契约以 `SKILL.md` frontmatter（由 `just skills-check` / `scripts/check_skill_frontmatter.py` 校验）与目录级 `assets/catalog/manifest.json` 为真源，刻意不在技能根目录额外放置 `qiaomu-meta` 专用的 `manifest.json`（延续 0.11.0 既定决议）。
2. **`agents/interface.yaml missing compatibility.adapter_targets`**：本仓库多份发布契约测试（`tests/test_ink_paper.py`、`tests/test_gpui_contract.py`、`tests/test_release_0120_contract.py`）严格锁定 `agents/interface.yaml` 仅保留三键 `["display_name", "short_description", "default_prompt"]`，故刻意不添加 `compatibility.adapter_targets`。
3. **关于 `warnings`**：`trigger-cases.json` 与评测产物刻意存放在 `.trellis/research/design-atlas-118/` 而非技能包 `evals/` 内，避免污染技能包及影响 `scripts/check_skill_evals.py`；`palette.py` 是供 `design_catalog.py` 调用的内部纯算法模块；`README.md` 已包含中文自然语言示例请求、完整验证/CLI 命令与限制章节。

## 2. `qiaomu-meta` `trigger_eval.py` 触发边界评测

- 输入用例：`.trellis/research/design-atlas-118/trigger-cases.json`（保留 0.11.0 全部 29 条用例，新增 10 条 0.12.0 正例与近邻负例，共 39 条）
- 输出明细：`.trellis/research/design-atlas-118/trigger-eval.json`
- 实测结果：
  - `ok: true`
  - `threshold: 0.34`
  - `missing_description_concepts: []`（6/6 必需概念全部命中）
  - `summary`: `total: 39`, `passed: 39`, `false_positive: 0`, `false_negative: 0`, `pass_rate: 1.0`
  - 既有 0.11.0 触发用例零回退，0.12.0 新增用例（`style:native-glass`、OLED、Tauri 原生背景、macOS Swift/AppKit、HyperGlass、双栏设置页及 4 项近邻负例）全量通过。

## 3. 缺失证据（Honest Disclosure）

- `trigger_eval.py` 为基于 `SKILL.md` `description` 概念覆盖率的确定性词法代理评分，不构成真实模型/宿主实时路由证据（`missing evidence`）。
- 行为评测集 `evals/evals.json`（ID 1–71）通过仓库 schema 校验与契约断言，未执行 live provider-backed 模型生成评分（`missing evidence`）。
- 跨平台实机窗口渲染（Windows 10、macOS 26 / 13–15、Tauri 多端、Swift/AppKit、实机 HyperGlass GPU 管线）未在本轮环境中运行（`missing evidence` / `未验证`）。
