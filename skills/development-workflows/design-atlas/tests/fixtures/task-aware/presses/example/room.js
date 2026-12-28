const trace = new URLSearchParams(location.search).get("task") === "trace";
const alertBox = document.querySelector("#alert");
const hall = document.querySelector("#hall");
const records = document.querySelector("#records");

const archived = new Set();
const detail = document.querySelector("dialog");

if (trace) {
  document.querySelector("h1").textContent = "Stoppages";
  records.className = "trace";
  alertBox.hidden = false;
  detail.querySelector("#archive").hidden = false;
}

function updateSummary(rows) {
  const target = rows.find(p => p.state === "Stopped");
  alertBox.querySelector("#summary").textContent = target
    ? `${target.id} · ${target.state} · ${target.blocked} sheets blocked`
    : "No stoppages in this list";
  const jump = alertBox.querySelector("button");
  jump.hidden = !target;
  jump.onclick = () => {
    const card = records.querySelector(`[data-record-id="${target.id}"]`);
    card.scrollIntoView({block: "center"});
    card.querySelector("button").focus({preventScroll: true});
  };
}

function filteredPresses() {
  return presses.filter(p => !archived.has(p.id) && (hall.value === "All" || hall.value === p.hall));
}

function archive(press, card) {
  const neighbor = card.nextElementSibling || card.previousElementSibling;
  detail.close();
  archived.add(press.id);
  card.remove();
  updateSummary(filteredPresses());
  alertBox.querySelector("#notice").textContent = `${press.id} archived locally`;
  (neighbor?.querySelector("button") || hall).focus();
}

function inspect(press, card) {
  records.querySelector("[aria-current]")?.removeAttribute("aria-current");
  card.setAttribute("aria-current", "true");
  detail.querySelector("h2").textContent = press.id;
  detail.querySelector("#state").textContent = `${press.hall} · ${press.state} · ${press.blocked} sheets blocked`;
  detail.querySelector("#specs").textContent = `${press.widthMm} mm · ${press.sheetsPerMin} sheets/min`;
  const event = detail.querySelector("#event");
  event.textContent = "";
  detail.querySelector("#read").onclick = () => {
    event.textContent = `${press.id} · ${press.log}`;
  };
  detail.querySelector("#archive").onclick = () => archive(press, card);
  detail.showModal();
}

function render() {
  records.scrollTop = 0;
  records.replaceChildren();
  alertBox.querySelector("#notice").textContent = "";
  const rows = filteredPresses();
  if (trace) updateSummary(rows);
  for (const press of rows) {
    const card = document.createElement("article");
    card.dataset.recordId = press.id;
    const facts = trace ? `
      <p>${press.state} · ${press.blocked} sheets blocked</p>` : `
      <dl>
        <div><dt>Width</dt><dd>${press.widthMm} mm</dd></div>
        <div><dt>Speed</dt><dd>${press.sheetsPerMin} sheets/min</dd></div>
      </dl>`;
    card.innerHTML = `
      <div><h2>${press.id}</h2><span>${press.hall}</span></div>
      ${facts}
      <button data-action="inspect" aria-label="Inspect ${press.id}">Inspect</button>`;
    // Native tabbing can stop with only the control in view.
    card.addEventListener("focusin", e => {
      if (e.target.matches(":focus-visible")) card.scrollIntoView({block: "nearest"});
    });
    card.querySelector("button").onclick = () => inspect(press, card);
    records.append(card);
  }
}
hall.addEventListener("change", render);
render();
