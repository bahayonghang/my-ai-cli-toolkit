// Synthetic print jobs in delivery order. Copies can be unknown.
const morning = [
  { id: 'Q-07', title: '练习册', copies: 9 },
  { id: 'Q-08', title: 'Foldout map', copies: 2 },
]
const afternoon = [
  { id: 'PROOF-BINDER-2026-116A', title: '手工装帧课程配套练习册增订版（上册）附彩色插页与折页装订示范', copies: null },
  { id: 'PROOF-BINDER-2026-116B', title: 'Field guide to folding, sewing and trimming the illustrated workshop edition', copies: 0 },
]
const local = [
  { ...afternoon[0], id: 'PROOF-BINDER-20A' },
  { ...afternoon[1], id: 'PROOF-BINDER-20B' },
]
const batches = {
  Morning: morning,
  Supplement: [{ ...morning[0], copies: 10 }, morning[1]],
  Afternoon: afternoon,
  Reprint: [afternoon[1]],
  Evening: [],
  Local: local,
  Rerun: [local[1]],
}

const batch = document.querySelector('#batch')
for (const name of Object.keys(batches)) batch.add(new Option(name, name))

// Hold a local service reply until the operator chooses its outcome.
function readJobs(query) {
  const jobs = batches[batch.value]
  const rows = jobs.filter(job => job.id.includes(query))
  const result = { rows, total: jobs.length }
  if (!document.querySelector('#hold').checked) return Promise.resolve(result)
  return new Promise((resolve, reject) => {
    const pending = document.createElement('div')
    pending.textContent = query || batch.value
    for (const [label, send] of [['Deliver', () => resolve(result)], ['Fail', reject]]) {
      const button = document.createElement('button')
      button.textContent = label
      button.onclick = () => {
        pending.remove()
        send()
      }
      pending.append(' ', button)
    }
    document.querySelector('#pending').append(pending)
  })
}
