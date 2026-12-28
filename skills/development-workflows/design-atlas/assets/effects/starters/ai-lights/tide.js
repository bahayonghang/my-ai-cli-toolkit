// One local job per immutable snapshot. There is no timer or simulated service.
const pulseMs = 720;
const field = document.querySelector("#series");
const action = document.querySelector("#action");
const receive = document.querySelector("#receive");
const late = document.querySelector("#late");
const count = document.querySelector("#count");
const log = document.querySelector("#history");
const region = document.querySelector('[role="status"]');
let sequence = 0;
let current = null;
let held = null;
let resultVisible = false;

const edge = document.querySelector("#edge");
const light = document.querySelector("#light");
const quiet = matchMedia("(prefers-reduced-motion: reduce), (forced-colors: active)");
let flash;

function stopPulse() {
  flash?.cancel();
  flash = null;
}

function pulse() {
  if (!light.checked || quiet.matches || document.hidden || !edge.animate) return;
  flash = edge.animate([{opacity: 0}, {opacity: 1, offset: .22}, {opacity: 0}], pulseMs);
}

function read(text) {
  const cells = text.split(/[,，]/);
  if (cells.length !== 24) throw Error("需要 24 个读数，当前有 " + cells.length + " 个。");
  return cells.map((raw, i) => {
    const cell = raw.trim();
    if (!/^\d{1,3}$/.test(cell)) throw Error("请检查 " + i + " 时的读数，应为 0 至 999 的整数。");
    return Number(cell);
  });
}

// Sent as a local Blob so the folder can run directly under file://.
function analyse({data: {id, text}}) {
  try {
    const rows = read(text);
    let high = 0, low = 0;
    rows.forEach((cm, hour) => {
      if (cm > rows[high]) high = hour;
      if (cm < rows[low]) low = hour;
      postMessage({id, count: hour + 1});
    });
    postMessage({id, result: high + " 时最高 " + rows[high] + " cm，潮差 " + (rows[high] - rows[low]) + " cm。"});
  } catch (error) {
    postMessage({id, error: error.message});
  }
}

function record(message) {
  const entry = document.createElement("li");
  entry.textContent = message;
  log.prepend(entry);
  if (log.children.length > 8) log.lastElementChild.remove();
}

function show(title, detail) {
  const heading = document.createElement("h3");
  const note = document.createElement("p");
  heading.textContent = title;
  note.textContent = detail;
  region.replaceChildren(heading, note);
  record(title);
}

function finish(state, message) {
  const {id, worker} = current;
  current = null;
  worker?.terminate();
  stopPulse();
  field.readOnly = false;
  resultVisible = state === "已完成";
  action.textContent = resultVisible ? "再次分析" : "重试";
  const returnFocus = document.activeElement === receive;
  receive.disabled = true;
  receive.textContent = "接收";
  if (returnFocus) action.focus();
  show(id + " · " + state, message);
}

function deliver(packet) {
  if (!packet) return;
  if (packet.id !== current?.id) {
    record(packet.id + " · 迟到，已忽略");
    return;
  }
  finish("已完成", packet.result);
}

function update({data}) {
  if (data.id !== current?.id || current.packet) return;
  if (data.count) {
    count.textContent = data.count + " / 24";
  } else if (data.error) {
    finish("分析失败", data.error);
  } else {
    current.worker.terminate();
    current.packet = data;
    receive.textContent = "接收 " + data.id;
    receive.disabled = false;
    show(data.id + " · 待接收", "计算完成。请接收结果，或取消本次请求。");
  }
}

function start() {
  const id = sequence < 26 ? String.fromCharCode(65 + sequence) : String(sequence + 1);
  sequence++;
  current = {id};
  resultVisible = false;
  field.readOnly = true;
  action.textContent = "取消 " + id;
  count.textContent = "0 / 24";
  show(id + " · 分析中", "正在逐时比对潮位。");
  pulse();
  function unavailable() {
    if (current?.id === id && !current.packet) finish("分析失败", "无法启动本地计算，请检查 Worker 权限。");
  }
  let url;
  try {
    const code = read.toString() + "\nonmessage = " + analyse.toString();
    url = URL.createObjectURL(new Blob([code], {type: "text/javascript"}));
    const worker = current.worker = new Worker(url);
    worker.onmessage = update;
    worker.onerror = unavailable;
    worker.postMessage({id, text: field.value});
  } catch {
    unavailable();
  } finally {
    if (url) URL.revokeObjectURL(url);
  }
}

function cancel() {
  if (current.packet) {
    held = current.packet;
    late.hidden = false;
    late.textContent = "补送 " + held.id;
    late.setAttribute("aria-disabled", "false");
  }
  finish("已取消", "可修改读数后重试。已取消的结果不会生效。");
}

action.onclick = () => current ? cancel() : start();
receive.onclick = () => deliver(current?.packet);
late.onclick = () => {
  if (!held) return;
  deliver(held);
  held = null;
  late.setAttribute("aria-disabled", "true");
};
// The plot is a transcription of the editable field, never a progress meter.
function plot() {
  const chart = document.querySelector("#plot");
  chart.replaceChildren();
  let rows;
  try {
    rows = read(field.value);
  } catch (error) {
    chart.textContent = error.message;
    return;
  }
  const ceiling = Math.max(50, Math.ceil(Math.max(...rows) / 50) * 50);
  const scale = document.createElement("div");
  for (const cm of [ceiling, ceiling / 2, 0]) {
    const mark = document.createElement("span");
    mark.textContent = cm;
    scale.append(mark);
  }
  chart.append(scale);
  rows.forEach((cm, hour) => {
    const bar = document.createElement("div");
    bar.style.setProperty("--level", (100 * cm / ceiling) + "%");
    if ([0, 6, 12, 18, 23].includes(hour)) {
      const label = document.createElement("span");
      label.textContent = String(hour).padStart(2, "0");
      bar.append(label);
    }
    chart.append(bar);
  });
}

light.onchange = stopPulse;
quiet.addEventListener("change", stopPulse);
document.addEventListener("visibilitychange", stopPulse);
window.addEventListener("pagehide", () => {
  stopPulse();
  if (current) finish("已取消", "已离开分析页。请重试。");
  held = null;
  late.hidden = true;
});
field.oninput = () => {
  plot();
  if (resultVisible) {
    resultVisible = false;
    show("读数已修改", "请重新分析当前读数。");
    action.textContent = "开始分析";
    count.textContent = "0 / 24";
  }
};
plot();
action.disabled = false;
