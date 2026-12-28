"use strict";

const byId = id => document.getElementById(id);
const live = document.documentElement.hasAttribute("data-live");
const phase = byId("phase");
const title = byId("departure");
const mark = byId("mark");

function measure() {
  const range = document.createRange();
  range.setStart(title.firstChild, 0);
  range.setEnd(title.firstChild, 5);
  const width = range.getBoundingClientRect().width;
  const leading = parseFloat(getComputedStyle(title).lineHeight);
  const lines = Math.round(title.getBoundingClientRect().height / leading);
  const y = byId("action").getBoundingClientRect().y - byId("ticket").getBoundingClientRect().y;
  byId("measure").textContent = `11:11 width ${width.toFixed(2)} px · ${lines} × ${leading} px lines · Button top ${y.toFixed(2)} px from ticket edge`;
}

function update() {
  if (!live) {
    title.className = phase.value;
    byId("slot").classList.toggle("reserved", byId("reserve").checked);
    byId("state").textContent = phase.selectedOptions[0].text + " · simulated";
    mark.textContent = byId("han").checked ? "中" : "";
    const system = byId("system").checked;
    mark.style.fontFamily = system ? "system-ui" : "serif";
    byId("coverage").textContent = !mark.textContent
      ? "No U+4E2D in the switcher."
      : system ? "U+4E2D uses the system stack. No extra web face needed."
        : "U+4E2D may trigger its own web subset. Verify the request on a cold load.";
  }
  measure();
}

byId("action").onclick = () => { byId("result").textContent = "East · Ticket 11 selected"; };
const controls = document.querySelector("form");
if (controls) controls.onchange = update;
if (controls) controls.onreset = () => {
  byId("result").textContent = "";
  document.querySelector("details").open = false;
  requestAnimationFrame(update);
};
window.addEventListener("resize", measure);
document.fonts.ready.then(measure);
update();
