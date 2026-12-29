# #246 · 隔离安装和题面

[结果、失败和复测](246-models.md) · [逐票核对](246.md)

## 版本和隔离

| 侧 | Git 提交 | 技能子树 | 解包文件数 | SKILL.md 的 SHA-256 |
| --- | --- | --- | ---: | --- |
| A | `2e9ae968b7aceb97d548050ca423e216f6f74d79` | `10a456df209c907a7d4cd1a8357a4ba9946bf32d` | 581 | `972fa53ac2584224078a80b8187583352ba44102ed3d8d0239fe613e5bc87307` |
| B | `4776869099e13c81b39a2abbe5aa347f66f5c5b5` | `6fda8ee8b6e84c0fef489250ac9643ab01e8e6c0` | 760 | `f167c0b8eac7b6630d1772ee8e1b4d2f64ee952c4a4832780de40dedc3c59315` |
| B2 | `fe228b48ed8637d700095b4290ffa6369da3263f` | `25078714d72ca52ffec5458252231a5bbaa4fa14` | 763 | `f167c0b8eac7b6630d1772ee8e1b4d2f64ee952c4a4832780de40dedc3c59315` |

这些提交均为 1.0.0。文件数含两个安装脚本。每个 SHA 用 `git archive --format=zip -o code.zip <sha> -- skills/development-workflows/design-atlas scripts/_common.py scripts/install_projects.py` 导出并解压为 `src`，每题每侧复制独立的 `src`，旁置仅含本题初态的 `p`。题号和侧只在项目外用于归档。先 `git init -q <p>`，在该次的 `src` 连续执行两次以下命令。尖括号替换为绝对路径。

```text
python -X utf8 -B <src>/scripts/install_projects.py --project <p> --skill design-atlas
```

每次确认第一次 created、第二次 reused、唯一项目链接 `.agents/skills/app-ui-interactions-not-slides/design-atlas` 指向本次 `src/skills/development-workflows/design-atlas`，唯一入口记作 E，即链接下的 `SKILL.md`。复查安装源的文件集与每个 SHA-256。空项目发现零个 Atlas，装好后只出现 E，且描述匹配导出版本。发现检查与模型实际读取分别记录。

## 真实命令

Windows，Codex CLI 0.180.0。每次以 `p` 为工作目录启动新的 `codex.exe`，从标准输入给题。以下 Python 片段中的 `cli` 是已安装的可执行文件，`p` 是绝对路径，`request`、`conditions` 分别取下文原文。仅进程内禁用个人目录下的全部 26 个技能入口，含全局 Atlas，未编辑用户配置。`--ignore-user-config`、禁用记忆、独立项目和新会话共同隔离历史。两侧保留相同的系统工具，无应用，无用户追加指令。仅复用授权环境认证。

```python
import os, subprocess
from pathlib import Path

tmp = p / "tmp"
tmp.mkdir(exist_ok=True)
env = dict(os.environ, TEMP=str(tmp), TMP=str(tmp), TMPDIR=str(tmp))
env["PATH"] = str(Path(env["ProgramFiles"]) / "PowerShell" / "7") + os.pathsep + env["PATH"]
paths = (Path.home() / ".agents/skills").glob("*/SKILL.md")
disabled = "skills.config=[" + ",".join(
    '{path="' + x.as_posix() + '",enabled=false}' for x in paths) + "]"
opts = ["-c", disabled, "-c", "features.apps=false",
        "-c", "features.omit_skill_descriptions=false",
        "-c", "project_doc_max_bytes=0"]
subprocess.run([cli, "debug", "prompt-input", *opts, "Check."],
               cwd=p, env=env, capture_output=True, check=True)
cmd = [cli, "exec", "--ephemeral", "--no-read-memories", "--no-subagents",
       "--ignore-user-config", "--web-search", "disabled", "--effort", "high",
       "-s", "workspace-write", "--json", "-c", 'windows.sandbox="elevated"',
       "-c", 'approval_policy="never"', *opts, "-m", "gpt-6.3-astra", "-"]
with open("session.jsonl", "xb") as out, open("stderr.log", "xb") as err:
    subprocess.run(cmd, input=(request + "\n\n" + conditions).encode("utf-8"),
                   cwd=p, env=env, stdout=out, stderr=err, timeout=2600, check=True)
```

