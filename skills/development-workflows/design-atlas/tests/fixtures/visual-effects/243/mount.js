// Same-origin copies of the two reviewed works only. No change to the visit list.
(() => {
  const dialog = document.querySelector("dialog");
  const notes = document.getElementById("notes");
  const reduce = matchMedia("(prefers-reduced-motion: reduce)");
  const fixed = new URL(location.href).searchParams.has("static");
  let sky, reader, paint;

  function cover() {
    paint?.disconnect();
    sky?.remove();
    if (fixed || reduce.matches) return;
    const frame = document.createElement("iframe");
    sky = frame;
    frame.title = "暮色";
    frame.inert = true;
    frame.tabIndex = -1;
    frame.setAttribute("aria-hidden", "true");
    frame.onload = () => {
      const stage = frame.contentDocument?.getElementById("stage");
      if (!frame.isConnected) return;
      if (!stage) return frame.remove();
      const sync = () => frame.classList.toggle("painted", stage.classList.contains("ready"));
      paint = new MutationObserver(sync);
      paint.observe(stage, { attributes: true, attributeFilter: ["class"] });
      sync();
    };
    frame.src = "works/sky/index.html?embed=1&time=2&amount=72";
    document.getElementById("plate").prepend(frame);
  }

  function closeReader() {
    reader?.remove();
    reader = null;
    notes.hidden = false;
  }

  function openReader() {
    if (!dialog.open || reader) return;
    const frame = document.createElement("iframe");
    reader = frame;
    frame.title = "一盏灯的潮汐 · 四章图记";
    frame.hidden = true;
    frame.addEventListener("load", () => {
      if (!frame.isConnected) return;
      const doc = frame.contentDocument;
      if (!doc?.querySelector("article section")) return closeReader();
      doc.addEventListener("keydown", event => {
        if (event.key === "Escape") dialog.close();
      });
      frame.hidden = false;
      notes.hidden = true;
    }, { once: true });
    frame.src = "works/watch/index.html" + (fixed || reduce.matches ? "?static" : "");
    dialog.append(frame);
  }

  document.getElementById("read").addEventListener("click", openReader);
  dialog.addEventListener("close", closeReader);
  reduce.addEventListener("change", cover);
  cover();
})();
