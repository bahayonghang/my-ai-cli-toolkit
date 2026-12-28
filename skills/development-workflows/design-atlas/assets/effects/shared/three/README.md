# 夜航灯 · Night Watch

静态正视示意见 `still.svg`。实时作品只支持 WebGL2。请从手头已获准的 npm three@0.177.0 包中将以下文件按原路径放进本目录的 `vendor/three/`。不混用 addons 版本。可用 [npm 包地址](https://registry.npmjs.org/three/-/three-0.177.0.tgz) 核对来源，页面不会访问该地址。

- `LICENSE`（MIT，保留声明）
- `build/three.module.js` 和 `build/three.core.js`
- `examples/jsm/postprocessing/Pass.js`

在此目录运行 `python -m http.server 8000 --bind 127.0.0.1`，Windows 也可用 `py -3`。浏览器打开 http://127.0.0.1:8000/ 。直接双击 SVG 无需服务。缺少文件时请补全后刷新。关闭服务用 Ctrl+C。

在 `manifest.json` 的 parameters 里编辑起始值，刷新后「还原」回到这些值。先关掉两个复选框观察原灯。只开窑变釉检查灯座颜色，关掉它再开灯芯泛光，看暖光能否越过提梁内缘。滑杆与键盘均可调节。用「保存画面」导出当前帧 PNG，重开对比。交付整个作品目录和所选参数，别只留图片。

`lamp.js` 负责造型、光线与釉纹，`beacon.js` 负责镜头、绘制与后处理。无随机输入或时间轴。减动下同样只响应显式调节。切到「静态示意」停绘并显示固定图，参数不丢失。画面由文档控制，不拦截滚动。运行条件、来源与许可见清单。
