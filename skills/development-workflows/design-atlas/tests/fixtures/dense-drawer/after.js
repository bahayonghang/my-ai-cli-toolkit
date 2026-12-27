const dialog = document.createElement('dialog');
dialog.setAttribute('aria-label', '完整文件名');
dialog.innerHTML = '<bdi></bdi><button>关闭</button>';
dialog.querySelector('button').onclick = () => dialog.close();
document.body.append(dialog);

for (const slot of document.querySelectorAll('.name')) {
  const label = slot.querySelector('bdi');
  const value = label.textContent;
  const split = value.lastIndexOf('-') + 1;
  const prefix = document.createElement('span');
  const tail = document.createElement('span');
  prefix.className = 'prefix';
  prefix.textContent = value.slice(0, split);
  tail.className = 'tail';
  tail.textContent = value.slice(split);
  label.replaceChildren(prefix, tail);
  const full = document.createElement('button');
  full.textContent = '全文';
  full.setAttribute('aria-label', '全文 ' + tail.textContent);
  full.onclick = () => {
    dialog.querySelector('bdi').textContent = value;
    dialog.showModal();
  };
  slot.append(full);
  const measure = () => {
    full.hidden = prefix.scrollWidth + tail.scrollWidth <= slot.clientWidth;
  };
  new ResizeObserver(measure).observe(slot);
  document.fonts.addEventListener('loadingdone', measure);
  document.querySelector('#swap').addEventListener('change', () => requestAnimationFrame(measure));
  measure();
}

const track = document.querySelector('.track');
function updateEdges() {
  const clip = track.getBoundingClientRect();
  const text = track.querySelector('code').getBoundingClientRect();
  track.parentElement.classList.toggle('left', text.left < clip.left - 0.5);
  track.parentElement.classList.toggle('right', text.right > clip.right + 0.5);
}
track.addEventListener('scroll', updateEdges);
new ResizeObserver(updateEdges).observe(track);
document.querySelector('#swap').addEventListener('change', () => requestAnimationFrame(updateEdges));
updateEdges();
