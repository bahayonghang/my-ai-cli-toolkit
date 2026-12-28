import * as T from "three";
import { FullScreenQuad } from "three/addons/postprocessing/Pass.js";
import { makeLamp } from "./lamp.js";

// Keep the full-resolution image sharp. Only the inverse-alpha lamp mask is blurred.
function makeGlow() {
  const mask = new T.WebGLRenderTarget(1, 1);
  const spread = new T.WebGLRenderTarget(1, 1, { depthBuffer: false });
  const uniforms = {
    source: { value: mask.texture },
    stepUV: { value: new T.Vector2() }, strength: { value: 0 }
  };
  const material = new T.ShaderMaterial({
    depthWrite: false, depthTest: false, uniforms,
    blendSrc: T.OneFactor, blendDst: T.OneMinusSrcColorFactor,
    vertexShader: `
      varying vec2 vUv;
      void main() {
        vUv = uv;
        gl_Position = vec4(position.xy, 0., 1.);
      }`,
    fragmentShader: `
      varying vec2 vUv;
      uniform sampler2D source;
      uniform vec2 stepUV;
      uniform float strength;
      void main() {
        bool first = stepUV.y == 0.;
        float sum = 0., weights = 0.;
        for (int i = -16; i <= 16; i++) {
          float w = exp(-.012 * float(i*i));
          vec2 p = vUv + float(i) * stepUV;
          sum += w * (first ? (1. - texture2D(source,p).a) : texture2D(source,p).r);
          weights += w;
        }
        if (first) {
          gl_FragColor = vec4(vec3(sum/weights),1.);
        } else {
          // Screen blend a display-space amber tint. Never re-encode the scene.
          float halo = sum / weights;
          gl_FragColor = vec4(vec3(.82,.45,.13) * halo * strength, 1.);
        }
      }`
  });
  const quad = new FullScreenQuad(material);
  return {
    draw(renderer, world, camera, strength) {
      const { width, height } = renderer.domElement;
      const w = Math.ceil(width/3), h = Math.ceil(height/3);
      mask.setSize(w, h);
      spread.setSize(w, h);
      renderer.setRenderTarget(mask);
      world.mask.value = true;
      renderer.render(world.scene, camera);
      uniforms.source.value = mask.texture;
      uniforms.stepUV.value.set(.006*height/width, 0);
      material.blending = T.NoBlending;
      renderer.setRenderTarget(spread);
      quad.render(renderer);
      renderer.setRenderTarget(null);
      world.mask.value = false;
      renderer.render(world.scene, camera);
      uniforms.stepUV.value.set(0, .006);
      uniforms.source.value = spread.texture;
      uniforms.strength.value = strength;
      material.blending = T.CustomBlending;
      renderer.autoClear = false;
      quad.render(renderer);
      renderer.autoClear = true;
    },
    dispose() {
      mask.dispose();
      spread.dispose();
      material.dispose();
      quad.dispose();
    }
  };
}

const ranges = {
  azimuth: [-180, 180], elevation: [2, 55], distance: [3, 16], targetY: [0, 3],
  glaze: [0, 100], glow: [0, 100]
};

