"use strict";

function makeLayer(host) {
  const seed = 241;
  const areaPerLight = 5200;
  const limit = 64;
  const stepMs = 1000 / 30;
  const canvas = host.querySelector("canvas");
  let lights, context, elapsed, step;

  function start(width, height) {
    if (!width || !height) return false;
    canvas.width = width;
    canvas.height = height;
    context = canvas.getContext("2d");
    if (!context) throw new Error("Canvas 2D unavailable");
    context.fillStyle = getComputedStyle(host).getPropertyValue("--firefly");
    let state = seed >>> 0;
    const sample = () => {
      state = (Math.imul(state, 1664525) + 1013904223) >>> 0;
      return state / 4294967296;
    };
    const count = Math.min(limit, Math.ceil(width * height / areaPerLight));
    lights = Array.from({ length: count }, () => ({
      x: width * sample(), y: height * sample(), phase: sample() * Math.PI * 2,
      radius: 1.25 + sample() * 1.75, speed: 6 + sample() * 10,
    }));
    host.stats.count = count;
    step = -1;
    elapsed = stepMs;
    return true;
  }

  function draw(dt, solid) {
    if (context.isContextLost?.()) throw new Error("Canvas lost");
    elapsed += dt;
    if (elapsed < stepMs) return true;
    // Discard overdue whole steps. A stalled frame never advances twice.
    elapsed %= stepMs;
    host.stats.step = ++step;
    const time = step * stepMs / 1000;
    context.clearRect(0, 0, canvas.width, canvas.height);
    for (const light of lights) {
      const x = light.x + 11 * Math.sin(time + light.phase);
      const y = canvas.height - (light.y + time * light.speed) % canvas.height;
      const pulse = .7 + .3 * Math.cos(time * (1 + light.phase / 4));
      if (!solid) {
        context.globalAlpha = .22 * pulse;
        context.beginPath();
        context.arc(x, y, light.radius * 3 * pulse, 0, 2 * Math.PI);
        context.fill();
      }
      context.globalAlpha = solid ? 1 : pulse;
      context.beginPath();
      context.arc(x, y, light.radius * pulse, 0, 2 * Math.PI);
      context.fill();
    }
    canvas.hidden = false;
    host.stats.draws++;
    return true;
  }

  function reset() {
    canvas.hidden = true;
    canvas.width = canvas.height = 0;
    lights = context = null;
    host.stats.count = 0;
  }

  return { start, draw, reset };
}
