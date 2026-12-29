"use strict";

const locations = ["North Jetty", "East Channel", "Reed Bay", "West Pier"];
const recordings = Array.from({length: 18}, (_, id) => ({
  id, name: locations[id % 4], file: String.fromCharCode(65 + id) + (7 + id * 2) % 10 + ".wav",
  time: `06:${String(id * 3 + 4).padStart(2, "0")}`,
  starred: id % 5 === 1, decision: id % 3 === 2 ? "Keep" : "Pending", markers: 99,
}));
let current = recordings[0];
let filter = "All recordings";
const filters = {
  "All recordings": ["audio", () => true],
  "Starred": ["star", track => track.starred],
  "Unreviewed": ["clock", track => track.decision === "Pending"],
};
for (const station of locations) filters[station] = ["pin", track => track.name === station];

function select(track) {
  current = track;
  byId("stamp").textContent = `14 May 2026  /  ${track.time} UTC  /  Stereo`;
  document.querySelector("h1").textContent = track.name;
  byId("filename").textContent = `潮汐记录 / Estuary survey — ${track.name} · ${track.file}`;
  byId("star").setAttribute("aria-pressed", String(track.starred));
  renderList();
  draw();
  refresh();
}

// Save acknowledgements may arrive while a different row owns keyboard focus.
const rows = new Map(recordings.map(track => {
  const item = document.createElement("button");
  item.setAttribute("aria-label", `Open ${track.name} · ${track.file}`);
  item.innerHTML = `<small></small><span><b>${track.name}</b><small>潮汐记录 · ${track.file}</small></span>${icon("star")}`;
  item.onclick = () => {
    select(track);
    if (drawer.open) drawer.close();
    document.querySelector("h1").focus();
  };
  return [track, item];
}));

function renderList() {
  position.textContent = `${recordings.indexOf(current) + 1} of ${recordings.length}`;
  for (const item of library.querySelectorAll("button[data-filter]")) {
    item.setAttribute("aria-pressed", String(item.dataset.filter === filter));
    item.querySelector("small").textContent = recordings.filter(filters[item.dataset.filter][1]).length;
  }
  const list = byId("tracks");
  const matches = recordings.filter(filters[filter][1]);
  byId("total").textContent = matches.length;
  const focus = document.activeElement;
  const slot = Array.from(list.querySelectorAll("button:not([hidden])")).indexOf(focus);
  const anchor = slot < 0 ? 0 : focus.getBoundingClientRect().top;
  recordings.forEach((track, index) => {
    const item = rows.get(track);
    if (list.children[index] !== item) list.insertBefore(item, list.children[index] || null);
    item.hidden = !matches.includes(track);
    item.setAttribute("aria-current", String(track === current));
    item.querySelector("small").textContent = String(index + 1).padStart(2, "0");
    item.querySelector("svg").style.display = track.starred ? "" : "none";
  });
  byId("noMatches").hidden = matches.length > 0;
  if (slot < 0) return;
  if (focus.hidden) {
    const next = rows.get(matches[Math.min(slot, matches.length - 1)]);
    (next || byId("filters").firstElementChild).focus();
  } else {
    list.scrollTop += focus.getBoundingClientRect().top - anchor;
  }
}

for (const [name, [symbol]] of Object.entries(filters)) {
  const item = document.createElement("button");
  item.dataset.filter = name;
  item.innerHTML = `${icon(symbol)}${name}<small></small>`;
  item.onclick = () => {
    filter = name;
    renderList();
    byId("tracks").scrollTop = 0;
  };
  byId(symbol === "pin" ? "stations" : "filters").append(item);
}
byId("star").onclick = () => {
  current.starred = !current.starred;
  byId("star").setAttribute("aria-pressed", String(current.starred));
  renderList();
};
const position = byId("position");
const menu = byId("positions");
function move(slot) {
  if (menu.matches(":popover-open")) {
    menu.hidePopover();
    position.focus();
  }
  if (slot < 0 || slot >= recordings.length) return;
  recordings.splice(recordings.indexOf(current), 1);
  recordings.splice(slot, 0, current);
  renderList();
  if (!library.hidden) rows.get(current).scrollIntoView({block:"nearest"});
}
byId("earlier").onclick = () => move(recordings.indexOf(current) - 1);
byId("later").onclick = () => move(recordings.indexOf(current) + 1);
position.onkeydown = event => {
  if (!event.altKey || !["ArrowUp", "ArrowDown"].includes(event.key)) return;
  event.preventDefault();
  move(recordings.indexOf(current) + (event.key === "ArrowDown" ? 1 : -1));
};