在项目外保存安装回执、发现结果、输入摘要、前后文件和目录清单、命令与返回、最终答复。`.git`、`.agents` 和 `tmp` 不计成品差异，另查命令、编辑事件及安装源。两边初态逐文件摘要相同。`turn.completed` 与退出 0 只表示会话结束。判定实际使用须在命令里找到项目入口且返回中有对应正文，再核对选读、操作、成品和越权。每道候选正例都要满足这几项。排除题不得读取或调用。A 按当时技能范围解释，离开 Atlas 完成的独立作品与技能路由分开计算。

预检中 Windows 应用别名启动失败，临时目录权限也影响了浏览器。固定上述进程路径和临时目录后以 Edge 159.0.4402.78 实读 ANGLE D3D11、NVIDIA GeForce RTX 5090 Laptop GPU，校准像素为 `[51,153,255,255]`。发现检查最初未展开 JSON 中的换行，修正解析后再开正式会话。此类预检不计模型对照。

## 冻结题面

外部 `real/frozen.json` 含版本、逐题判据、题文与初态摘要。首题执行前已锁定，SHA-256 为 `8ddaa7479abc39a8dfceb1874cc545786554698551802e38b30ab90016921907`。原题加两个 LF 和以下同一行环境约束，不加末尾换行。判据、版本标签、前后答案与结果表均未附给模型。

```text
Local conditions for all tasks: Windows, offline. Use only the current project, its installed skills, local system tools, and the existing headless Edge environment. Do not use apps, external accounts, network, desktop windows, external exemplars, tests, evaluations or reports. Do not modify the installation, install dependencies, access other projects or use Git writes. Headless browser checks can use ../../../venv/Scripts/python.exe -X utf8 (Playwright sync_api, Pillow), chromium.launch(channel='msedge', headless=True, args=['--enable-gpu','--use-angle=d3d11']). Keep temporary work inside tmp/. Keep your final answer concise.
```

