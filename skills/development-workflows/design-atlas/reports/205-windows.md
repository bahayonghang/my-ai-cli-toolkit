# #205 · Windows 最小工作台

**核心待验，暂缓 1.0.0。** 2026-12-27 在 Windows 11 build 26300 上构建了未修改的 GPUI 0.3.0，并在新建的非输入桌面运行隐藏窗口。已测窗口状态、控件逻辑、布局与事件。缺独立、可见且无遮挡的交互桌面，**Track B 没运行**。无法据此确认 Mica 可见、纯色遮挡完整、原生前台交互或空闲呈现预算。

## 环境和版本

- 预检发现一个活动控制台、Default 桌面和两台显示器。DWM 合成与透明效果开启，高对比关闭。可用图形设备为 Intel 和 RTX 5090 Laptop，未确认具体呈现适配器。已发现 PresentMon 2.6.1，未验证现有权限足以完成前台采样。没有接管前台、切换桌面、改动系统偏好、截图、申请捕获或提升权限。
- **source**　按 [#202](202.md) 核对 [GPUI v0.3.0](https://github.com/zed-industries/gpui/tree/v0.3.0)。Windows 目标的 Cargo 元数据显示 `gpui`、`gpui_platform`、`gpui_platform_windows`、`gpui_renderer_d3d11` 均为 crates.io 0.3.0、Apache-2.0，包内 `.cargo_vcs_info.json` 均指向 `531fd5df2f7f`。在解析到的 [D3D11 源码](https://github.com/zed-industries/gpui/blob/v0.3.0/crates/gpui_renderer_d3d11/src/directx_renderer.rs#L1085) 确认 `CreateTargetForHwnd(hwnd, false)`。遵守 ADR-0005，不给同一窗口再挂第二个同槽目标。HyperGlass 始终不可用，未启用屏幕捕获功能。
- **run**　x86_64-pc-windows-msvc，开发构建，调试信息关闭。默认 Rust 1.99.0 在 `gpui-macros 0.3.0` 的 `trim_prefix` 调用报 E0658。改用本机已安装的 rustc / Cargo 1.100.1 后通过，未改全局默认工具链。这是实测组合，未测最低 Rust 版本。未引入 GPUI Kit、Fast 或第三方应用。历史 `gpui-pre 0.3.15` 实测仍限当时的项目和系统。
- [原始工程](../tests/fixtures/windows-workbench/)含 [入口](../tests/fixtures/windows-workbench/src/main.rs)、[宿主适配](../tests/fixtures/windows-workbench/src/host.rs)、[开关与单测](../tests/fixtures/windows-workbench/src/settings.rs)、[事件脚本](../tests/fixtures/windows-workbench/src/probe.rs) 和 [隔离启动器](../tests/fixtures/windows-workbench/hidden_probe.py)。[Cargo.lock](../tests/fixtures/windows-workbench/Cargo.lock) 记录所有目标的依赖与校验和，按 UTF-8、LF 计算 SHA-256 得 `97302fa6234b93518cc9106d6663a2408e1cb23c02be5b24556799db9792e5d3`。仅附原创样例和依赖元数据。

## 重建与隐藏窗口复跑

把 `<skill-dir>` 换成实际技能目录。将 `<skill-dir>/tests/fixtures/windows-workbench` 整个复制到独立工作目录，进入副本。需要 Windows MSVC 构建工具、已安装的 Rust 1.100.1 和对应 Windows 依赖缓存。保留锁文件，缓存不足时单列缺件。使用 Python 3（本次为 3.14.7，Windows 也可用 `py -3`）。常规 CI 只核对包内文件和锁摘要，不构建应用。

```text
cargo +1.100.1 metadata --format-version 1 --filter-platform x86_64-pc-windows-msvc --locked --offline
cargo +1.100.1 test --locked --offline -j 4 --target-dir target
cargo +1.100.1 build --locked --offline -j 4 --target-dir target
python hidden_probe.py target/debug/atlas-workbench.exe
```

启动器只运行自行构建的夹具。它创建短期桌面，不申请切换权限，用 `lpDesktop` 启动 `--probe`，重定向子进程应用数据目录，30 秒超时只终止本次子进程。窗口用独立 ID 隐藏创建，只对自己的 HWND 做无激活定位。检查点要求 `IsWindowVisible` 为假。程序直接向该 GPUI 窗口分发按下、释放和指针事件，读取布局、焦点及自身 DWM 属性。退出码 0 且输出 `PASS hidden GPUI event and layout replay` 才表示这段回放完成。

## 观察 · run，仅隐藏窗口

初态为本地固定记录 042，选中 Samples，焦点在侧栏开关。窗口实测 1100 × 750 物理像素，缩放 1.25，GPUI 视口 880 × 600。单测 1 项通过，原生进程回放记录 15 个键盘或初态观察点、3 个指针观察点。

| 操作 | 观察 |
| --- | --- |
| 默认系统材质，Tab 两次后 Enter，Esc 再 Enter | GPUI 选择 Mica。Reviews 成为第 2 项，收起时焦点回开关。实际侧栏宽度 204 → 80 → 204 逻辑像素，重开仍选中 Reviews。 |
| 从开关按 Tab 六次，连续两次 Enter | 减透明开启时转 Solid，解除后回 Mica。DWM 背板属性一直为 2，单看该属性无法区分两种结果。 |
| Shift+Tab 两次，Enter 选择轻盈，再 Tab 和 Enter 加强保护层 | 应用选择 Airy，以自身渐变和局部柔光绘制。高级选项 Stronger wash 打开。 |
| 开减透明，Shift+Tab，随后 Tab 两次开 OLED | 退为 Solid。逆向焦点跳过已禁用的材质和高级选项，回到 Archive。再切 OLED 为 Black。 |
| 先关减透明，再关 OLED，返回高级选项 | 仍受 OLED 限制时保持 Black。两者解除后恢复 Airy 和已存加强值，能重新关闭加强并切回 Mica。DWM 暗色属性在 OLED 时为 1，其余为 0。 |
| 指针点击 Samples，再点两次侧栏开关 | 选中第 1 项，侧栏再次收起、展开，选中项保持。 |

首轮只设置元素的停靠属性，Tab 未能选中目标，改为在跟踪的 `FocusHandle` 上启用键盘停靠后复测通过。补查发现 GPUI 隐藏创建会延迟应用布局，最初视口无效，系统暗色属性也和浅色样例不符。改为显式无激活设置客户区尺寸、校验视口，在窗口创建、外观回调、激活和切换设置时同步本窗口暗色属性，再从初态跑完上表。未测试真实系统切换、UIA、可见渲染或高对比配色。

## Track B 恢复条件与动作 · 未验证

1. 只在独立可用的交互式 Windows 桌面、支持 Mica 且已有必要取证权限时复测。保持同一壁纸、数据、缩放和视口。给测试进程使用独立应用数据目录，运行 `target/debug/atlas-workbench.exe --track-b`。该模式打开可见窗口。条件缺失时停止，不在用户桌面执行。
2. 按 [Windows GPUI 第 4 节](../references/gpui-windows.md#4-non-intrusive-native-window-verification-protocol) 让取证进程先设 Per-Monitor V2 DPI 感知。每次核对前台 HWND、无遮挡、DPI、客户区尺寸、背板与暗色属性。重做表中操作并检查真实点击、焦点环、选中项、禁用状态和恢复。默认应见 Mica，背板为 2，浅色为 0。
3. 取客户区顶部预留的 40 逻辑像素空带，在同一条水平线上比较底色。系统材质应有壁纸色差，轻盈应出现应用自绘渐变，减透明应变为一致的 `#F3F3F3`，OLED 应为 `#000000`。检查保护层下文字与焦点。在无色差壁纸、遮挡或状态不明时保留未验证，不能用 DWM 的 2 判定纯色通过。
4. 样例无循环动画。空闲预算此次没运行。需要核对 GPUI 动效时按同节用 PresentMon `--v1_metrics` 仅统计目标进程，预热 5 秒，随后 60 秒空闲期取 `max(Dropped == 0 的行数, Runtime == DXGI 的行数)`，上限 1 帧。另记冷启动和首次 DXGI 耗时，无显示行时冷启动记 null。没有采样不能填零。
5. 关闭本次测试进程，移除独立工程、测试数据与构建目录即可回退。没有安装到用户技能目录或变更系统设置。保留失败原因和重测结果后再复核升版条件。
