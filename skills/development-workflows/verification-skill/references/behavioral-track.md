# Behavioral Verification Track（行为驱动验证轨）

用于为 Web UI、CLI/TUI、桌面端（Electron/Tauri/GPUI 等）、HTTP/RPC 服务或复合应用生成 `<skills>/verify-<app>/`，让冷启动 Agent 能像真实用户一样操作应用、采集硬证据并安全回收资源。

## 1. 五维代码自访谈（Interview the Repo, Not the User）

开始写任何生成物前，先从源码、配置、Makefile/justfile/package.json、README 与现有测试提取以下 5 项；仅当代码无法观察时向用户确认：

1. **Surface（用户触点）**：用户真实接触哪些入口？Web UI、CLI/TUI、桌面窗口、HTTP/gRPC API、移动端还是库？若有多个入口，选定主表面并注明其余表面。
2. **Run（启动与初始化）**：本地如何启动？优先使用仓库自带文档化开发命令，记录端口、环境变量、迁移（migrations）、种子数据（seed data）与本地鉴权方式。
3. **Drive（程序化驱动方式）**：**先复用仓库已有 harness**（Playwright/Cypress、expect 脚本、PTY helper、curl 脚本、已有 debug 端口）；没有时才选通用配方：
   - Web / Electron：浏览器 / CDP / Playwright（优先 ARIA role + accessible name、`data-testid`、稳定路由）。
   - CLI / TUI：POSIX 用隔离 `tmux` 或 PTY 会话；**Windows 原生环境**（无 `tmux`）改用显式受控子进程（如 Python `subprocess` / ConPTY / PowerShell 子进程句柄），严禁依赖不可靠的全局终端状态。
   - HTTP / RPC 服务：原生 HTTP 客户端（`curl` / `Invoke-RestMethod` / 语言内置客户端），明确请求头、状态码与响应体断言。
4. **Observe（可观测证据）**：能采哪些客观证据？带应用身份标识的截图、ARIA 快照、终端完整输入/输出与退出码、HTTP 响应体、结构化日志、落盘文件或数据库只读复查结果。
5. **Isolate（隔离能力）**：能否并发运行两个互不干扰的实例（独立端口、临时数据目录 `DATA_DIR`、独立浏览器 profile）？若不能共享运行，在生成技能里**显式禁止双驱共享实例**——拒绝双驱强于破坏用户当前会话。

### 坏基线处理原则

- 若当前检出版本连构建或启动都失败，**先精确报告或获授权修复基线**，绝不对坏基线盲写错误步骤。
- 若仅缺一个无关紧要的静态占位资产阻塞启动（如 API 从未服务的空静态目录或样例配置），生成技能可将其显式标记为 `verification scaffolding`，并在清理阶段移除。

## 2. 生成 `<skills>/verify-<app>/SKILL.md` 的六大必备章节

生成的 `SKILL.md` 必须包含合法 YAML frontmatter（`name: verify-<app>` 与写清应用名、表面类型及触发条件的 `description`），正文必须全部落为本仓库真实路径、真实命令与真实句柄（零占位符），并包含以下 6 节：

1. **Launch（启动与就绪判据）**
   - 给出从**空数据目录**启动至可用态的精确命令（含迁移与种子数据导入）。
   - **Ready ≠ 进程监听端口**：写明真正可用的就绪信号（特定日志行、首屏可交互元素、迁移完成后的就绪探针），防止数据库健康检查通过但初始化脚本未跑完的假就绪。
   - 包含与 Launch 配对的 Teardown 思路。
   - 短生命周期 CLI/TUI 无需常驻服务：Launch 表示一次性构建二进制或安装依赖，随后每次驱动各自运行在隔离会话/临时目录中。
2. **Doctor（只读健康门禁）**
   - 一条只读检查命令，回答“这个实例值得驱动吗？”：进程存活、版本/构建哈希匹配、端口归属本轮启动实例、数据目录正确、鉴权有效。
   - 指示下游 Agent：**凡察觉异常，先跑 Doctor 再行动**。
