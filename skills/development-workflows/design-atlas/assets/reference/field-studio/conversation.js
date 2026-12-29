"use strict";

settings({corrupt:"Corrupt next image", broken:"Reproduce stale replies"}, "Start a review, then step through the simulated packets. Cancel and start a new conversation to deliver a late packet.");
const thread = byId("thread");
const messages = byId("messages");
const statusLine = byId("status");
const advance = byId("advance");
const prompt = "Can I loop the marked interval from 00:33 to 00:54?";
const historyPairs = [
  ["Which take is the earliest?", "North Jetty, 06:04 UTC. East Channel starts three minutes later."],
  ["What can I hear in the first take?", "The log lists water under the pier, a bell buoy and two passing launches."],
  ["Is this a single microphone?", "It’s a stereo pair. Keep both channels together when trimming."],
  ["Where are the launches?", "The first wake peaks near 00:28. The second begins just after 00:54."],
  ["How long is the full recording?", "90 seconds. The marked interval covers 21 seconds."],
  ["What’s the source format?", "48 kHz stereo WAV. The original file is unchanged."],
  ["Where should the loop start?", "Try the quiet stretch after the first wake. Listen across the join before committing."],
];

function message(author, text) {
  const row = document.createElement("article");
  const title = document.createElement("b");
  const body = document.createElement("p");
  title.textContent = author;
  body.textContent = text;
  if (author === "You") row.className = "question";
  row.append(title, body);
  messages.append(row);
  return body;
}

function following() {
  return thread.scrollHeight - thread.scrollTop - thread.clientHeight <= 2;
}
function latest() {
  thread.scrollTop = thread.scrollHeight;
  byId("latest").hidden = true;
}
thread.onscroll = () => { byId("latest").hidden = following(); };
byId("latest").onclick = () => {
  thread.focus();
  latest();
};

let active;
let previous;
const ended = new Set(["cancelled", "failed", "done"]);
const first = ["Use the quieter section.\n"];
const burst = ["👩", "\u200d", "💻 标记 · Cafe", "\u0301 buoy fades just before the wake.\n``", "`js\n  const range = [", "33, 54];\n`", "``\n"];
// Each primary action advances one local event. Approval and server confirmation are separate.
const steps = {
  ready: ["Ready for review", "Start review", prompt],
  waiting: ["Waiting for first packet", "First packet", "The local stream is paused. Deliver the next packet to continue.", "receiving", first],
  receiving: ["Receiving", "Request access", "The reviewer needs the marker notes for this interval.", "approval"],
  approval: ["Permission needed", "Allow once", "Read marker notes from A7.wav for this review only? No file will be opened.", "approved"],
  approved: ["Waiting for confirmation", "Resume", "Simulate a reply confirming access.", "resumed"],
  resumed: ["Receiving", "Send burst", "Deliver several fragments of text and code together.", "burst", burst],
  burst: ["Receiving", "Finish", "All fragments arrived. Close the stream when ready.", "done"],
  cancelled: ["Cancelled", "Start review", "This local stream is closed."],
  failed: ["Connection lost", "Retry review", "Your partial reply is still in the history."],
  done: ["Complete", "Start review", "The reply is ready. Copy to the local preview to inspect the source."],
};

function update(phase) {
  const [label, action, detail] = steps[phase];
  const stopped = ended.has(phase) || phase === "ready";
  const focus = document.activeElement;
  if (statusLine.textContent !== label) statusLine.textContent = label;
  statusLine.classList.toggle("failed", phase === "failed");
  byId("context").textContent = detail;
  advance.textContent = action;
  byId("cancel").hidden = byId("fail").hidden = stopped;
  byId("late").hidden = !previous || previous === active || !active;
  byId("copy").hidden = !active?.source;
  if (focus?.hidden) advance.focus();
}

function deliver(owner, phase, chunks = []) {
  if (!active) return;
  const broken = controls.get("broken").checked;
  if (!broken && (owner !== active || ended.has(owner.phase))) return;
  const scroll = broken || following();
  active.phase = phase;
  if (chunks.length) {
    const batch = chunks.join("");
    active.source += batch;
    active.body.append(batch);
  }
  if (ended.has(phase)) {
    active.body.parentElement.querySelector("b").textContent = "Reviewer · " + steps[phase][0];
    if (!active.source) active.body.textContent = "No reply received.";
    stopWave();
  }
  update(phase);
  if (scroll) latest();
}

function start() {
  if (active) previous = active;
  byId("empty")?.remove();
  message("You", prompt);
  active = {body:message("Reviewer", ""), phase:"waiting", source:""};
  update("waiting");
  latest();
}

