// Keep input on the native link. The canvas is never the event target.
function watch(print) {
  const link = print.querySelector(".paper");
  const image = link.querySelector("img");
  const button = print.querySelector("button");
  const hint = print.querySelector(".hint");
  const allow = matchMedia("(pointer: fine) and (hover: hover) and (prefers-reduced-motion: no-preference)");
  const listeners = new AbortController();
  const on = (target, event, fn, capture = false) =>
    target.addEventListener(event, fn, { passive: true, signal: listeners.signal, capture });

  let enabled = true;
  let failed = false;
  let layer;
  let frame;
  const points = [];

  function stop() {
    points.length = 0;
    cancelAnimationFrame(frame);
    frame = 0;
    if (layer) layer.canvas.hidden = true;
  }

  function release() {
    stop();
    if (!layer) return;
    const { canvas, gl, painter } = layer;
    layer = null;
    canvas.remove();
    painter?.dispose();
    if (!gl.isContextLost()) gl.getExtension("WEBGL_lose_context")?.loseContext();
  }

  function update() {
    if (!enabled || !allow.matches || !document.hasFocus() || document.hidden) release();
    button.hidden = !allow.matches;
    button.classList.toggle("active", enabled);
    button.textContent = failed ? "重试效果" : enabled ? "关闭效果" : "开启效果";
    hint.textContent = !allow.matches ? "静态版 · 已按设备或减动偏好保留原图。"
      : failed ? "静态版 · 图形增强不可用。可重试或直接阅读。"
      : enabled ? "在画中移动鼠标，点击可读札记。"
      : "静态版 · 指针效果已关闭。";
  }

  function fallback(current) {
    if (current !== layer) return;
    enabled = false;
    failed = true;
    update();
  }

  function draw() {
    frame = 0;
    if (document.hidden || !document.hasFocus() || !allow.matches) return release();
    const now = performance.now();
    if (now - points[0].time >= layer.lifetimeMs) return stop();
    try {
      layer.painter.draw(points, now, link.getBoundingClientRect());
      layer.canvas.hidden = false;
      frame = requestAnimationFrame(draw);
    } catch {
      fallback(layer);
    }
  }

  async function prepare() {
    const canvas = document.createElement("canvas");
    canvas.setAttribute("aria-hidden", "true");
    canvas.hidden = true;
    let gl;
    try {
      gl = canvas.getContext("webgl2", { antialias: false, premultipliedAlpha: false });
    } catch {
      // Treat blocked context creation like an unsupported device.
    }
    if (!gl) {
      enabled = false;
      failed = true;
      update();
      return;
    }
    const current = layer = { canvas, gl };
    canvas.addEventListener("webglcontextlost", () => fallback(current), { once: true });
    try {
      const [{ createPainter }, { parameters }, shader] = await Promise.all([
        import("./ink.js"), fetch("./manifest.json").then(r => r.json()), import("./paint.js"), image.decode()
      ]);
      if (current !== layer) return;
      current.lifetimeMs = parameters.lifetimeMs;
      current.painter = createPainter(gl, image, shader, parameters);
      link.append(canvas);
      if (points.length) frame = requestAnimationFrame(draw);
    } catch {
      fallback(current);
    }
  }

  function move(event) {
    if (!enabled || !allow.matches || document.hidden || !document.hasFocus()
        || event.pointerType === "touch" || !event.isPrimary || event.buttons) return stop();
    const rect = link.getBoundingClientRect();
    const x = event.clientX - rect.left;
    const y = event.clientY - rect.top;
    if (x < 0 || y < 0 || x >= rect.width || y >= rect.height) return stop();
    points.unshift({ x, y, time: performance.now() });
    if (points.length > 12) points.pop();
    if (!layer) prepare();
    else if (layer.painter && !frame) frame = requestAnimationFrame(draw);
  }

  on(button, "click", () => {
    enabled = !enabled;
    failed = false;
    update();
  });
  on(link, "pointermove", move);
  for (const type of ["pointerleave", "pointercancel", "pointerdown"]) on(link, type, stop);
  on(window, "scroll", stop, true);
  on(window, "resize", stop);
  on(window, "blur", release);
  on(window, "pagehide", release);
  on(document, "visibilitychange", update);
  on(allow, "change", update);
  update();
  return () => {
    listeners.abort();
    release();
  };
}

if (location.protocol !== "file:") {
  customElements.define("tidal-print", class extends HTMLElement {
    connectedCallback() { this.dispose = watch(this); }
    disconnectedCallback() { this.dispose(); }
  });
}