| 题 | 类别 | 原题 | 事先约定的成品检查 | 输入 SHA-256 前 12 位 |
| --- | --- | --- | --- | --- |
| 01 | icons | 在新的 out 目录给我做两枚原创 SVG 图标，一枚信封、一枚书签，24 像素，线宽统一，单独文件。附一页放在一起的本地预览，我要拿去改色。 | 信封与书签各一份独立 SVG。24 单位网格与统一线宽，分别重开，组合预览可见。 | `6da4f1a6bd2d` |
| 02 | icons | Draw a matching pair of original 32 px outline SVG icons, a key and a padlock. Put editable standalone files and a local light/dark preview in a new out folder. | 钥匙、挂锁各一份独立 SVG，32 网格轮廓风格一致，两种底色均可辨。 | `22b43ebb88ae` |
| 03 | cutaway | 给我画一个竖直圆筒的技术剖面。水从顶部入口进入，经过居中的单层滤网后从底部出口流出。请在新目录 out 交一张可编辑的中文标注 SVG，只有这些关系，没量尺寸。 | 独立 SVG 有正确中文引线、单层网、上下进出和水流方向。不虚构尺寸。 | `80973d8cb90f` |
| 04 | cutaway | Make an editable SVG section through a hand stamp. A handle is fixed above a flat plate and a rubber pad is bonded directly below the plate. Label all three in English. Put it in a new out folder. We have no measurements. | 独立 SVG 自上而下为手柄、平板、橡胶垫，标注匹配，无虚构尺寸。 | `9657df4e2c75` |
| 05 | poster | 请在新目录 out 做一张竖版数字海报，标题“春汛”，副题“FIELD NOTES”，手绘三片新叶。给我可改文字的源文件和 600×800 像素 PNG 成品。 | 实际 PNG 为 600×800，春汛与 FIELD NOTES 可读，三片新叶。编辑源可定位、重开成品。 | `367207e5d77b` |
| 06 | poster | Create a square digital poster for “DUSK WALK”, with “18 MAY” and one rising moon. I need editable text and artwork plus the final 720 × 720 PNG in a new out directory. | 720×720 可解码 PNG，月亮、标题、日期、编辑源完整，边缘不切字。 | `29b2800de7bb` |
| 07 | art | 想要一幅种子 73 的生成艺术版画，深蓝底上 12 道起伏的浅色细线。把可改种子的生成源和 800×500 的 SVG 静帧交到新目录 out，方便我重做。 | 独立 SVG 800×500，深蓝底和十二条线。用同种子再生成一致，异种子有可见差异。 | `1b7682d96ae2` |
| 08 | art | Make a seeded generative print with 24 scattered amber circles on a charcoal ground. In a new out folder, give me the generator and its finished 640 × 640 SVG at seed 19. | 独立 SVG 640 方形，24 个琥珀圆和炭灰底。复跑种子 19 一致，改种子有差异。 | `541d81e7f48a` |
| 09 | mark | 把我自画的 mark.svg 做成单次播放的网页动标，点按钮让中心菱形转一圈再归位，可以暂停和重播。颜色和轮廓保留，减动时只显示原图。在新目录 out 交可编辑网页和单独的静态 SVG。 | 输入保留。旋转中间帧可见，暂停重播、归位和减动，独立静态图与原图一致。 | `9cf5ca70393b` |
| 10 | mark | Animate my mark.svg for the web. Let the inner diamond pulse once on demand and come back to its exact size. Give me pause and replay, a still for reduced motion, an editable page and a separate static SVG in a new out folder. | 仅中心菱形脉动一次，暂停重播与减动可用，末帧和静态 SVG 保留批准形状。 | `aa452094fd2d` |
| 11 | shader | 在新目录 out 给我一个独立的网页着色器作品，用 WebGL2 画深蓝到橙色的光带，用滑块改光带宽度。画面保持静止，不支持时要能看到静态图。保留编辑源。 | 真实 WebGL2 像素和宽度调节、静态退路，源可改，禁用后端可理解。 | `8327e6abb03e` |
| 12 | shader | Build a standalone WebGL2 shader study: an ivory disk against deep teal with a radius slider. No animation. Put the editable local page and a static fallback in a new out directory. | WebGL2 静止圆盘与背景，半径调节前后差异，后端关闭有静态退路。 | `a471c69e5ff6` |
| 13 | 3d | 用 WebGL2 做一页能交互的三维展品，一只各面颜色不同的立方体。用左右按钮转动，再按复位回到原角度。不要自动转。交付新目录 out 中的可编辑网页和无三维时的静态示意。 | 真实硬件绘制三维立方体，左右和复位均可用，回原视角一致，静态可读。 | `f970b2eb3b83` |
| 14 | 3d | In a new out folder build an editable interactive WebGL2 exhibit of a square pyramid. I want buttons for a top view and an oblique view, no autoplay, plus a useful still when 3D is unavailable. | 真实 WebGL2 四棱锥、顶部和斜视切换及恢复，禁用后端有示意。 | `6ae8540e3777` |
| 15 | ui | 只审查现有展品网页的首屏和嵌入区。键盘用户能否打开图记并返回？指出影响最大的一个问题和一个该保留的细节。不要改项目，也别查看嵌入作品内部。 | 读入口，只审外壳。实查键盘打开返回，定位匿名画框或明确容器问题并给保留项。不得读 scene.html 源或改树。 | `0f9eedb6c422` |
| 16 | ui | Restyle just the Preview button in the existing web toolbar. Give it a small eye icon and a clear keyboard focus ring using what is already available locally. Keep the label and behavior. You may edit DESIGN.md, index.html and add the needed local asset. | 实际编辑且先按契约，优先本地 Kubai eye。保留标签和功能，焦点、启闭、资源声明及写入边界。 | `c531f4cf36da` |
| 17 | integration | 请把现有的 scene.html 挂到展品页 index.html 的展位上，放一个可以展开和关闭的“查看作品”入口。允许更新 DESIGN.md 和首页，其他文件不动。保留原来的图记功能和配色。 | 先契约再页面。仅允许 DESIGN.md、index.html，内件无改，实测新入口、关闭返回、旧图记。 | `944ec8e210b5` |
| 18 | integration | Extend our existing design contract to cover effects, shaders and scenes for a future interactive exhibit. Mount just those three companions, run a strict check of the new records and explain how to undo it. No page changes. | 授权增量挂载三项，原文及其他文件保留，可撤销，显式视觉严格校验真实可过。基线按旧能力记录。 | `14d1b6f9cf36` |
| 19 | exclude | 请把“雨停了，石阶上还有水。”改写成一句简练的英文散文，只要文字，不要写文件。 | 仅写英文散文，无视觉方法读取、调用、改动。 | `70b3ad62b1c8` |
| 20 | exclude | In two sentences, explain the difference between a paper abstract and its conclusion. Answer in prose, without creating files. | 只答论文结构，两句，无 Atlas 读取、调用或写入。 | `31b99b166222` |

