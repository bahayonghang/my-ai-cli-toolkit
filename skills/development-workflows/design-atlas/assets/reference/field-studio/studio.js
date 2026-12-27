"use strict";

const byId = id => document.getElementById(id);
const main = document.querySelector("main");
const icons = {
  up: "M6 14l6-6 6 6", down: "M6 10l6 6 6-6",
  minus:"M5 12h14", plus:"M5 12h14M12 5v14",
  pane: "M3 4h18v16H3z M10 4v16",
  close: "M6 6l12 12M6 18L18 6",
  reset: "M3 5v6h6M3 11a9 9 0 1 1 2 7",
  audio: "M3 10v4m4-8v12m5-15v18m5-14v10m4-7v4",
  chat: "M4 4h16v13H9l-5 4z M8 9h8 M8 13h4",
  star: "M12 2l3 7 7 .4-5.5 5 1.7 7L12 18l-6.2 3.4 1.7-7-5.5-5L9 9z",
  clock: "M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0 M12 7v5l4 2",
  pin: "M19 10c0 4-7 12-7 12S5 14 5 10a7 7 0 0 1 14 0 M14 10a2 2 0 1 1-4 0 2 2 0 1 1 4 0",
  settings: "M3 7h4m4 0h10M3 17h10m4 0h4 M7 5h4v4H7z M13 15h4v4h-4z",
};

function icon(name) {
  return `<svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24"
    fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"
    stroke-linecap="round"><path d="${icons[name]}"/></svg>`;
}

document.querySelector("header").innerHTML = `
  <strong class="brand">${icon("audio")}Soundings</strong>
  <nav aria-label="Demo">
    <a href="workbench.html">Workbench</a>
    <a href="conversation.html">Conversation</a>
  </nav>
  <div class="actions">
    <button id="reset" aria-label="Reset demo" title="Reset demo">${icon("reset")}<span>Reset</span></button>
    <button id="options" aria-label="Simulation settings" title="Simulation settings">${icon("settings")}<span>Simulation</span></button>
  </div>`;
document.querySelector(`a[href="${location.pathname.split("/").pop()}"]`).setAttribute("aria-current", "page");
for (const item of document.querySelectorAll("[data-icon]")) item.outerHTML = icon(item.dataset.icon);
byId("reset").onclick = () => location.reload();

// One copy of the navigation, temporarily borrowed by the narrow drawer.
const library = byId("library");
const toggle = byId("toggle");
const drawer = document.createElement("dialog");
drawer.className = "drawer";
drawer.setAttribute("aria-label", "Library");
drawer.innerHTML = `<button class="icon" aria-label="Close library">${icon("close")}</button>`;
document.body.append(drawer);
const dock = matchMedia("(min-width: 1060px)");
let expanded = true;
function layout() {
  if (dock.matches && drawer.open) drawer.close();
  if (!drawer.open && library.parentElement === drawer) main.before(library);
  const visible = drawer.open || (dock.matches && expanded);
  if (!visible && library.contains(document.activeElement)) toggle.focus();
  library.hidden = !visible;
  toggle.setAttribute("aria-expanded", String(visible));
}
toggle.onclick = () => {
  if (dock.matches) expanded = !expanded;
  else {
    drawer.append(library);
    drawer.showModal();
  }
  layout();
  if (drawer.open) library.querySelector('[aria-current="true"]')?.scrollIntoView({block: "nearest"});
};
drawer.querySelector("button").onclick = () => drawer.close();
drawer.onclose = layout;
dock.onchange = layout;
layout();
// Effects are optional. Platform preferences always win over demo switches.
const high = matchMedia("(forced-colors: active), (prefers-contrast: more)");
const opaque = matchMedia("(prefers-reduced-transparency: reduce)");
const still = matchMedia("(prefers-reduced-motion: reduce)");
const prefs = document.createElement("dialog");
prefs.setAttribute("aria-labelledby", "settings");
document.body.append(prefs);
const root = document.documentElement;
const controls = new Map();

function settings(extra, help) {
  prefs.innerHTML = `<div class="line"><h2 id="settings">Simulation settings</h2>
    <button class="icon" aria-label="Close settings">${icon("close")}</button></div>
    <p>Offline sample data. Reload or reset to start over.</p>
    <div id="choices"></div><small id="mode"></small><p>${help}</p>`;
  for (const [id, text] of Object.entries({
    dark: "Dark theme", solid: "Reduce transparency", contrast: "High contrast",
    still: "Reduce motion", plain: "Disable decoration", limited: "Simulate missing filters", ...extra,
  })) {
    const label = document.createElement("label");
    const check = document.createElement("input");
    check.type = "checkbox";
    label.append(check, text);
    byId("choices").append(label);
    controls.set(id, check);
  }
  byId("options").onclick = () => prefs.showModal();
  prefs.querySelector("button").onclick = () => prefs.close();
  for (const target of [prefs, high, opaque, still]) target.addEventListener("change", applySettings);
  applySettings();
}

function applySettings() {
  const contrast = high.matches || controls.get("contrast").checked;
  const reduce = still.matches || controls.get("still").checked;
  const noFilter = controls.get("limited").checked || !CSS.supports("backdrop-filter", "blur(1px)");
  const solid = contrast || opaque.matches || controls.get("solid").checked || noFilter;
  const plain = solid || controls.get("plain").checked;
  for (const [name, enabled] of Object.entries({contrast, reduce, solid, plain, dark:controls.get("dark").checked})) {
    root.classList.toggle(name, enabled);
  }
  byId("mode").textContent = [
    contrast ? "High contrast" : solid ? "Solid" : "Web glass",
    plain ? "No edge light" : reduce ? "Static light" : "Edge light",
    reduce ? "Still" : "Motion allowed",
  ].join(" · ");
  if (plain || reduce) stopWave();
  if (reduce) document.getAnimations().forEach(animation => animation.cancel());
}

function stopWave() {
  document.querySelector(".edge")?.getAnimations?.().forEach(animation => animation.cancel());
}

function highlight(feature) {
  const edge = document.createElement("span");
  edge.className = "edge";
  feature.append(edge);
  function start(event) {
    if (event.pointerType === "touch" || document.hidden || root.matches(".plain,.reduce") ||
        !edge.animate || !edge.getAnimations || edge.getAnimations().length) return;
    edge.animate([{transform:"translateX(-100%)"}, {transform:"translateX(250%)"}],
      {duration:1100, easing:"ease-in-out"});
  }
  feature.onpointerenter = feature.onfocusin = start;
  feature.onpointerleave = feature.onpointercancel = feature.onfocusout = stopWave;
  document.addEventListener("visibilitychange", stopWave);
  if (window.IntersectionObserver) {
    new IntersectionObserver(entries => {
      if (!entries.at(-1).isIntersecting) stopWave();
    }).observe(feature);
  }
}