3. **Drive（驱动配方与稳定句柄）**
   - 写本仓库真实选择器/命令，不写泛泛示例。
   - 优先使用稳定句柄（ARIA role/name、`data-*` 属性、明确提示词、稳定路由/子命令、结构化 `--format json` 输出），避免脆弱的屏幕坐标、CSS 布局路径或 Tab 键顺序。
4. **Evidence（证据标准与存储目录）**
   - 显式命名证据输出目录（必须**独立于**清理时会删除的实例 scratch 目录）。
   - 写清证明铁律：
     - 走真实用户路径，**禁止**调用内部 setter 或仅测试可见的捷径接口替代用户操作；
     - 同时捕获**用户动作**与**结果状态**，不只截最后一张图；
     - 同步核验**副作用**（落盘文件、数据库只读二次查询、发出消息），不能只信页面上的“保存成功”提示；
     - 仅在生产架构已隔离外部系统的边界处使用 mock；
     - 当安全路径采用 `--dry-run` 或测试模式时，**必须通过实测（文件变更、网络请求、git refs）验证它实际跳过了什么**，绝不轻信参数名称（某些 dry-run 仍会发请求或弹浏览器）。
5. **Cleanup（PID 级安全回收与证据保护）**
   - 精确说明如何停止本次启动的实例与清理 scratch 状态。
   - **严禁按进程名批量误杀**：禁止出现 `pkill -f`、`killall`、`taskkill /im <name>` 等通配杀进程命令；必须记录启动时返回的 PID / 进程组（Windows 用 PID 树句柄，如 `Stop-Process -Id <pid>` 或 `taskkill /PID <pid> /T /F` 仅针对自建 PID）。
   - **清理绝不触碰证据目录**：明确写出哪些 scratch 路径要删、哪个证据目录必须保留。
6. **Helpers（辅助脚本自解释）**
   - 凡随技能附带的辅助脚本，必须具备可执行性（POSIX `chmod +x`；Windows 提供 `python` / `py -3` 等明确解释器调用），且正文完整展示真实调用方式。需要读者逆向源码才能跑通的脚本不算 helper。

## 3. 播种 Feature Map

在 `<skills>/verify-<app>/features/` 创建 `README.md` 及 **3–5 个**核心用户功能文件（从路由、CLI 子命令、菜单或文档提取），严格遵循 [Feature Map Template](feature-map-template.md) 的 4-H2 契约：

- `Sub-features`
- `How to get to it (user POV)`
- `Driving it with <harness>`（以 `Preconditions:` 开头）
- `Gotchas`

若种子数据缺少某条旅程所需前置条件，记录真实失败并将原因写入该功能的 `Gotchas`；**绝不削弱旅程步骤去凑通过**。

## 4. 交付前正向自证（Prove Before Handoff）

在移交前，**按刚刚生成的技能正文从头到尾实跑一遍**：

1. 执行 `Launch` 启动隔离实例；
2. 执行 `Doctor` 确认实例健康且归属本轮运行；
3. 端到端驱动 **1 个**已映射功能（1 个即可证明链路闭环，其余由 Feature Map 供后续运行覆盖）；
4. 采集并落盘该功能的真实证据；
5. 执行 `Cleanup` 回收实例与 scratch 状态；
6. **清理后二次核验**：确认证据文件在指定证据目录中依然完整存在——把证据一并清掉的 Cleanup 直接判定自证失败。
7. 每次失败重试迭代后也必须执行 Cleanup，绝不遗留孤儿进程或占用端口。

### 替身环境差距披露

若自证是在替身环境完成的（例如本地容器代替干净 VM、本地 mock 栈代替远端依赖），必须在移交报告中**逐条列出替身环境自动完成、但真实目标环境不会做的每一项前置步骤**，并明确标注这些步骤在真机实跑前属于**未验证（unverified）**。
