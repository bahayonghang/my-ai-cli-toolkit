// Independent repair for the print desk. Times here belong only to this sample.
const stack = [];
const submenu = button => document.getElementById(button.getAttribute("aria-controls"));
let pending, previous;

const back = document.createElement("button");
back.role = "menuitem";
back.textContent = "Back";
back.style.cssText = "position:sticky;top:0";
back.onclick = () => closeTo(stack.length - 1, true);

function cancelIntent() {
  clearTimeout(pending?.id);
  pending = null;
}

function defer(button, delay, action) {
  if (pending?.button === button) return;
  cancelIntent();
  const id = setTimeout(() => {
    if (pending?.id !== id || !button.isConnected) return;
    cancelIntent();
    action();
  }, delay);
  pending = { button, id };
}

function closeTo(depth, restore = false) {
  cancelIntent();
  const opener = stack[depth]?.button;
  while (stack.length > depth) {
    const { button, panel } = stack.pop();
    panel.hidden = true;
    button.ariaExpanded = "false";
  }
  layout();
  if (restore) opener?.focus();
}

const header = document.querySelector("header");
const footer = document.querySelector("footer");
const main = document.querySelector("main");
const tools = document.querySelector(".tools");
const dialog = document.querySelector("dialog");
const style = document.createElement("style");
style.textContent = `
  dialog[open] { display: flex; flex-direction: column }
  dialog ol, [role=menu] { overflow-y: auto }
  [role=menu] { scroll-padding-block-start: 44px }
`;
document.head.append(style);

function layout() {
  const top = header.getBoundingClientRect().bottom + 12;
  const bottom = footer.getBoundingClientRect().top - 12;
  dialog.style.top = top + "px";
  dialog.style.bottom = (innerHeight - bottom) + "px";
  dialog.style.maxHeight = (bottom - top) + "px";
  back.remove();
  if (!stack.length) return;

  const bar = tools.getBoundingClientRect();
  const above = bar.top - 12;
  const below = bar.bottom + 12;
  const useAbove = above - top >= bottom - below;
  const start = useAbove ? top : below;
  const limit = useAbove ? above : bottom;
  const root = stack[0];
  root.panel.hidden = false;
  const width = root.panel.offsetWidth;
  const x = Math.min(root.button.getBoundingClientRect().left, innerWidth - width - 12);
  const span = (width + 12) * (stack.length - 1);
  const fitsLeft = x - span >= 12;
  const fitsRight = x + width + span <= innerWidth - 12;
  if (!fitsRight) root.side = -1;
  if (!fitsLeft) root.side = 1;
  const single = !fitsLeft && !fitsRight;
  if (single) stack.at(-1).panel.prepend(back);
  for (const [level, entry] of stack.entries()) {
    const { button, panel } = entry;
    panel.hidden = single && level < stack.length - 1;
    if (panel.hidden) continue;
    panel.style.maxHeight = (limit - start) + "px";
    panel.style.left = (single ? x : x + (root.side || 1) * (width + 12) * level) + "px";
    const y = single ? bar.top : button.getBoundingClientRect().top;
    panel.style.top = Math.max(start, Math.min(y, limit - panel.offsetHeight)) + "px";
  }
}

layout();
function reposition() {
  cancelIntent();
  for (const entry of stack) entry.origin = null;
  const bar = tools.getBoundingClientRect();
  const clip = main.getBoundingClientRect();
  if (stack.length && (bar.bottom <= clip.top || bar.top >= clip.bottom)) {
    closeTo(0);
    main.focus({ preventScroll: true });
  }
  layout();
}
window.onresize = main.onscroll = reposition;

function openMenu(button, point) {
  const depth = stack.findIndex(entry => entry.panel.contains(button)) + 1;
  closeTo(depth);
  const panel = submenu(button);
  panel.hidden = false;
  button.ariaExpanded = "true";
  const entry = { button, panel, origin: point };
  stack.push(entry);
  layout();
  if (!point) Array.from(panel.children).find(row => row !== back).focus();
}

function aimedAt({ panel, origin }, point, last) {
  if (!origin || !last) return false;
  const box = panel.getBoundingClientRect();
  const edge = box.left > origin.x ? box.left : box.right;
  if (Math.abs(edge - point.x) >= Math.abs(edge - last.x)) return false;
  const t = (point.x - origin.x) / (edge - origin.x);
  return t > 0 && t <= 1 &&
    point.y >= origin.y + (box.top - origin.y) * t &&
    point.y <= origin.y + (box.bottom - origin.y) * t;
}

document.onpointermove = event => {
  if (event.pointerType !== "mouse" || !stack.length) return;
  const point = { x: event.clientX, y: event.clientY };
  const last = previous;
  previous = point;
  const depth = stack.findIndex(entry => entry.panel.contains(event.target)) + 1;
  if (!depth) {
    if (event.target === stack[0].button) cancelIntent();
    else defer(document.body, 240, () => closeTo(0, true));
    return;
  }
  const row = event.target.closest("button");
  const child = stack[depth];
  if (!row || child?.button === row) {
    cancelIntent();
    if (row) child.origin = point;
    return;
  }
  const select = () => submenu(row) ? openMenu(row, point) : closeTo(depth);
  if (child && aimedAt(child, point, last)) defer(row, 300, select);
  else if (child) select();
  else if (submenu(row)) defer(row, 140, select);
  else cancelIntent();
};

document.onpointercancel = cancelIntent;
document.onpointerdown = event => {
  cancelIntent();
  if (stack.length && event.target !== stack[0].button &&
      !stack.some(({ panel }) => panel.contains(event.target))) closeTo(0);
};
window.addEventListener("pagehide", cancelIntent);
for (const button of document.querySelectorAll("[aria-controls]")) {
  button.ariaExpanded = "false";
  button.onclick = () => stack[0]?.button === button ? closeTo(0, true) : openMenu(button);
}
for (const item of document.querySelectorAll("[role=menuitem]:not([aria-controls])")) {
  item.onclick = () => {
    document.querySelector("output").value = item.textContent;
    closeTo(0, true);
  };
}
document.onkeydown = event => {
  cancelIntent();
  const top = stack.at(-1);
  if (!top) return;
  if (event.key === "Tab") return closeTo(0, true);
  const rows = Array.from(top.panel.children);
  const index = rows.indexOf(document.activeElement);
  switch (event.key) {
    case "Escape":
    case "ArrowLeft": closeTo(stack.length - 1, true); break;
    case "ArrowRight":
      if (index >= 0 && submenu(rows[index])) openMenu(rows[index]);
      break;
    case "Home": rows[0].focus(); break;
    case "End": rows.at(-1).focus(); break;
    case "ArrowDown": rows[(index + 1) % rows.length].focus(); break;
    case "ArrowUp": rows.at(index <= 0 ? -1 : index - 1).focus(); break;
    default: return;
  }
  event.preventDefault();
};
