import { assess, availableYears, baseLink, release } from './allocations.js'
import { geography, cyclesFor, jobSource, censusSource } from './research.js'
import { sources } from './analysis.js'

export function latest(exam) {
  if (exam === 'college') {
    for (const year of availableYears('plans').reverse()) {
      const s = assess({
        year,
        kind: 'plans',
        tier: '985',
        benchmark: 'seniors',
        excludeSimulation: true,
      })
      if (s.rows.length > 1 && s.gini != null) return { ...s, exam, year }
    }
  } else {
    for (const year of cyclesFor(exam)) {
      const s = geography({ exam, year })
      if (s.rows.length > 1 && s.gini != null) return { ...s, exam, year }
    }
  }
  throw new Error('Missing comparable provincial series for ' + exam)
}
export function sourcePair({ exam, year }, key) {
  if (exam === 'college')
    return [release(year, key, 'plans').urls[0], baseLink(year, 'seniors')]
  if (exam === 'civil') return [jobSource, censusSource]
  return [sources.regional[year].pg, sources.regional[year].ug]
}
