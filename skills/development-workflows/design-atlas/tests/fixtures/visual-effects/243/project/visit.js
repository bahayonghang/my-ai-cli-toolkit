const byId = id => document.getElementById(id);
const record = byId("record");
const list = byId("list");
const key = "visit:" + record.dataset.id;
const item = Array.from(record.querySelectorAll("h1,dd"), el => el.textContent).join("　");
let from;

function showList(button) {
  from = button;
  const saved = sessionStorage.getItem(key);
  list.querySelector("p").textContent = saved || "还没有展品。";
  byId("remove").hidden = !saved;
  record.hidden = true;
  list.hidden = false;
  list.querySelector("h1").focus();
}

byId("visit").onclick = event => showList(event.currentTarget);
byId("save").onclick = event => {
  sessionStorage.setItem(key, item);
  showList(event.currentTarget);
};
byId("remove").onclick = () => {
  sessionStorage.removeItem(key);
  showList(from);
};
byId("back").onclick = () => {
  list.hidden = true;
  record.hidden = false;
  from.focus();
};
byId("read").onclick = () => document.querySelector("dialog").showModal();
