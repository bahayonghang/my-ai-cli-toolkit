// One native document. Every chapter and detail remains available without a renderer.
const sections = [...document.querySelectorAll("article section")];
const nav = document.querySelector("nav");
const canvas = document.querySelector("canvas");
const image = document.querySelector("img");
const toggle = document.querySelector("button");
const status = document.querySelector('[role="status"]');
const reduce = matchMedia("(prefers-reduced-motion: reduce)");
const fixed = new URL(location.href).searchParams.has("static");
const lifetime = new AbortController();
const { signal } = lifetime;
const fields = ["azimuth", "elevation", "distance", "targetY", "glaze", "glow"];
let lamp, settings, current, failure;
let loading = false, paused = false;

function show({ mode, message }) {
  if (mode === "error") failure = message;
  canvas.hidden = mode !== "live";
  image.hidden = !canvas.hidden;
  toggle.hidden = fixed || reduce.matches || !["live", "static"].includes(mode);
  const label = paused ? "恢复实景" : "静态看图";
  if (toggle.textContent !== label) toggle.textContent = label;
  const note = failure || message || (mode === "live"
    ? "向下滚动看细节，也可以按章跳转。"
    : "静态示意。仍可逐章阅读、展开细节。");
  if (status.textContent !== note) status.textContent = note;
}

async function load() {
  if (loading || failure) return;
  loading = true;
  try {
    const response = await fetch("./manifest.json", { signal });
    if (!response.ok) throw Error();
    settings = (await response.json()).parameters;
    const { createBeacon } = await import("./beacon.js");
    if (!signal.aborted) lamp = createBeacon(canvas, show);
  } catch {
    failure = "请核对清单、Three.js 0.177.0 与同版 Pass.js，补齐后刷新。";
  }
  loading = false;
  sync();
}

// Measure the anchors again after reflow. Native scroll padding clears the sticky mobile figure.
function sync() {
  if (signal.aborted) return;
  const edge = parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop);
  const tops = sections.map(section => section.getBoundingClientRect().top - edge);
  const i = Math.max(0, tops.findLastIndex(y => y <= 0.75));
  const next = Math.min(i + 1, sections.length - 1);
  const t = i === next || tops[i] >= -0.75 ? 0 : -tops[i] / (tops[next] - tops[i]);
  const id = sections[t < 0.5 ? i : next].id;
  if (id !== current) {
    current = id;
    nav.querySelector("[aria-current]")?.removeAttribute("aria-current");
    nav.querySelector(`a[href="#${id}"]`).setAttribute("aria-current", "location");
  }
  if (failure) return show({ mode: "error", message: failure });
  if (fixed || reduce.matches || paused) {
    lamp?.set({ staticMode: true });
    show({ mode: "static" });
    return;
  }
  if (document.hidden || canvas.parentElement.getBoundingClientRect().bottom <= 0) return;
  if (!lamp) return load();
  const blend = t*t*(3 - 2*t);
  try {
    const a = settings.chapters[sections[i].id];
    const b = settings.chapters[sections[next].id];
    const frame = { material: settings.material, post: settings.post, staticMode: false };
    for (const field of fields) frame[field] = a[field] + (b[field] - a[field])*blend;
    lamp.set(frame);
    if (failure) lamp.destroy();
  } catch {
    failure = "请核对清单中各章的镜头和材质参数，修正后刷新。";
    lamp.destroy();
    show({ mode: "error", message: failure });
  }
}

export function snapshot() {
  return { chapter: current, ...lamp?.snapshot() };
}

export function destroy() {
  lifetime.abort();
  resize.disconnect();
  lamp?.destroy();
}

const resize = new ResizeObserver(sync);
for (const section of sections) resize.observe(section);
toggle.addEventListener("click", () => { paused = !paused; sync(); }, { signal });
reduce.addEventListener("change", sync, { signal });
document.addEventListener("visibilitychange", sync, { signal });
window.addEventListener("scroll", sync, { signal, passive: true });
window.addEventListener("resize", sync, { signal });
window.addEventListener("pageshow", sync, { signal });
window.addEventListener("pagehide", event => { if (!event.persisted) destroy(); }, { signal });
sync();