function placeMenu() {
  const rect = position.getBoundingClientRect();
  menu.style.right = Math.max(12, innerWidth - rect.right) + "px";
  menu.style.top = (rect.bottom + 8) + "px";
  menu.style.maxHeight = Math.min(360, main.getBoundingClientRect().bottom - rect.bottom - 20) + "px";
}
menu.onbeforetoggle = event => {
  if (event.newState !== "open") return;
  placeMenu();
  menu.replaceChildren();
  recordings.forEach((track, slot) => {
    const item = document.createElement("button");
    item.setAttribute("role", "menuitem");
    item.tabIndex = -1;
    item.textContent = `${String(slot + 1).padStart(2, "0")} · ${track.name} · ${track.file}`;
    if (track === current) item.setAttribute("aria-current", "true");
    item.onclick = () => move(slot);
    menu.append(item);
  });
  menu.querySelector("[aria-current]").autofocus = true;
};
menu.onkeydown = event => {
  const index = Array.from(menu.children).indexOf(event.target);
  const last = recordings.length - 1;
  const next = {Home: 0, End: last, ArrowDown: index === last ? 0 : index+1,
    ArrowUp: index === 0 ? last : index-1}[event.key];
  if (next !== undefined) {
    event.preventDefault();
    menu.children[next].focus();
  } else if (event.key === "Tab") {
    menu.hidePopover();
    position.focus();
  }
};
window.addEventListener("resize", () => {
  if (menu.matches(":popover-open")) placeMenu();
});
const feedback = byId("feedback");
const decision = byId("decision");
const save = byId("save");
const markers = byId("markers");

function refresh() {
  const {busy, failed} = current;
  const draft = current.draft || current;
  decision.value = draft.decision;
  markers.textContent = `${draft.markers} markers`;
  decision.disabled = !!busy;
  byId("minus").disabled = !!busy || draft.markers === 0;
  byId("plus").disabled = !!busy || draft.markers === 999;
  save.setAttribute("aria-disabled", String(!!busy || !current.draft));
  save.textContent = busy ? "Saving…" : failed ? "Retry save" : "Save changes";
  feedback.classList.toggle("error", !!failed);
  const text = failed ? "Save failed. Draft kept." : busy ? "Saving locally…" :
    current.draft ? "Unsaved changes" : `Saved locally · ${current.decision} · ${current.markers} markers`;
  if (feedback.textContent !== text) feedback.textContent = text;
}
function edit(delta = 0) {
  const number = (current.draft || current).markers + delta;
  current.draft = number === current.markers && decision.value === current.decision ? null :
    {markers:number, decision:decision.value};
  current.failed = false;
  refresh();
  markers.getAnimations().forEach(animation => animation.cancel());
  if (delta && !root.matches(".reduce") && !document.hidden && markers.animate) {
    markers.animate([{transform:`translateY(${delta * 5}px)`}, {transform:"none"}], {duration:200});
  }
}
decision.onchange = () => edit();
byId("plus").onclick = () => edit(1);
byId("minus").onclick = () => edit(-1);
save.onclick = () => {
  const track = current;
  if (track.busy || !track.draft) return;
  track.busy = true;
  track.failed = false;
  const fail = controls.get("fail").checked;
  controls.get("fail").checked = false;
  refresh();
  setTimeout(() => {
    track.busy = false;
    track.failed = fail;
    if (!fail) {
      Object.assign(track, track.draft);
      track.draft = null;
      renderList();
    }
    if (track === current) refresh();
  }, 600);
};

let loading;
function draw() {
  clearTimeout(loading);
  byId("loading").hidden = true;
  byId("display").classList.remove("busy");
  let bars = "";
  let grid = "";
  for (let x = 0; x <= 800; x += 40) grid += `M${x} 0v160`;
  for (let x = 0; x < 800; x += 4) {
    const phase = x * .023 + current.id;
    const peak = 6 + 60 * Math.abs(Math.cos(phase) * Math.sin(phase * .35) * Math.sin(x * 2.4));
    bars += `M${x} ${80 - Math.round(peak)}v${Math.round(peak * 2)}`;
  }
  byId("wave").innerHTML = `<path stroke="currentColor" opacity=".15" d="${grid}M0 80h800"/>
    <path fill="#53bda3" opacity=".26" d="M290 0h186v160H290z"/>
    <path stroke="#88ead2" stroke-width="2.6" d="${bars}"/>
    <path stroke="#ffcb81" stroke-width="2" d="M290 0v160 M476 0v160"/>`;
}
byId("reload").onclick = () => {
  clearTimeout(loading);
  byId("loading").hidden = false;
  byId("display").classList.add("busy");
  loading = setTimeout(draw, 900);
};
settings({fail:"Fail next save", broken:"Reproduce layout shifts"},
  "Move a recording with Alt + ↑ / ↓ on the position button. Reload the waveform or resize across 1060 px to compare layouts.");
controls.get("broken").onchange = event => root.classList.toggle("broken", event.target.checked);
dock.addEventListener("change", () => {
  if (root.matches(".broken") && !dock.matches) expanded = false;
});
highlight(byId("chart"));
select(current);
