function showQueue(tab) {
  result.setAttribute('aria-labelledby', tab.id)
  result.textContent = tab.textContent + ' · ' + tab.dataset.state
}

function showManifest(open) {
  manifest.setAttribute('aria-expanded', open)
  drawer.inert = !open
  if (open) {
    byId('detail').textContent = current.textContent + ' manifest'
    dismiss.focus({preventScroll: true})
  } else {
    manifest.focus()
  }
}