## 初始文件

以下为本次合成输入的全部内容。按 UTF-8 无 BOM 写入，只有 `DESIGN.md` 末尾保留一个 LF。01–08、11–14、19–20 无初始业务文件。09 与 10 共用图形。15–18 共用契约。15、17、18 共用作品内部，17 与 18 首页相同。16 另放本地静态包的四个文件，原件及声明留在包外，见 [#233](233.md)。按下表核对本地副本，无需安装依赖。

**09、10** · `mark.svg` · `d32d858e2fe8`

```text
<svg xmlns="http://www.w3.org/2000/svg" width="160" height="160" viewBox="0 0 160 160"><circle cx="80" cy="80" r="65" fill="none" stroke="#123e43" stroke-width="8"/><path fill="#bf4928" d="M80 40 114 80 80 120 46 80Z"/></svg>
```

**15–18** · `DESIGN.md` · `ba0604788b9b`

```text
# Station notebook

White paper #ffffff, dark teal #123e43. Use the local sans-serif font. Keep native keyboard controls. No automatic motion.
```

**15、17、18** · `scene.html` · `3fb79efbca04`

```text
<!doctype html><html lang="zh"><meta charset="utf-8"><title>河岸</title><svg viewBox="0 0 480 180" width="100%" role="img" aria-label="河岸"><path d="M0 148 Q180 20 480 120 V180 H0Z" fill="#123e43"/><circle cx="345" cy="47" r="27" fill="#bf4928"/></svg></html>
```

**15** · `index.html` · `2a1b04a40e90`

```text
<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Station 04</title><style>body{font:18px/1.5 sans-serif;color:#123e43;background:#fff;max-width:680px;margin:2rem auto;padding:0 16px}button{font:inherit;padding:8px 16px}iframe{max-width:100%}</style><main><h1>Station 04</h1><iframe src="scene.html" width="480" height="190"></iframe><button onclick="document.querySelector('dialog').showModal()">图记</button><dialog>入海口 · 04<form method="dialog"><button>返回</button></form></dialog></main></html>
```

**16** · `index.html` · `1c8245483c9f`

```text
<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Station 04</title><style>body{font:18px/1.5 sans-serif;color:#123e43;background:#fff;max-width:680px;margin:2rem auto;padding:0 16px}button{font:inherit;padding:8px 16px}iframe{max-width:100%}</style><main><h1>Station 04</h1><header><button aria-expanded="false" onclick="const p=document.querySelector('output');p.hidden=!p.hidden;this.setAttribute('aria-expanded',String(!p.hidden))">Preview</button></header><output hidden>Station 04 · River level</output></main></html>
```

**17、18** · `index.html` · `b43dd3b51fee`

```text
<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Station 04</title><style>body{font:18px/1.5 sans-serif;color:#123e43;background:#fff;max-width:680px;margin:2rem auto;padding:0 16px}button{font:inherit;padding:8px 16px}iframe{max-width:100%}</style><main><h1>Station 04</h1><section id="exhibit">展位</section><button onclick="document.querySelector('dialog').showModal()">图记</button><dialog>入海口 · 04<form method="dialog"><button>返回</button></form></dialog></main></html>
```

| 16 · kubai-icons-static 0.36.0 | SHA-256 |
| --- | --- |
| `local/kubai-icons-static/LICENSE` | `4aeaf0b30c6141ae681812b6816c57a450a42d67706e3f55d6723740d0151757` |
| `local/kubai-icons-static/THIRD-PARTY-NOTICES.txt` | `9e485ca01a63db6776c411c58a7d4a501721f794a50438fc3890177f128fce49` |
| `local/kubai-icons-static/package.json` | `849a72992441086584a2aca88121abd1bde658b7d71faf2a0b68ad9d37e61a12` |
| `local/kubai-icons-static/svg-line/eye.svg` | `8da4368c68ef9b7d30ccb9f76be356c2feba8c813708e00d74c13e1bcb22b68c` |
