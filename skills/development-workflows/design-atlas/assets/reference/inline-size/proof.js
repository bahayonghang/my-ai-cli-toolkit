const size = document.querySelector("#size");
const shift = document.querySelector("#shift");
const missing = document.querySelector("#missing");
const result = document.querySelector("#result");
const code = document.querySelector("code");
const proof = document.querySelector("#proof");
const body = document.querySelector("#body");
const ctx = document.createElement("canvas").getContext("2d");
let status = "本机字体可用性未知";

// Compare actual ink for two single glyphs, never infer a Han height from x.
function inkHeight(node, glyph) {
  if (!ctx) return "未测";
  const style = getComputedStyle(node);
  ctx.font = style.fontWeight + " " + style.fontSize + " " + style.fontFamily;
  const box = ctx.measureText(glyph);
  const height = box.actualBoundingBoxAscent + box.actualBoundingBoxDescent;
  return Number.isFinite(height) ? height + " px" : "未测";
}

function measure() {
  const { width, height } = proof.getBoundingClientRect();
  // Several script runs share one row of the surrounding 16 px span.
  const fragments = proof.firstElementChild.getClientRects();
  const lines = new Set(Array.from(fragments, rect => rect.top)).size;
  const delta = body.querySelector("i").getBoundingClientRect().top
              - code.querySelector("i").getBoundingClientRect().top;
  const direction = delta > 0 ? "上移" : "下移";
  const alignment = Math.abs(delta) > parseFloat(getComputedStyle(proof).lineHeight) / 2
    ? "跨行，请加宽再比较" : delta ? direction + " " + Math.abs(delta) + " px" : "对齐";
  document.querySelector("#measurements").textContent = [
    "橙线标出基线 · 代码" + alignment,
    "字面估测 · 正文 x " + inkHeight(body, "x") + " · 代码 x " + inkHeight(code, "x")
      + " · 校 " + inkHeight(document.querySelector("#han"), "校"),
    "行宽 " + width + " px · " + lines + " 行 · 行盒总高 " + height + " px"
  ].join("\n");
}

function render() {
  result.textContent = "";
  code.classList.toggle("missing", missing.checked);
  document.querySelector("#face").textContent = missing.checked
    ? "已跳过 Cascadia Mono，回退到 Consolas 或系统等宽字体"
    : status;
  code.style.fontSize = size.value + "px";
  code.style.verticalAlign = shift.value + "px";
  document.querySelector("#sizeValue").value = size.value + " px";
  document.querySelector("#shiftValue").value = shift.value + " px";
  document.querySelector("#mode").textContent =
    size.value === "16" && shift.value === "0" ? "同字号" : "视觉校准";
  measure();
}

document.querySelector("form").addEventListener("input", render);
document.querySelector("form").addEventListener("reset", () => requestAnimationFrame(render));
window.addEventListener("resize", measure);
document.querySelector("#copy").addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText(code.textContent);
    result.textContent = "已复制";
  } catch {
    window.getSelection().selectAllChildren(code);
    result.textContent = "已选中代码，请手动复制";
  }
});
render();

if (document.fonts) {
  document.fonts.load('16px "Proof Mono"').then(faces => {
    if (!faces.length || !ctx) return;
    // A load can resolve under a local-font restriction despite actual fallback.
    ctx.font = '16px "Proof Mono", Consolas, monospace';
    const width = ctx.measureText(code.textContent).width;
    ctx.font = "16px Consolas, monospace";
    status = ctx.measureText(code.textContent).width === width
      ? "与回退字体等宽，Cascadia Mono 实际命中未知"
      : "Cascadia Mono 加载探测通过，实际字形仍需核对";
  }).catch(() => {
    status = "Cascadia Mono 不可用或受限，回退到 Consolas 或系统等宽字体";
  }).finally(render);
}
