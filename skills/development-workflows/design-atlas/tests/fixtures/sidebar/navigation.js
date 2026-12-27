if (!brief) {
  let expanded = true;
  function layout() {
    if (innerWidth < 800) expanded = false;
    outline.hidden = !expanded;
    toggle.setAttribute('aria-expanded', String(expanded));
    rail.style.paddingInlineStart = expanded ? '6px' : '14px';
    reader.scrollTop = 0;
  }
  toggle.onclick = () => {
    if (innerWidth < 800) {
      drawer.append(outline);
      outline.hidden = false;
      drawer.showModal();
    } else {
      expanded = !expanded;
      layout();
    }
  };
  drawer.querySelector('button').onclick = () => drawer.close();
  drawer.onclose = () => {
    article.before(outline);
    toggle.blur();
    layout();
  };
  addEventListener('resize', layout);
  layout();
}
