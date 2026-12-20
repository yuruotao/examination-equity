import pku from '../data/pku-plans.json' with { type: 'json' }
import { agencyStats } from './agencyStats.js'
import { rank } from './analysis.js'
export const planYears = Object.keys(pku).reverse()
export const directoryUrl = (y) =>
  'https://admission.pku.edu.cn/zsxx/sszs/zyml/' + y + '/yx/zsml_ss_yx.html'
function departmentUrl(year, id) {
  return new URL(
    'zsml_ss_yx_' + id.padStart(5, '0') + '.pdf',
    directoryUrl(year),
  ).href
}
export function planned(year, mode = 'all', fixed = false, dept = '') {
  if (!pku[year] || !['all', 'full', 'part'].includes(mode))
    throw new RangeError('Unknown PKU year or mode')
  const rows = []
  for (const [id, [name, status, items]] of Object.entries(pku[year])) {
    if (dept && dept !== id) continue
    if (fixed && !planYears.every((y) => pku[y][id]?.[0] === name)) continue
    const url = departmentUrl(year, id)
    const programmes = items
      .map(([code, full, part, ftm, ptm]) => {
        const base =
          mode === 'full' ? full : mode === 'part' ? part : full + part
        const count = mode === 'full' ? ftm : mode === 'part' ? ptm : ftm + ptm
        return {
          id: code,
          name: code,
          base,
          count,
          url,
          share: base ? count / base : null,
        }
      })
      .filter((r) => r.base > 0)
    if (!programmes.length) continue
    if (dept) rows.push(...programmes)
    else {
      const base = programmes.reduce((a, r) => a + r.base, 0)
      const count = programmes.reduce((a, r) => a + r.count, 0)
      rows.push({ id, name, status, url, base, count, share: count / base })
    }
  }
  const stats = agencyStats(
    rows.map(({ id, base, count }) => [id, 1, base, base, count]),
  )
  return { ...stats, rows: rank(rows, (r) => -r.share) }
}
export function pkuCsv(years = planYears) {
  const rows = [
    [
      'year',
      'dept_code',
      'department',
      'programme_code',
      'full_time_places',
      'part_time_places',
      'full_time_recommendations',
      'part_time_recommendations',
      'validation',
      'url',
    ],
  ]
  for (const year of years)
    for (const [id, [name, status, items]] of Object.entries(pku[year])) {
      for (const r of items)
        rows.push([year, id, name, ...r, status, departmentUrl(year, id)])
    }
  return rows
}
export function pkuIndices() {
  const rows = [
    [
      'year',
      'mode',
      'same_department_roster',
      'departments',
      'initial_plan',
      'planned_recommendations',
      'share',
      'weighted_gini',
      'D',
      'url',
    ],
  ]
  for (const year of planYears)
    for (const mode of ['all', 'full', 'part'])
      for (const fixed of [false, true]) {
        const s = planned(year, mode, fixed)
        rows.push([
          year,
          mode,
          fixed,
          s.matched,
          s.total,
          s.count,
          s.total ? s.count / s.total : null,
          s.gini,
          s.d,
          directoryUrl(year),
        ])
      }
  return rows
}