advance.onclick = () => {
  if (!active || ended.has(active.phase)) return start();
  const [, , , next, chunks] = steps[active.phase];
  deliver(active, next, chunks);
};
byId("fail").onclick = () => deliver(active, "failed");
byId("cancel").onclick = () => deliver(active, "cancelled");
byId("late").onclick = () => {
  deliver(previous, "receiving", ["STALE"]);
  deliver(previous, "approval");
  deliver(previous, "done");
};
byId("new").onclick = () => {
  if (active && !ended.has(active.phase)) deliver(active, "cancelled");
  if (active) previous = active;
  active = null;
  messages.innerHTML = `<div id="empty"><h1>No messages yet</h1><p>Start a review of North Jetty using the field log.</p></div>`;
  update("ready");
  advance.focus();
};
byId("copy").onclick = () => {
  byId("buffer").value = active.source;
  byId("scratch").showModal();
  byId("buffer").select();
};
byId("scratch").querySelector("button").onclick = () => byId("scratch").close();
messages.innerHTML = "<h1>North Jetty review</h1>";
for (const [question, answer] of historyPairs) {
  message("You", question);
  message("Reviewer", answer);
}
update("ready");
latest();
// The local plate must decode before display, even when a previous decode settles later.
const plate = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 300">
  <defs>
    <linearGradient id="sky" x2="0" y2="1">
      <stop stop-color="#7fb3b5"/><stop offset="1" stop-color="#ffe5b6"/>
    </linearGradient>
    <linearGradient id="sea" x2="0" y2="1">
      <stop stop-color="#4e978b"/><stop offset="1" stop-color="#103c43"/>
    </linearGradient>
  </defs>
  <path fill="url(#sky)" d="M0 0H480V202H0Z"/>
  <circle cx="322" cy="109" r="55" fill="#ffdf9f"/>
  <path fill="#8eaaa1" d="M0 122L85 137 164 129 230 158 297 143 365 166 480 116V208H0Z"/>
  <path fill="#4f8077" d="M480 146L388 183 340 181 312 196H480Z"/>
  <path fill="url(#sea)" d="M0 196H480V300H0Z"/>
  <path d="M0 122L39 129 77 149 121 146 150 161 186 161 211 185 230 190 257 208 169 218 131 214 115 221 38 232 0 244Z" fill="#163f47"/>
  <path fill="#fff7d8" d="M129 82H154L161 163H121Z"/>
  <path fill="#da7048" d="M127 106H156L158 128H124Z"/>
  <path fill="#183d42" d="M124 81H159V86H124Z M129 79V60L142 48 154 60V79Z M135 144H143V162H135Z"/>
  <path fill="#ffe496" d="M134 64H149V77H134Z"/>
  <path fill="#235758" d="M0 126L49 138 100 161 118 199 66 218 0 212Z"/>
  <g fill="none" stroke-linecap="round">
    <path d="M227 67q9-4 14 4 4-9 15-9M262 92q6-4 10 2 5-7 10-6M373 60q7-4 11 4 4-9 13-9" stroke="#163f47" stroke-width="3"/>
    <path d="M276 203h88m-72 6h39m8 0h10m-42 6h30m-65 9h50m-19 9h58m-58 9h12m12 2h17m-56 14h27m9 7h14" stroke="#ffe2a5" stroke-width="3"/>
    <path d="M5 246h99m-56 9h70m24-22h98m-26-11h51m-90 18h32m20 28h68m-143 11h47m203-63h78m-104 21h60m-78 19h47m9 20h60" stroke="#a6d5bd" stroke-width="2"/>
  </g>
</svg>`;

let currentDecode;
async function loadScene() {
  const photo = byId("photo");
  const scene = byId("scene");
  const status = byId("imageState");
  const image = new Image();
  currentDecode = image;
  stopWave();
  scene.replaceChildren();
  status.textContent = "";
  image.alt = "North Jetty lighthouse";
  image.src = "data:image/svg+xml," + encodeURIComponent(controls.get("corrupt").checked ? "invalid" : plate);
  controls.get("corrupt").checked = false;
  try {
    await image.decode();
    if (currentDecode !== image) return;
    scene.append(image);
    photo.textContent = "Reload image";
  } catch {
    if (currentDecode !== image) return;
    scene.textContent = "North Jetty · A7.wav";
    status.textContent = "Image unavailable. Field log retained.";
    photo.textContent = "Retry image";
  }
}

byId("photo").onclick = loadScene;
highlight(byId("cover"));
loadScene();
