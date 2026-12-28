"use strict";

function admission(host, signal) {
  const form = host.querySelector("form");
  const input = form.querySelector("input");
  const error = form.querySelector("[role=alert]");
  const result = host.querySelector(".result");
  const back = result.querySelector("button");
  const desk = host.querySelector(".desk");
  desk.hidden = false;
  form.hidden = !result.hidden;
  desk.addEventListener("click", () => {
    const compact = host.toggleAttribute("data-desk");
    desk.textContent = compact ? "返回展览页" : "切换检票台";
    host.refresh();
  }, { signal });
  form.addEventListener("submit", event => {
    event.preventDefault();
    const guests = input.value.trim();
    if (guests !== "0" && guests !== "1") {
      error.textContent = "请填 0 或 1。持卡人不计入同行人数。";
      input.setAttribute("aria-invalid", "true");
      input.focus();
      return;
    }
    input.removeAttribute("aria-invalid");
    error.textContent = "";
    form.hidden = true;
    result.hidden = false;
    result.querySelector("p").textContent = `入场单预览 · 含持卡人共 ${Number(guests) + 1} 人`;
    back.focus();
  }, { signal });
  back.addEventListener("click", () => {
    result.hidden = true;
    form.hidden = false;
    input.focus();
  }, { signal });
}

class NoctuaPrint extends HTMLElement {
  stats = { inputs: 0, draws: 0, toggles: 0 };
  enabled = true;
  mode = "static";

  connectedCallback() {
    const controller = new AbortController();
    const { signal } = controller;
    this.controller = controller;
    admission(this, signal);
    const plate = this.querySelector(".plate");
    const button = this.querySelector(".switch");
    const motion = matchMedia("(prefers-reduced-motion: reduce)");
    const solid = matchMedia("(prefers-reduced-transparency: reduce)");
    const contrast = matchMedia("(prefers-contrast: more), (forced-colors: active)");
    const ready = window.IntersectionObserver && window.ResizeObserver && typeof makeLayer === "function";
    let visible = false;
    let parked = false;
    let frame = null;
    let previous = null;
    const schedule = () => {
      if (this.mode === "live" && frame === null) frame = requestAnimationFrame(render);
    };
    const layer = ready && makeLayer(this, schedule, signal);
    const stop = mode => {
      this.mode = mode;
      if (frame !== null) cancelAnimationFrame(frame);
      frame = previous = null;
      if (layer) layer.reset();
    };
    const fail = () => {
      stop("fault");
      button.querySelector("span").textContent = "不可用，重试";
      button.setAttribute("aria-pressed", "false");
    };
    function render(time) {
      frame = null;
      const dt = previous === null ? 16 : Math.min(50, Math.max(0, time - previous));
      previous = time;
      try {
        if (layer.draw(dt, solid.matches)) schedule();
        else previous = null;
      } catch {
        fail();
      }
    }
    this.refresh = () => {
      if (signal.aborted) return;
      const locked = motion.matches || contrast.matches || !layer;
      button.disabled = locked;
      button.hidden = false;
      button.setAttribute("aria-pressed", String(!locked && this.enabled));
      button.querySelector("span").textContent = locked ? "静态" : this.enabled ? "开" : "关";
      stop("static");
      if (locked || !this.enabled || this.hasAttribute("data-desk") ||
          document.hidden || parked || !visible) return;
      this.mode = "live";
      try {
        if (layer.start(plate.clientWidth, plate.clientHeight)) schedule();
      } catch {
        fail();
      }
    };
    button.addEventListener("click", () => {
      this.stats.toggles++;
      this.enabled = this.mode === "fault" || !this.enabled;
      this.refresh();
    }, { signal });
    for (const query of [motion, solid, contrast]) {
      query.addEventListener("change", this.refresh, { signal });
    }
    document.addEventListener("visibilitychange", this.refresh, { signal });
    for (const name of ["pagehide", "pageshow"]) {
      window.addEventListener(name, () => {
        parked = name === "pagehide";
        this.refresh();
      }, { signal });
    }
    if (layer) {
      const intersection = new IntersectionObserver(entries => {
        visible = entries.at(-1).intersectionRatio > 0;
        this.refresh();
      }, { threshold: [0, .001] });
      const resize = new ResizeObserver(this.refresh);
      intersection.observe(plate);
      resize.observe(plate);
      signal.addEventListener("abort", () => {
        intersection.disconnect();
        resize.disconnect();
      });
    }
    signal.addEventListener("abort", () => stop("detached"));
    this.refresh();
  }

  disconnectedCallback() {
    this.controller.abort();
  }
}

customElements.define("noctua-print", NoctuaPrint);
