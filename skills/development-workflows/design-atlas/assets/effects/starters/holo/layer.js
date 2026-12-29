"use strict";

// Only the print tilts. The foil catches the light a little later.
function makeLayer(host, schedule, signal) {
  const tiltDegrees = 6;
  const foilStrength = 0.68;
  const plate = host.querySelector(".plate");
  const image = plate.querySelector("img");
  const foil = plate.querySelector(".foil");
  let x, y, tx, ty, lightX, lightY;

  function point(event) {
    if (host.mode !== "live" || event.pointerType === "touch") return;
    host.stats.inputs++;
    if (event.type === "pointerleave" || event.type === "pointercancel") {
      tx = ty = 0;
    } else {
      const box = plate.getBoundingClientRect();
      // Reach full tilt inside the outer 2% without touching an adjacent control.
      const axis = f => Math.max(-1, Math.min(1, (f * 2 - 1) / .96));
      tx = axis((event.clientX - box.left) / box.width);
      ty = axis((event.clientY - box.top) / box.height);
    }
    schedule();
  }
  for (const name of ["pointerenter", "pointermove", "pointerleave", "pointercancel"]) {
    plate.addEventListener(name, point, { signal });
  }
  function reset() {
    x = y = tx = ty = lightX = lightY = 0;
    image.style.removeProperty("transform");
    foil.hidden = true;
  }
  return {
    reset,
    start: reset,
    draw(dt, solid) {
      const ease = (from, to, ms) => Math.abs(from - to) < .003
        ? to : to + (from - to) * Math.exp(-dt / ms);
      x = ease(x, tx, 48);
      y = ease(y, ty, 48);
      lightX = ease(lightX, tx, 78);
      lightY = ease(lightY, ty, 78);
      image.style.transform = x || y
        ? `perspective(900px) rotateY(${x * tiltDegrees}deg) rotateX(${-y * tiltDegrees}deg)`
        : "none";
      const strength = Math.max(Math.abs(lightX), Math.abs(lightY));
      foil.hidden = solid || strength === 0;
      foil.style.opacity = strength * foilStrength;
      foil.style.transform = `translate(${lightX * 16}%, ${lightY * 16}%)`;
      host.stats.draws++;
      return x !== tx || y !== ty || lightX !== tx || lightY !== ty;
    },
  };
}
