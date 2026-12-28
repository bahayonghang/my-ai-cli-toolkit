# #205 · Windows 最小工作台

**Track B 已通过。** 2026-12-28 UTC 在 Windows 11 build 26300 使用未修改的 GPUI 0.3.0 实测。先在非输入桌面验几何与事件，再按用户对 #205 的明确授权短暂使用当前交互桌面，检查真实前台窗口的可见像素、鼠标和键盘。两次使用同一份锁文件和源码。此授权仅适用于本次验收。

## 环境和版本

- 首轮非输入桌面预检发现一个活动控制台、Default 桌面和两台显示器。DWM 合成与透明效果开启，高对比关闭。可用图形设备为 Intel 和 RTX 5090 Laptop，未确认具体呈现适配器。已发现 PresentMon 2.6.1，未验证现有权限足以完成前台采样。该阶段没有接管前台、切换桌面、改动系统偏好、截图、申请捕获或提升权限。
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

## Track B · 前台实测与重放

**run**　由原始工程在独立目录按上文构建。确认本轮桌面使用权限后，给进程单独的应用数据目录，运行 `target/debug/atlas-workbench.exe --track-b`。首轮取点竖线穿过左栏文字，控件计数不符，脚本在发送输入前关闭样例。将取点移至按钮右侧空白后复测。

每个检查点核对归属 PID、前台 HWND、可见状态、DWM 遮蔽标志、上方窗口与客户区交集和九点命中。仅取屏幕中该窗口的客户区。取证宿主调用 `SetProcessDpiAwarenessContext(-4)` 返回 0（错误码 5），改在读取任何矩形前设置取证线程为 Per-Monitor V2，并逐帧用 `AreDpiAwarenessContextsEqual` 验证。全程 DPI 120、缩放 125%，客户区 1100 × 750 物理像素，位置、壁纸和系统设置不变。20 次取样均为目标窗口前台无遮挡。DWM 背板属性均为 2，浅色属性 0，OLED 为 1。

| 操作 | 实际像素及交互 |
| --- | --- |
| 默认，Tab 两次、Enter，Esc 后再 Enter | 初始 Mica。选中 Reviews，Esc 收起后 Menu 显示键盘焦点环。重开仍选中 Reviews。焦点框宽度从 225 到 70 再回到 225 物理像素。 |
| 实际点击 Archive 和 Reviews | 选中底色和焦点跟随点击，右侧标题同步。之后切换材质保留 Reviews。 |
| 打开应用减透明，点击已禁用的加强保护层，再解除限制 | Mica 取样带有 8 种壁纸着色，退为单一 `#F3F3F3`。禁用项点击前后整幅客户区零像素差。解除后回到原 Mica 色带。 |
| 选合成玻璃，打开加强保护层，再减透明 | Airy 取样带有 285 种颜色。减透明后保留 Airy 请求，实际为 Solid。材质和加强保护层均显示不可用，尝试点击二者没有像素变化。 |
| 叠加 OLED，先解除减透明，再解除 OLED | 前两步底色均为单一 `#000000`。解除 OLED 后恢复 Airy 和加强保护层。关闭保护层后可选回系统材质，重复 Esc 和鼠标展开仍保持选中项。 |

取样位于客户区物理 y=25、x=16 至 1083，避开圆角和边线。Mica 各通道范围为 R 249、G 240–241、B 238–244。Airy 为 R 156–226、G 189–215、B 234–255。比较恢复前后同一取样线，各通道差值不超过 2。对可见选中文字实心像素和选中底色按相对亮度复算，浅色 10.96∶1，黑色模式 10.06∶1。焦点环相对选中浅蓝底为 4.93∶1。逐图检查文字、禁用提示和还焦，未将属性值当作颜色。

## 后续复测条件

1. 默认使用独立交互桌面。仅在用户明确授权的时间和范围内使用当前桌面。无权限、目标失焦或遮挡时停止，勿向其他应用发送输入。
2. 按 [Windows GPUI 第 4 节](../references/gpui-windows.md#4-non-intrusive-native-window-verification-protocol) 让取证进程或实际采样的线程先设 Per-Monitor V2 DPI 感知。每次核对前台 HWND、无遮挡、DPI、客户区尺寸、背板与暗色属性。重做表中操作并检查真实点击、焦点环、选中项、禁用状态和恢复。默认应见 Mica，背板为 2，浅色为 0。
3. 取客户区顶部预留的 40 逻辑像素空带，在同一条水平线上比较底色。系统材质应有壁纸色差，轻盈应出现应用自绘渐变，减透明应变为一致的 `#F3F3F3`，OLED 应为 `#000000`。检查保护层下文字与焦点。在无色差壁纸、遮挡或状态不明时保留未验证，不能用 DWM 的 2 判定纯色通过。
4. 样例没有 GPUI 动效，折叠和切换均即时完成。PresentMon 2.6.1 非提权预检退出 1，未产生 CSV。没有采集空闲预算或冷启动数据。需要核对 GPUI 动效时按同节用 PresentMon `--v1_metrics` 仅统计目标进程，预热 5 秒，随后 60 秒空闲期取 `max(Dropped == 0 的行数, Runtime == DXGI 的行数)`，上限 1 帧。另记冷启动和首次 DXGI 耗时，无显示行时冷启动记 null。没有采样不能填零。
5. 执行完成后关闭样例并归还前台。此次程序正常退出，原前台窗口恢复。未更改系统透明度、捕获权限或上游组件。原始客户区截图与测量数据留在包外。
