import lists from '../data/shandong.json' with { type: 'json' }
import { agencyStats } from './agencyStats.js'
import { rank } from './analysis.js'

export const listSource = (city, year) => lists[year][city]
export const criteria = [
  'bachelor_allowed',
  'graduate_required',
  'men_only',
  'women_only',
  'sex_open',
  'recent_or_named_class',
  'residence_open',
  'experience_open',
  'politics_open',
  'target_open',
]
export const municipal = Object.keys(lists[2027]).filter((c) => c !== '省直')
export const yearsFor = (list) =>
  Object.keys(lists)
    .reverse()
    .filter((y) => (list ? lists[y][list] : y === '2027'))

// A key identifies one original recruitment list. The cross-city comparison
// excludes the provincial file, even when it specifies a city as workplace.
export function breakdown(list = '', year = '2027', criterion = 1) {
  if (!yearsFor(list).includes(String(year)) || !criteria[criterion])
    throw new RangeError('Unavailable Shandong comparison')
  const group = lists[year]
  const rows = list
    ? group[list].workplaces
    : municipal.map((c) => [c, ...group[c].total])
  const stats = agencyStats(
    rows.map(([name, jobs, places, ...counts]) => [
      name,
      jobs,
      places,
      places,
      counts[criterion],
    ]),
  )
  const ranked = rank(
    rows.map(([name, jobs, places, ...counts]) => ({
      name,
      jobs,
      places,
      count: counts[criterion],
      share: counts[criterion] / places,
      concentration: stats.count
        ? counts[criterion] / places / (stats.count / stats.total)
        : null,
    })),
    (r) => -r.share,
  )
  return { ...stats, ranked, source: list ? group[list] : null }
}
export function shandongCsv(list, year) {
  const out = [
    [
      'year',
      'recruitment_list',
      'level',
      'workplace',
      'positions',
      'initial_places',
      ...criteria,
      'announcement',
      'workbook',
      'mirror',
    ],
  ]
  for (const [y, group] of Object.entries(lists)) {
    if (year && String(year) !== y) continue
    for (const [c, s] of Object.entries(group)) {
      if (list != null && (list ? list !== c : c === '省直')) continue
      const add = (level, place, values) =>
        out.push([y, c, level, place, ...values, s.page, s.url, s.copy])
      if (!list) add(c === '省直' ? 'provincial' : 'municipal', '', s.total)
      if (list !== '')
        for (const [place, ...values] of s.workplaces)
          add('workplace', place, values)
    }
  }
  return out
}
export function shandongIndices() {
  const out = [
    [
      'year',
      'level',
      'list',
      'criterion',
      'groups',
      'positions',
      'initial_places',
      'matching',
      'share',
      'weighted_gini',
      'D',
    ],
  ]
  for (const c of ['', ...municipal, '省直'])
    for (const year of yearsFor(c))
      criteria.forEach((k, i) => {
        const s = breakdown(c, year, i)
        out.push([
          year,
          c ? 'workplace' : 'municipal',
          c,
          k,
          s.matched,
          s.listings,
          s.total,
          s.count,
          s.count / s.total,
          s.gini,
          s.d,
        ])
      })
  return out
}
