"use strict";

const desk = document.querySelector("form");
const settings = document.querySelector(".settings");
const log = document.querySelector('[role="log"]');
const initialLog = log.textContent;
const note = document.querySelector("article");
const [chinese, english] = note.querySelectorAll("p");

function gap(first, second) {
  return Math.round(second.getBoundingClientRect().top - first.getBoundingClientRect().bottom);
}

function lines(paragraph) {
  const range = document.createRange();
  range.selectNodeContents(paragraph);
  const rows = new Set(Array.from(range.getClientRects(), rect => Math.round(rect.top)));
  return rows.size;
}

function report(selector, parts) {
  const output = document.querySelector(selector);
  const message = parts.map(part => part.replaceAll(" ", "\u00a0")).join(" · ");
  if (output.value !== message) output.value = message;
}

function measure() {
  settings.classList.toggle("grouped", desk.elements.spacing.value === "grouped");
  note.style.width = desk.elements.measure.value + "rem";
  note.classList.toggle("loose", desk.elements.leading.checked);
  note.classList.toggle("spread", desk.elements.paragraph.checked);
  const [title, explanation, next] = settings.querySelectorAll("h3, p");
  report("#gaps", [`组内 ${gap(title, explanation)} px`, `组间 ${gap(explanation, next)} px`]);
  report("#metrics", [
    `实宽 ${chinese.clientWidth} px`, `行高 ${parseFloat(getComputedStyle(chinese).lineHeight)} px`,
    `段距 ${gap(chinese, english)} px`, `中文 ${lines(chinese)} 行`, `英文 ${lines(english)} 行`,
  ]);
}

settings.addEventListener("change", ({target}) => {
  log.textContent = (target.checked ? "已开启" : "已关闭") + target.labels[0].textContent;
});
desk.addEventListener("change", measure);
desk.addEventListener("reset", () => {
  log.textContent = initialLog;
  // Native form controls regain their default values after the reset event.
  requestAnimationFrame(() => {
    measure();
    desk.querySelector("input").focus();
  });
});
window.addEventListener("resize", measure);
if ("ResizeObserver" in window) {
  const observer = new ResizeObserver(measure);
  observer.observe(note);
  observer.observe(settings);
}
measure();
