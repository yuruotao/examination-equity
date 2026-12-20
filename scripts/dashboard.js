// Run the same analyses as the detail views at build time. Deliver only the
// columns used by the homepage, including the source pair for each CSV row.
import { exams } from '../src/analysis.js'
import { latest, sourcePair } from '../src/latest.js'
import { availableYears, initialSettings, origin } from '../src/allocations.js'
import { links } from '../src/opportunity.js'
import { cycles, papers } from '../src/scores.js'

export function dashboard() {
  return {
    series: exams.map((exam) => {
      const result = latest(exam)
      const { year, gini, d } = result
      const rows = result.rows.map(
        ({ key, count, base, share, weight, ratio }) => ({
          key,
          count,
          base,
          share,
          weight,
          ratio,
          sources: sourcePair(result, key),
        }),
      )
      return { exam, year, gini, d, rows }
    }),
    plans: availableYears('plans'),
    settings: initialSettings(),
    origin,
    intakeLinks: links,
    papers,
    mapYears: cycles,
  }
}