export function createBeacon(canvas, notify = () => {}) {
  const host = canvas.parentElement;
  const camera = new T.PerspectiveCamera(34, 1, 0.1, 150);
  const state = {
    azimuth: 18, elevation: 12, targetY: 1.51, distance: 7,
    material: false, glaze: 34, post: false, glow: 46, staticMode: false
  };
  let world, renderer, effect, resolution;
  let dirty = true, lost = false, armed = false, failed = false;
  let mode = "idle", message = "", frames = 0;

  function snapshot() {
    return {
      ...state, mode, message, frames, width: canvas.width, height: canvas.height,
      calls: renderer?.info.render.calls ?? 0, textures: renderer?.info.memory.textures ?? 0
    };
  }
  function report(next, detail = "") {
    mode = next;
    message = detail;
    notify(snapshot());
  }
  function start() {
    if (T.REVISION !== "177") throw Error("需要 Three.js 0.177.0 和同版 Pass.js。");
    const context = canvas.getContext("webgl2", { antialias: true, alpha: false, preserveDrawingBuffer: true });
    if (!context) throw Error("WebGL2 不可用，保留静态示意。");
    renderer = new T.WebGLRenderer({ canvas, context });
    renderer.debug.onShaderError = () => { failed = true; };
    canvas.addEventListener("webglcontextlost", onLoss);
    canvas.addEventListener("webglcontextrestored", onRestore);
    world = makeLamp();
  }

  function paint() {
    if (!armed || mode === "destroyed" || !dirty) return;
    if (state.staticMode) {
      if (mode !== "static") report("static");
      return;
    }
    if (lost) return report("lost", "WebGL2 已中断，等待恢复。可刷新重试。");
    const { clientWidth: w, clientHeight: h } = host;
    if (document.hidden || !w || !h || !host.getClientRects().length) return;
    try {
      if (!renderer) start();
      if (failed) throw Error("着色器失败，请核对本地模块后刷新。");
      const ratio = Math.min(2, devicePixelRatio, Math.sqrt(4000000/(w*h)));
      const width = Math.max(1, Math.floor(w*ratio)), height = Math.max(1, Math.floor(h*ratio));
      if (canvas.width !== width || canvas.height !== height || !frames) {
        renderer.setSize(width, height, false);
      }
      camera.aspect = w/h;
      camera.updateProjectionMatrix();
      const a = T.MathUtils.degToRad(state.azimuth);
      const e = T.MathUtils.degToRad(state.elevation);
      const d = state.distance / Math.min(1, camera.aspect*1.28);
      camera.position.set(d*Math.sin(a)*Math.cos(e), state.targetY+d*Math.sin(e), d*Math.cos(a)*Math.cos(e));
      camera.lookAt(0, state.targetY, 0);
      world.glaze.value = state.material ? state.glaze/100 : -1;

      renderer.info.autoReset = false;
      renderer.info.reset();
      if (state.post) {
        effect ??= makeGlow();
        effect.draw(renderer, world, camera, state.glow/100);
      } else {
        effect?.dispose();
        effect = null;
        world.mask.value = false;
        renderer.render(world.scene, camera);
      }
      if (failed) throw Error("着色器失败，请核对本地模块后刷新。");
      if (renderer.getContext().isContextLost()) return;
    } catch (error) {
      dirty = false;
      report("error", error.message);
      return;
    }
    frames++;
    dirty = false;
    report("live");
  }

  function set(patch) {
    if (mode === "destroyed") return;
    for (const [key, value] of Object.entries(patch)) {
      if (!Object.hasOwn(state, key)) continue;
      const valid = Object.hasOwn(ranges, key)
        ? Number.isFinite(value) && value >= ranges[key][0] && value <= ranges[key][1]
        : typeof value === "boolean";
      if (!valid) throw RangeError("请检查参数 " + key);
    }
    armed = true;
    for (const key of Object.keys(state)) {
      if (Object.hasOwn(patch, key) && patch[key] !== state[key]) {
        state[key] = patch[key];
        dirty = true;
      }
    }
    // A host can request a recheck after a silent device-scale override with set({}).
    if (!resolution.matches) ratioChanged();
    else paint();
  }
  function invalidate() {
    dirty = true;
    paint();
  }
  function watchRatio() {
    resolution = matchMedia("(resolution: " + devicePixelRatio + "dppx)");
    resolution.addEventListener("change", ratioChanged, { once: true });
  }
  function ratioChanged() {
    if (resolution.matches) return;
    resolution.removeEventListener("change", ratioChanged);
    watchRatio();
    invalidate();
  }
  function onLoss(event) {
    event.preventDefault();
    lost = true;
    invalidate();
  }
  function onRestore() {
    lost = false;
    failed = false;
    invalidate();
  }
  const resize = new ResizeObserver(invalidate);
  resize.observe(host);
  document.addEventListener("visibilitychange", paint);
  window.addEventListener("resize", ratioChanged);
  watchRatio();

  function destroy() {
    if (mode === "destroyed") return;
    resize.disconnect();
    resolution.removeEventListener("change", ratioChanged);
    document.removeEventListener("visibilitychange", paint);
    window.removeEventListener("resize", ratioChanged);
    canvas.removeEventListener("webglcontextlost", onLoss);
    canvas.removeEventListener("webglcontextrestored", onRestore);
    effect?.dispose();
    world?.dispose();
    renderer?.dispose();
    renderer?.forceContextLoss();
    renderer = null;
    world = null;
    effect = null;
    report("destroyed");
  }
  return { set, snapshot, destroy };
}
