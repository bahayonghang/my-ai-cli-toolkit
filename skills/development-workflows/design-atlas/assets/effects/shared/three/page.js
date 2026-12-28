// The static study remains in the document if the local modules cannot load.
const status = document.querySelector("#status");
try {
  const { createBeacon } = await import("./beacon.js");
  const { parameters } = await (await fetch("./manifest.json")).json();
  const canvas = document.querySelector("canvas");
  const controls = document.querySelector("fieldset");
  const toggle = document.querySelector("#toggle");
  const mode = document.querySelector("#mode");
  const inputs = [...controls.querySelectorAll("input")];

  function show(state) {
    const live = state.mode === "live";
    canvas.hidden = !live;
    document.querySelector("img").hidden = live;
    controls.disabled = !live;
    toggle.hidden = !live && !state.staticMode;
    toggle.textContent = live ? "静态示意" : "返回模型";
    mode.textContent = live ? "WebGL2" : "静态示意";
    status.textContent = state.message || (live
      ? "调节后按保存，导出当前角度的 PNG。"
      : "固定正视图。参数保留在模型中。");
    for (const input of inputs) {
      const key = input.id;
      if (input.type === "checkbox") input.checked = state[key];
      else {
        input.value = state[key];
        input.disabled = (key === "glaze" && !state.material) || (key === "glow" && !state.post);
        const output = controls.querySelector('output[for="' + key + '"]');
        output.value = input.disabled ? "已关" : input.value + (key === "azimuth" ? "°" : "%");
      }
    }
  }

  const lamp = createBeacon(canvas, show);
  lamp.set(parameters);
  controls.oninput = ({ target }) => lamp.set({
    [target.id]: target.type === "checkbox" ? target.checked : Number(target.value)
  });
  toggle.onclick = () => lamp.set({ staticMode: !lamp.snapshot().staticMode });
  document.querySelector("#reset").onclick = () => lamp.set(parameters);
  document.querySelector("#save").onclick = () => {
    const a = document.createElement("a");
    a.download = "night-watch.png";
    a.href = canvas.toDataURL("image/png");
    a.click();
  };
  addEventListener("pagehide", event => {
    if (!event.persisted) lamp.destroy();
  });
} catch {
  status.textContent = "请通过本地 HTTP 打开，检查 manifest.json 和 vendor/three 中的 0.177.0 核心与 Pass.js，补齐后刷新。";
}
