"use strict";

const byId = id => document.getElementById(id);
const form = document.querySelector("form");
const title = byId("title");

function positionTitle() {
  title.classList.toggle("narrow", byId("narrow").checked);
  title.dir = byId("reverse").checked ? "rtl" : "ltr";
  const text = title.querySelector("span");
  text.style.left = "";
  const style = getComputedStyle(title);
  const lines = Math.round(title.clientHeight / parseFloat(style.lineHeight));
  const horizontal = style.direction === "ltr" && style.writingMode === "horizontal-tb";
  let shift = 0;
  if (byId("optical").checked && horizontal && lines === 1) {
    // Use only this specimen's measured trailing ink gap as a trial, never a global offset.
    const ctx = document.createElement("canvas").getContext("2d");
    if (ctx) {
      ctx.font = [style.fontWeight, style.fontSize, style.fontFamily].join(" ");
      const mark = ctx.measureText("。");
      const gap = mark.width - mark.actualBoundingBoxRight;
      const room = title.clientWidth - text.getBoundingClientRect().width;
      if (gap > 0 && gap < room) shift = gap / 2;
    }
  }
  if (shift) text.style.left = shift + "px";
  byId("position").value = lines + " 行 · " + (shift
    ? "向右试移 " + shift.toFixed(1) + " px，请目测复核"
    : "按文本框居中，未偏移");
}

// Only the fixed, horizontal specimen below uses this per-character line probe.
function measurePassage() {
  byId("phrase").classList.toggle("bound", byId("protect").checked);
  const passage = byId("passage");
  passage.style.width = form.elements.measure.value + "px";
  const walker = document.createTreeWalker(passage, NodeFilter.SHOW_TEXT);
  const range = document.createRange();
  const lines = new Map();
  while (walker.nextNode()) {
    const node = walker.currentNode;
    for (let i = 0; i < node.length; i++) {
      range.setStart(node, i);
      range.setEnd(node, i + 1);
      const { top, width } = range.getBoundingClientRect();
      if (width) lines.set(top, (lines.get(top) || "") + node.data[i]);
    }
  }
  const tails = Array.from(lines.values(), line => line.trimEnd().slice(-4));
  const overflow = passage.scrollWidth > passage.clientWidth;
  byId("tails").value = "实宽 " + passage.clientWidth + " px · " +
    (overflow ? "溢出" : "未溢出") + " · 各行末尾　" + tails.join(" / ");
}

function measureSpacing() {
  const samples = byId("spacing");
  const available = CSS.supports("text-autospace", "normal");
  const simulate = byId("fallback").checked;
  const active = available && !simulate && byId("auto").checked;
  samples.classList.toggle("auto", active);
  const widths = Array.from(samples.querySelectorAll("span"),
    span => span.getBoundingClientRect().width.toFixed(2));
  const mode = !available ? "浏览器不支持" : simulate ? "模拟不可用" : active ? "已启用" : "未启用";
  byId("gaps").value = mode + " · 两行框宽 " + widths.join(" / ") + " px";
}

function render() {
  byId("preview").textContent = byId("note").value;
  measureSpacing();
  measurePassage();
  positionTitle();
}

form.addEventListener("input", event => {
  if (event.target === byId("note")) {
    byId("preview").textContent = event.target.value;
  } else {
    render();
  }
});
form.addEventListener("reset", () => {
  form.querySelectorAll("dd").forEach(item => { item.scrollLeft = 0; });
  requestAnimationFrame(render);
});
window.addEventListener("resize", render);
document.fonts.ready.then(render);
render();
