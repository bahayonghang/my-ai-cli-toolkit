# Linked images with a trail or refraction

Follow the [standalone boundary](../effects.md#start-a-work). Query and scaffold each requested ID to a separate new folder. Preserve the static reading path when the output needs no interaction. The [two replays](../../reports/240.md) include the original print and a second, edited impression.

| ID | What to edit | What to check |
| --- | --- | --- |
| [add-shader-cursor-trail](../../assets/effects/starters/add-shader-cursor-trail/manifest.json) | In `paint.js`, change the light and taper. In `manifest.json`, tune radius, opacity and lifetime. | The stroke follows recent points inside the picture. Leave and enter elsewhere. No connecting line crosses the print. |
| [shaders-cursor-ripples](../../assets/effects/starters/shaders-cursor-ripples/manifest.json) | In `paint.js`, tune ring spacing. In `manifest.json`, adjust radius, refraction and lifetime. | The centre follows the last local point. Scroll and resize before testing both edges. The still and active crops must coincide. Never distort essential annotations. |

Open the [folder instructions](../../assets/effects/shared/print/README.md) and serve only that directory over loopback. Direct file opening gives the static page. No library, network service, third-party tracker or installation is needed. Deliver the edited folder with its manifest. Keep the original image and alt text accurate.

## Preserve the reading path

1. The anchor in `index.html` owns movement, clicks, keyboard input and its visible focus ring. Keep the image in it. A single `pointermove` listener uses the current client rectangle. The decorative canvas ignores hits. Do not cancel native scroll, drag, pointer or key events. Never register a second document-wide tracker.
2. `lens.js` waits for a fine hovering pointer, allowed motion, focus and visibility. Only after a WebGL 2 context opens does it load the GPU files. `ink.js` maps the displayed rectangle to centred `object-fit: cover` coordinates for the original texture. Changing the crop or origin requires the same change in that mapping.
3. Leave, cancel, press, scroll or resize clears the stroke. The last frame expires on its own. Switch off, blur, hide, change to reduced motion or remove `tidal-print` to release the layer. A failed device leaves the anchor intact. Retry with the button and a fresh movement.
4. Compare the same region before input, during movement, after failure and with scripts off. Click near an edge, read and select text, follow the return link, repeat by keyboard, then scroll and tap on a coarse pointer. Check draw counts after stopping and listener counts after remount. Record the actual backend and rendered change. Keep software, simulated failure and hardware evidence separate.

For product integration obtain permission, follow the host Design Contract and reuse its dependencies. If the host already tracks the pointer, use one agreed source of coordinates. A project can keep the original image and skip both layers entirely.
