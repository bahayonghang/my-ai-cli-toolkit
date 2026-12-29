if (!brief) {
  history.scrollRestoration = 'manual';
  const chapters = [...reader.querySelectorAll('section')];
  const links = [...outline.querySelectorAll('a')];
  const preference = 'shore.outline';
  let expanded = sessionStorage.getItem(preference) !== 'hide';
  // This sample needs a 500 px reading column beside its 244 px outline.
  const canDock = () => {
    const css = getComputedStyle(document.body);
    const insets = parseFloat(css.paddingLeft) + parseFloat(css.paddingRight);
    return document.body.clientWidth - insets - rail.offsetWidth >= 244 + 500;
  };

  function layout() {
    if (canDock() && drawer.open) drawer.close();
    if (!drawer.open && outline.parentElement === drawer) article.before(outline);
    const visible = drawer.open || (canDock() && expanded);
    if (!visible && outline.contains(document.activeElement)) toggle.focus();
    outline.hidden = !visible;
    toggle.setAttribute('aria-expanded', String(visible));
  }

  toggle.onclick = () => {
    if (canDock()) {
      expanded = !expanded;
      sessionStorage.setItem(preference, expanded ? 'show' : 'hide');
    } else {
      drawer.append(outline);
      drawer.showModal();
    }
    layout();
    remember();
  };
  drawer.querySelector('button').onclick = () => drawer.close();
  drawer.onclose = () => {
    layout();
    if (!reader.contains(document.activeElement)) toggle.focus();
    remember();
  };

  function remember() {
    const top = reader.getBoundingClientRect().top;
    const index = Math.max(0, chapters.findLastIndex(section => section.getBoundingClientRect().top <= top + 1));
    const chapter = chapters[index];
    const current = links[index];
    if (!current.hasAttribute('aria-current')) {
      outline.querySelector('[aria-current]')?.removeAttribute('aria-current');
      current.setAttribute('aria-current', 'location');
    }
    if (!outline.hidden) current.scrollIntoView({ block: 'nearest' });
    history.replaceState({
      chapter: chapter.id,
      offset: top - chapter.getBoundingClientRect().top,
      focus: drawer.open ? toggle.id : document.activeElement.id,
    }, '');
  }

  function restore(moveFocus = true) {
    const state = history.state;
    const chapter = document.getElementById(state?.chapter || location.hash.slice(1));
    layout();
    if (chapter) {
      chapter.scrollIntoView({ block: 'start' });
      reader.scrollTop += state?.offset || 0;
      if (moveFocus) {
        const target = state ? document.getElementById(state.focus) : chapter;
        target?.focus({ preventScroll: true });
      }
    }
    remember();
  }

  for (const link of links) {
    link.onclick = event => {
      event.preventDefault();
      if (drawer.open) drawer.close();
      history.pushState(null, '', link.hash);
      restore();
    };
  }
  reader.addEventListener('scroll', remember);
  addEventListener('resize', () => restore(false));
  addEventListener('popstate', () => restore());
  restore();
}
