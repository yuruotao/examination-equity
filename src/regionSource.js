import baseLocal from '../data/local-exams.json' with { type: 'json' }
import cutoffs from '../data/cutoffs.json' with { type: 'json' }

import regional from '../data/regional-lists.json' with { type: 'json' }
import earlier from '../data/jobs-history.json' with { type: 'json' }
const local = { ...baseLocal, ...regional }
for (const [p, years] of Object.entries(earlier)) {
  if (Object.keys(years).some((y) => local[p]?.[y]))
    throw new Error('Conflicting position schedule ' + p)
  local[p] = { ...local[p], ...years }
}
export { local, cutoffs }
export async function loadProvince() {}
export async function loadCutoffs() {}
