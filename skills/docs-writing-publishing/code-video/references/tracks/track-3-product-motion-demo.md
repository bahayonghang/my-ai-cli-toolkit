# Track 3: Product Motion Demos (Apps, Web, Local HTML & Codebases)

Use Track 3 for software launches, web UI walkthroughs, local HTML prototypes, CLI workflows, and open-source codebase feature demos. Track 3 intentionally avoids mandatory coupling to Remotion, HyperFrames desktop/telemetry, or OpenScreen MCP (only note them as out-of-band external ecosystems if the user explicitly requests one).

## 1. Choosing Between the Two Sub-Paths

| Criterion | Sub-Path A: `ui_reconstruct` (Pure-Code Clean UI) | Sub-Path B: `scripted_capture` (Real App / Web Capture) |
| --- | --- | --- |
| Asset mode | `pure_code` (zero external clips or raster pastes) | `hybrid` (requires explicit `declared_assets` in **Video Blueprint**) |
| Best for | Crisp conceptual product launches, CLI/codebase architecture tours, clean SaaS feature highlights | Showing authentic live product interactions, real DOM transitions, or local HTML/web apps |
| Control & fidelity | Pixel-exact **Deterministic Seek Contract** (`window.seek(t)`), arbitrary camera zoom/tilt | Real app fidelity enhanced with programmatic cursor overlay, zoom callouts, and beat framing |
| Privacy risk | Minimal (all copy and data are authored cleanly in code) | Higher (requires clean-stage OS prep + **Contact Sheet Gate** inspection) |

## 2. Sub-Path A: Pure-Code Clean UI Reconstruction (`ui_reconstruct`)

- **One focus per screen ("一屏一事")**: Dedicate each beat in the **Beat Sheet** to a single UI state, interaction, or takeaway—avoid cramped multi-panel dashboards where viewers cannot read any element.
- **Smooth camera choreography**: Use analytical zoom/pan transitions (`1.0x -> 1.35x` onto the active button, diff block, or terminal line) driven by closed-form easing or critically damped springs inside `window.seek(t)`.
- **Realistic micro-interaction rhythm**: Synthesize believable cursor Bézier trajectories, click press ripples, and deterministic typing cadences keyed on `t` (never `setInterval` or `Math.random()`).
- **Truthful, restrained sample data**: Use realistic domain-appropriate placeholder records. **Strictly forbid** fabricating user counts, revenue metrics, benchmark wins, star counts, or fake customer testimonials.

## 3. Sub-Path B: Scripted Real-App / Web / Codebase Capture (`scripted_capture`)

- **Clean frameless stage**: Target a clean `1600x1000` (16:10 product framing) or `1920x1080` viewport with browser address bars, bookmark strips, extensions, and dev-tool overlays hidden.
- **Explicit `hybrid` declaration**: Register every captured real-app video clip or screenshot asset inside the **Video Blueprint** `declared_assets` list and set `asset_mode: "hybrid"`. Unregistered assets or missing `--blueprint` fail closed during `audit`.
- **Programmatic enhancement layer**: Composite scripted captures onto a subtle studio backdrop with deterministic cursor trajectory highlights, focus-dimming vignettes, and localized zoom-in callouts synchronized to the **Beat Sheet**.
- **Pre-Capture Clean-Stage Checklist (Operator Required)**:
  1. Enable OS Do Not Disturb / Focus Assist to block incoming chat, mail, and calendar toast notifications.
  2. Hide desktop icons, browser bookmarks bar, address bar, and unrelated tabs; isolate a single dedicated app window.
  3. Switch to synthetic demo credentials/workspaces—never record real inbox items, billing dashboards, personal paths, or live API tokens.

## 4. Three-Layer Privacy Defense (Strict Division of Responsibility)

Privacy protection across Track 3 is split cleanly across three complementary layers—never claim one layer replaces another:

| Layer | Mechanism | What It Catches | Explicit Scope Limit |
| --- | --- | --- | --- |
| **Layer 1: Static `audit` CLI** | `code_video_cli.py audit` | Hardcoded OS user-home absolute paths (expanded `%USERPROFILE%` / `$HOME` prefixes) and common API key / token literals in source code or capture scripts | Cannot inspect live OS runtime desktop notification popups or pixels inside recorded video |
| **Layer 2: Clean-Stage Checklist** | Pre-capture operator prep above | Prevents OS toast notifications, browser address-bar leaks, personal bookmarks, and background windows from entering captures | Relies on human/host adherence before capture |
| **Layer 3: Contact Sheet Gate** | 6–12 frame grid visual inspection before final delivery | Catches residual desktop notifications, unintended window titles, clipped UI text, or leaked personal info visible in rendered frames | Samples key frames; review high-risk cut points explicitly |
