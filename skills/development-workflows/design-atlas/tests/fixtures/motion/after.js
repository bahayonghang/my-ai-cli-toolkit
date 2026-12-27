const reduced = matchMedia('(prefers-reduced-motion: reduce)');

function settleCount() {
  for (const effect of count.getAnimations?.() || []) effect.cancel();
}

function changeCount(next) {
  const delta = next - Number(count.textContent);
  settleCount();
  count.textContent = next;
  if (delta && !reduced.matches && !document.hidden && count.animate && count.getAnimations) {
    count.animate([
      { transform: `translateY(${Math.sign(delta) * 5}px)` },
      { transform: 'none' }
    ], { duration: 240, easing: 'ease-out' });
  }
}

let drag;

function lift(handle, pointerId) {
  const source = handle.parentElement;
  const rows = Array.from(queue.children);
  drag = { handle, source, pointerId, slot: rows.indexOf(source),
           others: rows.filter(row => row !== source) };
  handle.focus();
  statusLine.textContent = 'Picked up ' + handle.textContent;
}

function preview(slot) {
  const { others } = drag;
  for (const row of others) delete row.dataset.edge;
  drag.slot = slot;
  if (slot === null) {
    statusLine.textContent = 'Outside queue';
    return;
  }
  if (others.length) {
    const target = others[slot] || others.at(-1);
    target.dataset.edge = others[slot] ? 'before' : 'after';
  }
  statusLine.textContent = 'Position ' + (slot + 1);
}

function finish(drop) {
  if (!drag) return;
  const { source, others, slot, handle, pointerId } = drag;
  drag = null;
  if (pointerId != null && handle.hasPointerCapture(pointerId)) {
    handle.releasePointerCapture(pointerId);
  }
  for (const row of others) delete row.dataset.edge;
  if (drop && slot !== null) {
    queue.insertBefore(source, others[slot] || null);
    statusLine.textContent = 'Placed at ' + (slot + 1);
  } else {
    statusLine.textContent = 'Move cancelled';
  }
  handle.focus();
}

for (const handle of queue.querySelectorAll('.handle')) {
  handle.onpointerdown = event => {
    if (drag || event.button !== 0 || !event.isPrimary) return;
    lift(handle, event.pointerId);
    handle.setPointerCapture(event.pointerId);
  };
  handle.onpointermove = event => {
    if (event.pointerId !== drag?.pointerId) return;
    const { clientX: x, clientY: y } = event;
    if (!queue.contains(document.elementFromPoint(x, y))) return preview(null);
    const slot = drag.others.filter(row => {
      const box = row.getBoundingClientRect();
      return y > box.top + box.height / 2;
    }).length;
    preview(slot);
  };
  handle.onpointerup = event => {
    if (event.pointerId === drag?.pointerId) finish(true);
  };
  handle.onpointercancel = handle.onlostpointercapture = event => {
    if (event.pointerId === drag?.pointerId) finish(false);
  };
  handle.onkeydown = event => {
    if (!drag && event.key === ' ') {
      event.preventDefault();
      lift(handle);
    } else if (drag?.handle === handle && drag.pointerId == null) {
      if (event.key === 'Enter') {
        event.preventDefault();
        finish(true);
      } else if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
        event.preventDefault();
        const slot = drag.slot + (event.key === 'ArrowDown' ? 1 : -1);
        preview(Math.min(drag.others.length, Math.max(0, slot)));
      } else if (event.key === 'Tab') {
        finish(false);
      }
    }
  };
}

document.addEventListener('keydown', event => {
  if (event.key === 'Escape') finish(false);
});
document.addEventListener('visibilitychange', () => {
  if (document.hidden) {
    settleCount();
    finish(false);
  }
});
reduced.addEventListener('change', settleCount);

for (const button of queue.querySelectorAll('.delete')) {
  button.onclick = async () => {
    if (button.ariaDisabled === 'true') return;
    const row = button.parentElement;
    button.ariaDisabled = 'true';
    statusLine.textContent = 'Deleting ' + row.id;
    try {
      await removeJob(row.id);
      const neighbour = row.nextElementSibling || row.previousElementSibling;
      if (row.contains(document.activeElement)) {
        (neighbour?.querySelector('.handle') || sheets).focus();
      }
      row.remove();
      statusLine.textContent = 'Deleted ' + row.id;
    } catch (error) {
      statusLine.textContent = error.message;
      button.removeAttribute('aria-disabled');
    }
  };
}
