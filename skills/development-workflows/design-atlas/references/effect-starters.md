# Bundled artwork files

Use the [fixed ID list](../assets/effects/index.json). For each ID, register one UTF-8 JSON file at `assets/effects/starters/<id>/manifest.json`. See the [working example](../assets/effects/starters/algorithmic-art/manifest.json) and [CLI contract](effects.md#start-a-work).

| Field | Required value |
| --- | --- |
| `version`, `id` | Integer schema version 1 and the exact ID. Record the algorithm or asset edition separately under `parameters`. |
| `files` | Array of relative file paths in this ID’s directory. Each destination has the same name. The CLI also includes the manifest itself. |
| `shared` (optional) | Object mapping destination to relative source under `assets/effects/shared/`. For example, `{"lib/sea.js":"ocean/scene.js"}` copies one named file. Declare every dependency. No directory globs or cross-starter traversal. |
| `entry`, `preview`, `fallback` | Exact output paths in `files` or the keys of `shared`. Provide editable source, local preview and a readable, script-free alternative. |
| `parameters` | Nonempty object giving the reproducible inputs and defaults. |
| `source`, `license` | Nonempty strings identifying original work, method references and the licence scope for each included resource. Include required notices with files. |
| `runtime`, `libraries`, `export` | Nonempty prerequisite string, array of required local libraries with checked versions (or `[]`) and nonempty steps to access or export the finished work. Describe missing capabilities and the fallback in the preview. |

Use local, slash-separated paths without links, hidden files, reserved names or case collisions. Supported suffixes are `.html .css .js .mjs .svg .png .jpg .jpeg .webp .md .txt .pdf .json .glsl .vert .frag .wgsl`. Keep browser scripts independently authored and review their behaviour. No installers, dependency trees or automatic downloads. The file check cannot establish authorship, runtime safety or licence compliance.

Both query and scaffold check the manifest and every listed asset. Publication uses a sibling staging directory and an exclusive rename on Windows, Linux (`renameat2`) or macOS (`renamex_np`). Missing OS or filesystem support fails closed. To verify each ID use an unrelated working directory, open the exported folder offline and test the actual interaction and fallback. See [the first replay](../reports/230.md).
