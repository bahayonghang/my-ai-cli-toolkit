# 夜航灯 · 一盏灯的潮汐

直接打开 index.html 可看静态示意、四章图记和细节。实时视图需要 HTTP、Three.js 0.177.0 和 WebGL2。

## 运行与交付

从已获准使用的本地 npm three@0.177.0 包，把以下文件原样放入本目录的 `vendor/three/`，保留子目录。许可见包内 MIT 声明，来源与原创文件许可见 `manifest.json`。不需要安装脚本或外网。

- `LICENSE`
- `build/three.module.js` 和 `build/three.core.js`
- `examples/jsm/postprocessing/Pass.js`

在此目录运行 `python -m http.server 8000 --bind 127.0.0.1`，Windows 也可用 `py -3`。用支持 ES 模块和导入映射的现代浏览器访问 http://127.0.0.1:8000/index.html 。按 Ctrl+C 结束服务。交付整个目录和所选参数，用另一个窗口重新打开，核对正反滚动、直接打开 `index.html#tide`、页尾正视图和返回。

## 改一章

在 `index.html` 修改文字、热点与锚点，在 `watch.css` 调整排版。在 `manifest.json` 的 `parameters.chapters.tide` 把 `glaze` 从 70 改到 96，把 `distance` 从 4.1 缩到 3.65。刷新后跳到「潮纹」看更近、更绿的灯座。按章设置方位角 azimuth（−180 至 180°）、仰角 elevation（2 至 55°）、距离 distance（3 至 16）、目标高度 targetY（0 至 3）、釉色 glaze 和泛光 glow（0 至 100）。全局开关 material、post 分别控制釉层与泛光。

`watch.js` 按实际章节位置更新同一盏灯，选择较近的章节。展开细节只需点一次，滚动不会关闭。没有随机种子或时钟。灯的造型与光照在 `lamp.js`，渲染和释放在 `beacon.js`。

## 暂停与退出

用「静态看图」停绘，再按「恢复实景」回到当前章节。系统减动或 `index.html?static` 直接保留示意图，不加载三维库。缺少模块时补齐后刷新。WebGL2 中断时仍可按章节跳转，浏览器恢复后会重绘。离开页面会清理资源，若进入往返缓存则等到回来时重测。宿主主动移除作品前可在作品文档中调用 `(await import("./watch.js")).destroy()`。再次挂载时重新打开文档。
