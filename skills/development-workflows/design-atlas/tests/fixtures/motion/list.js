function changeCount(next) {
  const rising = next > Number(count.textContent);
  count.animate([{ transform: 'translateY(8px)' }, { transform: 'none' }], 240);
  setTimeout(() => count.textContent = next, rising ? 450 : 120);
}

let moving;
for (const handle of queue.querySelectorAll('.handle')) {
  const row = handle.parentElement;
  handle.onpointerdown = () => moving = row;
  handle.onpointerenter = () => {
    if (moving && row !== moving) row.before(moving);
  };
  handle.onkeydown = event => {
    if (event.key === 'Escape') moving = null;
  };
  row.querySelector('.delete').onclick = async () => {
    row.remove();
    try {
      await removeJob(row.id);
    } catch (error) {
      statusLine.textContent = error.message;
    }
  };
}
document.onpointerup = () => moving = null;
