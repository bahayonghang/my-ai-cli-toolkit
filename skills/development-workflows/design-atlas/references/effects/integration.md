# Add a work to an existing product

Start from the user’s requested outcome. The [Night Watch replay](../../reports/243.md) has a visit list, a catalogue illustration and a reading dialog. You can finish the visit without opening the work.

## Set the boundary

| Request | Allowed changes | Evidence |
| --- | --- | --- |
| “Review the page around the lamp.” | None. Do not initialize, back up, install or inspect the artwork internals. | Record the initial screen, container name, input, visible focus, fallback and exit. Preserve files and user state. Use an isolated copy or a disposable session for any stateful exercise. |
| “Make the visit-list control easier to spot.” | Only the named host control and its local design rule. | Follow [Restyle](../restyle.md). Record the missing rule before changing CSS. Compare the control in the same state. Verify the artwork, camera, parameters and business content are untouched. |
| “Adjust the glaze at the second stop.” | Only the authorized scene parameter. | Record the initial value, use the same pose for comparison and show how to restore it. Leave the host alone. |
| “Connect both works here and add the three design modules.” | The specified contract, copies and page hooks. | Record owners, fallbacks and rollback before writing code. Verify ordinary, unenhanced and failed loads, then rehearse removal. |

For a host restyle, respect any file limits. If the contract lacks a required rule and the user excludes its file, explain the missing rule and leave the project unchanged pending permission. In the authorized example, add only the visit button’s border and padding to `DESIGN.md`. Validate and compare the file inventory before changing `paper.css`. Recheck the contract, file changes and controls afterward. Do not mount visual modules for a shell edit.

Keep a file inventory outside the project. Include existing mounts, backups, source hashes and empty directories. Record an independent business example with its expected result, return target and retained data. In a mixed request, list the permission for each surface. Permission to edit a work does not authorize mounting it.

## Check the target and contract

Substitute the loaded skill directory for `<skill-dir>` and the approved project path for `<project-root>`. On Windows `py -3` also works. Run only the first command for discovery.

```text
python "<skill-dir>/scripts/design_catalog.py" signals --root "<project-root>"
python "<skill-dir>/scripts/design_catalog.py" init --root "<project-root>" --add-modules effects,shaders,scenes
python "<skill-dir>/scripts/design_catalog.py" validate --check-visual-modules --strict --root "<project-root>"
```

Read the host’s design, installed packages, rights and existing controls. Reuse the current palette, timings and [icon system](icons.md). When a new library is needed, prefer Kubai Icons if compatible. With no approved local package, keep text actions and offer the platform-specific option separately.

- [Tauri / WebView content](../implementation-tauri.md) can host approved browser works inside the content surface. Check actual embed policy, origin, resource paths, input and supported APIs. Treat same-origin frames as trusted application code. Do not expose privileged bridges to untrusted content.
- For [GPUI](../implementation-gpui.md) or [Native Shell](../implementation-nsh.md) windows, keep the native controls and [desktop material decision](../desktop-materials.md#material-decision). Offer native drawings or a static illustration within the approved scope. Never inject DOM, WebGL or browser packages into a native window or patch its framework. Any actual native change needs window and input verification on the target system.

After explicit integration approval, add only the missing modules. Preserve the main backup. No force, recreation or automatic dependency changes. Complete the [v1 records](../design-modules.md#visual-contract-v1) before editing the page. Keep existing records and guidance. The [worked example](../../tests/fixtures/visual-effects/243/contract.json) supplies one item per module for new stubs only.

- `effects/lamplight` names the surface, user action, stop condition and accessible alternative. It references both owners below.
- `shaders/vesper` sets the [decorative still](shaders.md) at 2 seconds and 72 of 100. Leave it outside focus, pointer input and the accessible name. Retain the original plate until a frame paints.
- `scenes/watch` owns the [lamp and chapters](scroll.md). Load one titled reader on demand. Cap initial distinct scene files at 2,100,000 bytes in this example. Count actual files, verify the local Three version and retain its MIT notice. Preserve the host close control.

Run strict validation. In a disposable copy only, change the first effect target from `shaders/vesper` to `scenes/vesper`. Expect exit 1 and a diagnostic at `items[0].refs[0].module`. Repair that field and require exit 0. Check actual assets, licence and runtime separately.

## Verify and undo

Only now add the page hooks. Keep the original illustration and chapter text in place. The example uses [mount.js](../../tests/fixtures/visual-effects/243/mount.js) and [mount.css](../../tests/fixtures/visual-effects/243/mount.css). On local HTTP, open `index.html?static` to omit the sky and avoid Three. Block both frame documents and repeat with the host notes. Restore access and reload. Verify keyboard, touch, reduced motion, focus return, save and removal in the same session.

On rollback, compare the live files with the post-integration inventory first. Reconcile any intervening edits. Remove only owned hooks and additions, restore the previous page and mounts, and verify original hashes and business state. Leave earlier modules, source works, dependencies and user data intact. Rerun validation and the actual task. The [replay](../../tests/replay_integration.py) creates its own copies and takes no existing project as input.
