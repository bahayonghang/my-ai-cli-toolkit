"use strict";

const edition = 1;
const tau = 2 * Math.PI;

// Reset the sequence for every frame. Motion changes phase, never the sequence.
function printTide(seed, swell, frame) {
  let state = seed + 1;
  function draw() {
    state = Math.imul(state ^ (state >>> 16), 0x45d9f3b) >>> 0;
    return state / 4294967296;
  }

  const phase = frame / 120 * tau;
  const moon = Math.round(300 + 600 * draw());
  const elevation = Math.round(210 + 64 * draw());
  const wind = draw() * tau;
  const chop = draw() * tau;
  const lines = [
    `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="960" viewBox="0 0 1200 960">`,
    `<title>Tidal Lines v${edition} · seed ${seed} · swell ${swell} · frame ${frame}</title>`,
    '<desc>A copper moon reflected in an indigo sea.</desc>',
    '<defs><linearGradient id="sky" x2="0%" y2="100%"><stop stop-color="#91b9b8"/><stop offset="1" stop-color="#ffe4b4"/></linearGradient>',
    '<linearGradient id="sea" x2="0%" y2="100%"><stop stop-color="#386a73"/><stop offset="1" stop-color="#072f43"/></linearGradient></defs>',
    '<rect width="1200" height="440" fill="url(#sky)"/>',
    '<rect y="400" width="1200" height="560" fill="url(#sea)"/>',
    `<circle cx="${moon}" cy="${elevation}" r="139" fill="#dc512a"/>`,
  ];
  // Dry-brush bands in the sky and a small flock crossing the empty side.
  for (let i = 0; i < 36; i++) {
    const y = Math.round(215 + draw() * 190);
    lines.push(`<path d="M${Math.round(draw() * 1450 - 320)} ${y}h${Math.round(draw() * 460)}" stroke="#ffe3ad" stroke-width="${i % 6 + 1}" opacity=".68"/>`);
  }
  for (let i = 0; i < 7; i++) {
    const x = Math.round((moon > 600 ? 140 : 820) + i * 41);
    const y = Math.round(112 + 11 * Math.abs(i - 3) + draw() * 60);
    lines.push(`<path transform="translate(${x} ${y}) scale(${(draw() + 0.5).toFixed(2)})" fill="#0b384a" d="M-18 -6Q-3 -4 0 2Q8 -8 21 -7Q10 -6 0 7Q-4 1 -18 -6"/>`);
  }

  // A perspective field. Each band occludes the one behind it, including its reflection.
  for (let row = 0; row < 49; row++) {
    const depth = row / 48;
    const y = 397 + depth ** 1.6 * 735;
    const height = (0.09 + depth ** 2) * (14 + swell);
    const bend = wind + depth * 12 + 0.8 * Math.sin(chop + phase + depth * 9);
    const wave = x => Math.round(y + height * (
      Math.sin(x / 137 + bend + phase) +
      0.51 * Math.sin(x / 53 + wind - phase * 2 + depth * 18) +
      0.18 * Math.cos(x / 28 + chop + phase * 3 + depth * 7)
    ));
    const midpoint = x => Math.round((wave(x) + wave(x + 100)) / 2);
    let path = `M-50 ${midpoint(-100)}`;
    for (let x = 0; x <= 1200; x += 100) {
      path += `Q${x} ${wave(x)} ${x + 50} ${midpoint(x)}`;
    }
    const mid = Math.round(moon + 28 * Math.sin(row * 3 + phase) + (draw() - .5) * (85 + 120 * depth));
    const length = Math.round((0.22 + draw()) * (230 - 120 * depth));
    const weight = 2 + row % 4;
    lines.push(`<path d="${path}V1300H-50Z" fill="${row % 3 ? "#103f51" : "#245b67"}" stroke="#90c4ba" stroke-width="${weight}"/>`);
    lines.push(`<path d="${path}" fill="none" stroke="${row % 4 ? "#ffd68c" : "#f57a3c"}" stroke-width="${weight + 4}" stroke-dasharray="0 ${mid + 50 - length / 2} ${length} 5000"/>`);
  }
  lines.push("</svg>");
  return lines.join("\n");
}

function mount() {
  const find = id => document.getElementById(id);
  const art = find("art"), seed = find("seed"), swell = find("swell"), frame = find("frame");
  const form = document.querySelector("form"), play = find("play"), note = find("note");
  const motion = matchMedia("(prefers-reduced-motion: reduce)");
  let timer, visible = true;

  function paint() {
    if (!seed.validity.valid) return;
    find("level").value = swell.value;
    find("tick").value = frame.value;
    const svg = printTide(+seed.value, +swell.value, +frame.value);
    art.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(svg);
  }
  function pause() {
    clearInterval(timer);
    timer = undefined;
    play.textContent = "播放";
    play.disabled = motion.matches;
    note.textContent = motion.matches ? "已开启减动。可手动逐帧调节。" : "";
  }
  play.onclick = () => {
    if (timer || motion.matches) return pause();
    if (!form.reportValidity() || document.hidden) return;
    if (!visible) return (note.textContent = "请滚动到能看到画面的位置再播放。");
    play.textContent = "暂停";
    note.textContent = "";
    timer = setInterval(() => {
      frame.value = (+frame.value + 1) % 120;
      paint();
    }, 100);
  };
  form.oninput = () => { pause(); paint(); };
  form.onsubmit = event => event.preventDefault();
  form.onreset = event => {
    event.preventDefault();
    pause();
    for (const control of [seed, swell, frame]) control.value = control.defaultValue;
    paint();
  };
  find("save").onclick = () => {
    pause();
    if (!form.reportValidity()) return;
    const link = document.createElement("a");
    link.download = `tide-v${edition}-${+seed.value}-${swell.value}-${frame.value}.svg`;
    link.href = art.src;
    link.click();
  };
  const observer = new IntersectionObserver(([entry]) => {
    visible = entry.isIntersecting;
    if (!visible) pause();
  });
  document.addEventListener("visibilitychange", pause);
  motion.addEventListener("change", pause);
  window.addEventListener("pagehide", () => { pause(); observer.disconnect(); });
  window.addEventListener("pageshow", () => { observer.observe(art); paint(); });
  pause();
  paint();
  form.hidden = false;
}

if (typeof document !== "undefined") mount();
