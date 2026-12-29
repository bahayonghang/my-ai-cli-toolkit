# Night Watch · WebGL2

Use [threejs-shaders](../../assets/effects/starters/threejs-shaders/manifest.json) for the ceramic finish or [threejs-postprocessing](../../assets/effects/starters/threejs-postprocessing/manifest.json) for selective glow. Both start the same original harbour lamp. Follow [the offline workflow](../effects.md#start-a-work) separately for each ID. A project integration needs its own authorization, contract and dependency decision.

## Prepare and compare

Read the copied [README](../../assets/effects/shared/three/README.md). Supply the four listed files from one already available npm `three@0.177.0` package with its MIT notice. The local import map resolves core and the matching `FullScreenQuad` addon. No CDN or build step. If a module is absent or WebGL2 fails, keep `still.svg`, the descriptive caption and status. Restore the package and reload to retry. A static view cannot verify GPU rendering.

Hold the 18° azimuth, 12° elevation, viewport, pixel ratio and lighting constant. Compare the same camera and original inputs after each reset.

1. Turn off both options. Inspect the warm unglazed ceramic foot, the narrow supporting rods, table contact and brass rings. Try turning the lamp and saving a PNG with no extra pass.
2. Enable only the glaze. Edit its pigment in `lamp.js` or vary `glaze`. It should leave the lens, knob, handle and surrounding surface in place and unchanged. The mesh shader writes linear RGB through Three’s output conversion once for display.
3. Disable glaze and enable glow. Only the visible lens contributes to the mask. `beacon.js` blurs that mask horizontally, then vertically, and screen-blends an amber tint over the sharp original. It uses two targets, each one third of each drawing-buffer dimension rounded up. The composite is already in display space. Do not apply another output transform. Inspect bright ribs, near edges, a distant dark region and the DOM focus ring. If fill cost, clipping or haze interferes, switch off glow, release the targets and keep the direct view.

Record source edits and selected parameters in the output folder. Reopen the preview and exported frame. Compare the canvas image without the page labels. For measured checks see [#238](../../reports/238.md).

## Reuse

Copy `beacon.js`, `lamp.js`, `still.svg` and the import map from [the shared source](../../assets/effects/shared/three/index.html). Supply the same runtime files. Size the canvas parent explicitly and give the canvas 100% width and height. Keep the image visible until the first successful draw. The scene never owns page navigation, copy, focus or input listeners.

```js
try {
  const { createBeacon } = await import("./beacon.js")
  const lamp = createBeacon(canvas, ({ mode, message }) => {
    canvas.hidden = mode !== "live"
    image.hidden = !canvas.hidden
    statusElement.textContent = message
  })
  lamp.set({ material: true, glaze: 89, post: false })
  // For a scroll host, derive each absolute state from current position.
  lamp.set({ azimuth: -38, elevation: 22, targetY: 1.45, distance: 6.5 })
  // Keep the instance for subsequent changes. Call lamp.destroy() at unmount.
} catch {
  statusElement.textContent = "Check the local modules and scene parameters."
}
```

- `set(patch)` draws on demand. No random or time inputs. Independent defaults are azimuth 18 (−180…180°), elevation 12 (2…55°), distance 7 (3…16), targetY 1.51 (0…3), glaze 34 and glow 46 (both 0…100), material, post and staticMode false. The page passes the relevant manifest’s starting switches. The demo slider covers −75…75°. For the shorter route on a narrow display, distance increases below a width/height ratio of 1/1.28.
- Read `snapshot()` for values, mode, frame count, buffer width/height, draw calls and texture count. Use `set({staticMode:true})` for a fixed illustration, then false to resume. Keep chapters and controls in HTML. For reduced motion omit continuous camera changes. A suspended host can apply one fresh state on return. Resize and resolution changes invalidate the view. If a device emulator silently changes pixel ratio, call `set({})`. The artwork caps DPR at 2 and attempts to stay within four million pixels. Profile the target device.
- `lost` awaits browser restoration with the latest inputs. `error` needs the reported issue addressed and a reload. `destroy()` stops observers, releases geometry, programs, targets and the dedicated context. Discard the canvas on disposal. A new mount needs its own canvas.
