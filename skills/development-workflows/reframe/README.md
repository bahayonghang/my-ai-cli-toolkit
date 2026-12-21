# reframe

当你只能用大白话形容痛点或需求、却叫不出该领域专家真正使用的专业术语时，让代理先从你的原始文件与描述出发——**先消歧、再教 8–12 个按“改变构建方式”排序的高杠杆专家术语、从 2–3 个邻近领域同构借词并指明类比失效点、点出遗漏盲区，最后用新术语重写你的描述并硬停止**，让后续提问、搜索与规划直接落进正确的技术文献空间。

## 安装

使用 Skills CLI 从本仓库安装：

```bash
npx skills add bahayonghang/my-claude-code-settings/skills --skill reframe
```

或在仓库本地通过项目安装器 live-link 到当前项目：

```bash
just install-projects --skill reframe
```

## 你可以直接这样说

- `/reframe 设置页有的字段改完立刻保存，有的要点提交才保存，用户经常丢编辑。`
- 「我不知道这个架构问题在业内专业叫什么，先读一下 `src/sync/`，帮我换一套专业术语并重写我的需求描述。」
- 「这段需求总感觉描述打不到点子上，帮我找找行业标准叫法、看看邻近领域怎么解同类问题，然后用新术语重写给我。」
- "/reframe the settings page saves some fields right away and others only on submit, and people lose edits."
- "Name the real expert concepts behind what we are building in this module, borrow terms from neighboring fields where the analogy holds and breaks, and rewrite my brief with them."

## 前置依赖

- **只读取证与联网核验**：需要宿主的只读文件工具（`Read` / `Glob` / `Grep`）；联网核验引用链接时使用 `WebSearch` / `WebFetch`。无联网环境时自动诚实降级为 `[unverified-offline: <来源>]`，绝不编造链接。
- **可选离线审计器**：`python >= 3.10`（仅标准库，用于运行 `scripts/check_reframe.py` 对 `reframe` 输出做确定性结构、术语采纳与反越界施工审计）。

## 输出契约与权限边界

- **工作流**：`S0 路由锁 → S1 一手只读取证与多义先消歧 → S2 8–12 个按构建影响力排序的专家术语（中文默认英文原词/中文译名双标） → S3 2–3 个邻近领域同构借词与类比失效点 → S4 遗漏盲区 + 术语驱动重写与硬停止`
- **权威边界（Reframe-not-Build）**：严格只读——**不修改业务代码、不输出代码补丁、不写入持久化 `GLOSSARY.md` / `ADR`、不执行变更命令**；交付重写后的描述即停止（后续可直接发送给实施代理，或先用 `in-your-own-words` 对齐目标与成功标准）。
- **三态引用核验（Verify-or-Cut / Honest-Offline）**：联网可用时必须实际打开链接确认页面确实以该含义使用该术语，不符即裁；离线或遇 Paywall/403 阻断时严禁编造 URL，必须使用 `[unverified-offline: <项目/论文/系统>]` 诚实标注并在文末说明缺口。
- **宿主适配说明**：为兼容本仓库 `SKILL.md` frontmatter 白名单，根 `SKILL.md` 不写入 `disable-model-invocation`，亦不附带平台专属 `agents/openai.yaml`；若你在 Cursor / Claude Code / Codex 中希望严格仅限 `/reframe` 显式调用，可在宿主本地配置中按需开启。

## 参考与致谢

本技能在语义与方法上受以下开源项目启发（按机制提炼与重铸，未照搬上游正文，遵循各自开源许可）：

- `cursor/plugins@reframe (pstack); backnotprop/pstack@reframe; Yeachan-Heo/oh-my-claudecode@reframe; mattpocock/skills@domain-modeling; deanpeters/product-manager-skills@problem-framing-canvas`

## 验证命令

```bash
# 对 reframe 输出文本做离线确定性审计（支持文件或 stdin `-`，多义场景可加 --ambiguous）
python skills/development-workflows/reframe/scripts/check_reframe.py -

# 运行包内单元测试
python -m unittest discover -s skills/development-workflows/reframe/tests -p "test_*.py" -v

# 运行 Qiaomu Meta Skill 包门禁、Skill IR 导出与触发评测
python ~/.agents/skills/qiaomu-meta/scripts/validate_skill.py skills/development-workflows/reframe
python ~/.agents/skills/qiaomu-meta/scripts/export_skill_ir.py skills/development-workflows/reframe --output reports/skill-ir.json
python ~/.agents/skills/qiaomu-meta/scripts/trigger_eval.py skills/development-workflows/reframe --cases evals/trigger_cases.json --output reports/trigger-eval.json
python ~/.agents/skills/qiaomu-meta/scripts/release_check.py skills/development-workflows/reframe --phase local

# 同步生成文档并跑仓库全量 CI
just docs-sync
just ci
```

## Troubleshooting

| 现象 | 原因 | 解决方法 |
| --- | --- | --- |
| 术语列表塞满泛化常识词（如“用户体验”“性能优化”） | 未按「能否改变构建决策」严格筛选，为凑数量注水 | 按 `Leverage-not-Padding` 原则裁掉不改变架构/数据模型/边界的泛词，保留 8–12 个真正高杠杆的领域术语 |
| 离线或受限环境下模型编造看似合理的 `https://...` 链接 | 强行满足链接格式而跳过核验 | 按三态核验契约切换为 `[unverified-offline: <真实项目/论文/系统>]` 并在文末明示 `missing link verification`，或直接裁掉无法确认的来源 |
| 邻近领域只讲相似之处、漏写类比失效点 | 忽略约束差异容易导致跨领域硬搬翻车 | 运行 `check_reframe.py` 检查 `missing_analogy_breaks`，为每个邻近领域补齐具体的约束断裂条件 |
| 重写后的描述仍然是原来的大白话、没用上新术语 | 术语教学与最终重写脱节 | 运行 `check_reframe.py` 检查 `rewrite_term_adoption_low`，确保重写描述直接嵌入前文核心术语 |
| 改完词后顺手开始改代码或写 `GLOSSARY.md` | 越界破坏 `Reframe-not-Build` 只读硬停止边界 | 删去代码补丁与文件变更；持久化词汇表交由领域建模流程，动手前目标对齐交由 `in-your-own-words` |
