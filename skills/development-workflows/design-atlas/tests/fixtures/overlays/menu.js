// Original print desk supplied to evaluators.
const stack = [];
function closeMenu() {
  const { button, panel } = stack.pop();
  panel.hidden = true;
  button.ariaExpanded = "false";
  button.focus();
}

function openMenu(button) {
  while (stack.length && !stack.at(-1).panel.contains(button)) closeMenu();
  const panel = document.getElementById(button.getAttribute("aria-controls"));
  const anchor = button.getBoundingClientRect();
  panel.hidden = false;
  panel.style.left = (stack.length
    ? anchor.left > innerWidth / 2 ? anchor.left - panel.offsetWidth - 18 : anchor.right + 18
    : Math.min(anchor.left, innerWidth - panel.offsetWidth - 12)) + "px";
  panel.style.top = (stack.length ? anchor.top : anchor.top - panel.offsetHeight - 12) + "px";
  button.ariaExpanded = "true";
  stack.push({ button, panel });
  panel.firstElementChild.focus();
}

for (const button of document.querySelectorAll("[aria-controls]")) {
  button.ariaExpanded = "false";
  button.onclick = () => openMenu(button);
  if (button.role === "menuitem") {
    button.onmouseenter = () => openMenu(button);
    button.onmouseleave = () => setTimeout(() => {
      while (stack.length > 1) closeMenu();
    }, 180);
  }
}
for (const item of document.querySelectorAll("[role=menuitem]:not([aria-controls])")) {
  item.onclick = () => {
    document.querySelector("output").value = item.textContent;
    while (stack.length) closeMenu();
  };
}
document.onkeydown = event => {
  if (event.key === "Escape" && stack.length) closeMenu();
};
