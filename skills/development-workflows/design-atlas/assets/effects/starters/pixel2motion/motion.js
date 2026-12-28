const motion = { durationMs: 2400, turnDeg: 48, liftPercent: 4, delayMs: 100 };

// The single approved SVG stays visible until motion is actually requested.
const still = document.querySelector("figure img");
const controls = document.querySelector(".controls");
const play = document.querySelector("#play");
const restart = document.querySelector("#restart");
const seek = document.querySelector("input");
const clock = document.querySelector(".clock");
const statusLine = document.querySelector("[role=status]");
const reduced = matchMedia("(prefers-reduced-motion: reduce)");
const { durationMs, turnDeg, liftPercent, delayMs } = motion;
const positions = [[1, -1], [1, 1], [-1, 1], [-1, -1]];
const wings = [];
let frame = null, elapsed = 0, started;

function seconds(ms) {
  return (ms / 1000).toFixed(2);
}

// Ease both ends to rest. Only radial movement is staggered, to keep gaps open.
function pulse(fraction) {
  return fraction <= 0 || fraction >= 1 ? 0 : Math.sin(Math.PI * fraction) ** 2;
}

function show(ms) {
  elapsed = ms;
  seek.value = ms;
  clock.textContent = `${seconds(ms)} / ${seconds(durationMs)} s`;
  if (ms === 0 || ms === durationMs) {
    still.style.opacity = 1;
    for (const wing of wings.splice(0)) wing.remove();
    return;
  }
  const turn = turnDeg * pulse(ms / durationMs);
  positions.forEach(([x, y], i) => {
    if (!wings[i]) {
      const img = still.cloneNode();
      img.alt = "";
      img.className = "wing";
      img.style.opacity = 1;
      img.style.clipPath = `inset(${y > 0 ? 50 : 0}% ${x < 0 ? 50 : 0}% ${y < 0 ? 50 : 0}% ${x > 0 ? 50 : 0}%)`;
      still.parentNode.append(img);
      wings.push(img);
    }
    const offset = liftPercent * pulse((ms - delayMs * i) / (durationMs - delayMs * 3));
    wings[i].style.transform = `rotate(${turn}deg) translate(${x * offset}%, ${y * offset}%)`;
  });
  still.style.opacity = 0;
}

function pause() {
  if (frame !== null) cancelAnimationFrame(frame);
  frame = null;
  play.textContent = elapsed > 0 && elapsed < durationMs ? "继续" : "播放";
  statusLine.textContent = elapsed === durationMs ? "已归位" : elapsed ? "已暂停" : "就绪";
}

function tick(now) {
  show(Math.max(0, Math.min(durationMs, Math.round(now - started))));
  if (elapsed === durationMs) pause();
  else frame = requestAnimationFrame(tick);
}

function start(ms) {
  if (reduced.matches || document.hidden) return;
  pause();
  show(ms);
  started = performance.now() - ms;
  play.textContent = "暂停";
  statusLine.textContent = "播放中";
  frame = requestAnimationFrame(tick);
}

function reset() {
  show(0);
  pause();
  controls.hidden = reduced.matches;
  if (reduced.matches) statusLine.textContent = "已减动 · 静态展示";
}

if (window.CSS?.supports("clip-path", "inset(50%)") && window.requestAnimationFrame &&
    Number.isSafeInteger(durationMs) && Number.isFinite(turnDeg) && Number.isFinite(liftPercent) &&
    durationMs > 3 * delayMs && Number.isSafeInteger(delayMs) && delayMs >= 0 &&
    liftPercent >= 0 && liftPercent <= 5) {
  seek.max = durationMs;
  play.onclick = () => frame === null ? start(elapsed === durationMs ? 0 : elapsed) : pause();
  restart.onclick = () => start(0);
  seek.oninput = () => {
    if (reduced.matches) return;
    show(seek.valueAsNumber);
    pause();
  };
  reduced.addEventListener("change", reset);
  document.addEventListener("visibilitychange", () => {
    if (document.hidden && frame !== null) pause();
  });
  const observer = window.IntersectionObserver && new IntersectionObserver(([entry]) => {
    if (!entry.isIntersecting && frame !== null) pause();
  });
  window.addEventListener("pagehide", () => {
    observer?.disconnect();
    reset();
  });
  window.addEventListener("pageshow", () => {
    observer?.observe(still);
    reset();
  });
  reset();
}
