// Shared transport for a single offline study. No fetch, library or automatic playback.
(() => {
  "use strict";
  const $ = id => document.getElementById(id);
  const stage = $("stage");
  const title = stage.querySelector("h1");
  const query = new URLSearchParams(location.search);
  if (query.get("embed") === "1") document.body.classList.add("embed");
  const status = text => { $("status").textContent = text; };
  if (query.get("static") === "1") {
    status("已选择静态版本。");
    return;
  }

  const vertex = `#version 300 es
    void main() {
      vec2 p = vec2((gl_VertexID<<1)&2, gl_VertexID&2);
      gl_Position = vec4(p*2.-1.,0.,1.);
    }`;
  const fragment = `#version 300 es
    precision highp float;
    uniform vec2 size;
    uniform float amount, time;
    uniform bool inspect;
    out vec4 pixel;
  ` + work.fragment;
  let fault = query.get("fault");

  function compile(gl, type, source) {
    const shader = gl.createShader(type);
    gl.shaderSource(shader, source);
    gl.compileShader(shader);
    if (gl.getShaderParameter(shader, gl.COMPILE_STATUS)) return shader;
    const log = gl.getShaderInfoLog(shader);
    gl.deleteShader(shader);
    throw Error("编译失败。检查 work.js 的 GLSL 并重新加载。\n" + log);
  }

  function openSurface() {
    const canvas = document.createElement("canvas");
    canvas.setAttribute("aria-hidden", "true");
    const gl = fault !== "context" && canvas.getContext("webgl2", { antialias: false });
    if (!gl) throw Error("WebGL 2 不可用。检查硬件加速或保留静态版。");
    const program = gl.createProgram();
    const texture = title && gl.createTexture();
    function release() {
      canvas.removeEventListener("webglcontextlost", lost);
      canvas.removeEventListener("webglcontextrestored", restore);
      gl.useProgram(null);
      if (texture) gl.deleteTexture(texture);
      gl.deleteProgram(program);
      if (!gl.isContextLost()) gl.getExtension("WEBGL_lose_context")?.loseContext();
      canvas.remove();
    }
    try {
      for (const [type, source] of [[gl.VERTEX_SHADER, vertex],
        [gl.FRAGMENT_SHADER, fragment + (fault === "compile" ? "\ninvalid!" : "")]]) {
        const shader = compile(gl, type, source);
        gl.attachShader(program, shader);
        gl.deleteShader(shader); // Detaches on program deletion.
      }
      gl.linkProgram(program);
      if (!gl.getProgramParameter(program, gl.LINK_STATUS))
        throw Error("链接失败。检查 GLSL 接口。\n" + gl.getProgramInfoLog(program));
      gl.useProgram(program);
      const uniform = key => gl.getUniformLocation(program, key);
      const u = { time: uniform("time"), amount: uniform("amount"),
                  size: uniform("size"), inspect: uniform("inspect") };
      if (texture) {
        gl.bindTexture(gl.TEXTURE_2D, texture);
        gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true);
        gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      }
      canvas.addEventListener("webglcontextlost", lost);
      canvas.addEventListener("webglcontextrestored", restore);
      stage.append(canvas);
      let initialized = false;
      return {
        release, canvas,
        resize(force) {
          const ratio = Math.min(devicePixelRatio, 2, 2560 / stage.clientWidth, 1600 / stage.clientHeight);
          const w = Math.max(1, Math.round(stage.clientWidth * ratio));
          const h = Math.max(1, Math.round(stage.clientHeight * ratio));
          if (!force && initialized && canvas.width === w && canvas.height === h) return false;
          canvas.width = w;
          canvas.height = h;
          gl.viewport(0, 0, w, h);
          gl.uniform2f(u.size, w, h);
          if (texture) {
            gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, work.mask(title, w, h));
          }
          initialized = true;
          return true;
        },
        draw() {
          gl.uniform1f(u.time, time.valueAsNumber);
          gl.uniform1f(u.amount, amount.valueAsNumber / 100);
          gl.uniform1i(u.inspect, +inspecting());
          gl.drawArrays(gl.TRIANGLES, 0, 3);
          if (gl.isContextLost()) return false;
          if (gl.getError() !== gl.NO_ERROR) throw Error("绘制失败。缩小画幅并检查纹理。");
          return true;
        },
      };
    } catch (error) {
      release();
      throw error;
    }
  }

  $("panel").innerHTML = `
    <label><span>时间（秒）</span><span aria-hidden="true" id="seconds"></span>
      <input id="time" type="range" min="0" max="12" step="0.01" value="2"></label>
    <label><span id="label"></span><span aria-hidden="true" id="percent"></span>
      <input id="amount" type="range" min="0" max="100"></label>
    <div id="actions">
      <button id="play">播放</button><button id="reset">重置</button>
      <button id="inspect" aria-pressed="false"></button>
      <button id="save">导出 PNG</button><button id="retry" hidden>重试</button>
    </div>`;
  $("label").textContent = work.label;
  const time = $("time"), amount = $("amount"), play = $("play"), inspect = $("inspect");
  inspect.textContent = work.inspect;
  amount.value = work.amount;
  const inspecting = () => inspect.getAttribute("aria-pressed") === "true";
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  let surface, frame, started, initial, failed, offscreen = false;
  const hidden = () => document.hidden || offscreen;
  function stop() {
    cancelAnimationFrame(frame);
    frame = 0;
    play.textContent = "播放";
  }
  function suspend() {
    stop();
    stage.classList.remove("ready");
    surface?.release();
    surface = null;
  }
  function controls(enabled) {
    for (const control of [time, amount, inspect, $("save")]) control.disabled = !enabled;
    play.disabled = !enabled || reduced.matches;
    $("retry").hidden = enabled;
  }
  function fail(message) {
    suspend();
    failed = true;
    controls(false);
    status(message);
  }
  function lost(event) {
    event.preventDefault();
    stop();
    stage.classList.remove("ready");
    failed = true;
    controls(false);
    status("上下文丢失。等待恢复或重试。");
  }
  function restore() {
    suspend();
    fault = null;
    failed = false;
    resize();
  }
  function draw() {
    $("seconds").textContent = time.valueAsNumber.toFixed(2) + " s";
    $("percent").textContent = amount.value + "%";
    if (!surface || hidden() || failed) return false;
    try {
      return surface.draw();
    } catch (error) {
      fail(error.message);
      return false;
    }
  }
  function resize(force = false) {
    if (hidden() || !stage.clientWidth || !stage.clientHeight) return suspend();
    if (failed) return;
    if (title) {
      const text = title.textContent.trim();
      if (!text || [...text].length > 6 || /\p{Number}/u.test(text))
        return fail("材质不适用。金额、关键数字和长文保留原文。请改用六字内短标题。");
    }
    try {
      surface ??= openSurface();
      if (!surface.resize(force === true) || draw()) {
        stage.classList.add("ready");
        controls(true);
        status("WebGL 2　/　" + surface.canvas.width + " × " + surface.canvas.height +
          (reduced.matches ? "　/　减动模式，可手动选帧" : ""));
      }
    } catch (error) {
      fail(error.message);
    }
  }
  function tick(now) {
    time.value = (initial + (now - started) / 1000) % 12;
    if (draw()) frame = requestAnimationFrame(tick);
  }
  play.onclick = () => {
    if (frame || hidden() || reduced.matches) return stop();
    started = performance.now();
    initial = time.valueAsNumber;
    play.textContent = "暂停";
    frame = requestAnimationFrame(tick);
  };
  time.oninput = () => { stop(); draw(); };
  amount.oninput = draw;
  inspect.onclick = () => {
    stop();
    inspect.setAttribute("aria-pressed", String(!inspecting()));
    draw();
  };
  $("reset").onclick = () => {
    stop();
    time.value = 2;
    amount.value = work.amount;
    inspect.setAttribute("aria-pressed", "false");
    if (failed) restore();
    else draw();
  };
  $("retry").onclick = restore;
  $("save").onclick = () => {
    stop();
    if (!draw()) return;
    const link = document.createElement("a");
    link.download = [title ? "gilt" : "vesper", time.value, amount.value,
                     inspecting() ? "inspect" : "print"].join("-") + ".png";
    link.href = surface.canvas.toDataURL("image/png");
    link.click();
  };

  function visibility() {
    if (hidden()) suspend();
    else resize();
  }
  const sizeWatch = new ResizeObserver(resize);
  const viewport = new IntersectionObserver(([item]) => {
    offscreen = !item.isIntersecting;
    visibility();
  });
  function refreshTitle() {
    if (failed) restore();
    else resize(true);
  }
  const heading = new MutationObserver(refreshTitle);
  const fontReady = () => resize(true);
  function motion() { stop(); resize(); }
  function mount() {
    sizeWatch.observe(stage);
    viewport.observe(stage);
    document.addEventListener("visibilitychange", visibility);
    reduced.addEventListener("change", motion);
    if (title) {
      document.fonts.addEventListener("loadingdone", fontReady);
      heading.observe(title, { childList: true, characterData: true, subtree: true, attributes: true });
    }
    resize();
  }
  window.addEventListener("pagehide", () => {
    sizeWatch.disconnect();
    viewport.disconnect();
    heading.disconnect();
    document.removeEventListener("visibilitychange", visibility);
    reduced.removeEventListener("change", motion);
    document.fonts.removeEventListener("loadingdone", fontReady);
    suspend();
  });
  window.addEventListener("pageshow", event => { if (event.persisted) mount(); });
  for (const control of [time, amount]) {
    if (!query.has(control.id)) continue;
    const input = query.get(control.id);
    control.value = input;
    if (!/^\d+(?:\.\d+)?$/.test(input) || Number(input) !== control.valueAsNumber) {
      control.value = control === time ? 2 : work.amount;
      fail("输入错误。时间为 0–12 秒（两位小数），强度为 0–100 整数。请重置。");
      break;
    }
  }
  mount();
})();
