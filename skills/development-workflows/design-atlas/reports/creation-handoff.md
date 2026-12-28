# Design Atlas · Library 交接

[验收清单](205.md)记录本地 1.0.0 与 `53fc614576d3` 中 0.22.0 的比较、复验及其边界。尚未对外发布。当前的[任务与证据索引](227.md)逐项列出 #218 的首屏、诊断、交互和复核要求。隔离模型结果与实施者的参考回放分开记录。

## 谁维护什么

- 仓库 `bahayonghang/my-ai-cli-toolkit` 维护唯一的 `design-atlas` 入口。安装与发现见 [README](../README.md)，版本取自 [SKILL.md](../SKILL.md)。使用宿主提供的实际加载路径。不得从同名全局副本推断项目安装结果。
- [按问题查找](../references/problem-index.md)给出取舍和反例。先看已有设计契约、平台与真实内容。查找、审核、诊断、配色生成和预览只读。获准实施后保留原业务语义和工作正常的部分。在缺少运行条件时写明证据范围。
- [兼容基线](202.md)由指南维护者复核。每月检查上游，也在依赖、平台、契约或路由改变后复核。按照[查新步骤](203.md)确认组件身份、许可、兼容范围、项目锁和回归结果。报告本身不授予升级或写入权限。
- [案例来源与反例](205-cases.md)定位到各票的原始出处和复测动作。只采用判断方法与独立样例。第三方示例、提示词、图片与字体没有取得统一再分发授权。目录条目和上游软件继续遵循各自的许可。

## 如何核对导出

运行 qiaomu Meta 2.8.1 的下列脚本。将路径占位符替换为本机路径。首次添加 IR 时再导出一次，让资源列表包含 IR 文件本身。把触发输出写到临时文件比较即可，维护者需要更新报告时才写回包内。

```text
python "<meta>/scripts/trigger_eval.py" "<skill-dir>" --cases "<absolute-cases-json>" --output "<outside>/trigger-eval.json"
python "<meta>/scripts/export_skill_ir.py" "<skill-dir>" --output "<skill-dir>/reports/skill-ir.json"
```

输入为 [trigger_cases.json](../evals/trigger_cases.json)。[触发报告](trigger-eval.json)只衡量描述启发式。[1.0.0 模型实测](205-models.md)与[规范和排版复测](217-models.md)分别记录新会话的入口、结论和文件差异。

维护 [30 项规范](../references/systems.md)时，按负责票更新 `assets/systems/`、对应测试及公开核查记录。在[安装复核](217.md)中单独核对身份、来源、状态、关联和旧命令。回查本轮改动可在新目录从 `git archive 911ecd16` 导出 1.0.0 基线。

[原始 Skill IR](skill-ir.json)保留工具输出。版本、所有权、成熟度和生命周期只从包级 manifest 读取，故导出为 null。通用校验器要求的包级 manifest 与 `compatibility.adapter_targets` 均不在本包契约内。保留既有三字段宿主接口、唯一元数据入口和仓库授权边界。未新增清单、适配器或另一套发布流程。导出器的默认用户字段不能代替实际目标用户。输入、排除项、工作流和权限以入口与指南为准，空数组不表示取消限制。Windows 导出的相对路径在其他平台按路径段解析。资源清单只枚举指定类型，验包还须复核样例、测试夹具及目录数据。

## 可移植性和恢复

使用标准库脚本和本地 Markdown。无命令权限时只给方案和待执行步骤。浏览器样例需本地文件访问，原生材质依赖宿主支持。缺少授权或支持时，遵循[材质决策](../references/desktop-materials.md#material-decision)。所有原始执行日志和截图留在包外。

回退时保留现有项目的 DESIGN.md、主题、组件、锁文件与备份。在新目录从 `git archive 53fc614576d3` 提取旧版技能，复核摘要与旧命令，再由维护者恢复原安装来源。若本地升版包复验失败，单独撤回升版提交并重新同步目录、验证版本与评测。不得重置消费项目或抹除失败证据。
