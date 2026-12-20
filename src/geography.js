import civil from '../data/civil-service.json' with { type: 'json' }
import { data, sources } from './analysis.js'
import { distribution } from './opportunity.js'
export { civil }
export const jobMetrics = [
  'listings',
  'hires',
  'bachelorAllowed',
  'graduateOnly',
  'noExperience',
  'openPolitics',
  'openService',
  'countyLevel',
  'fourConditions',
]
export const pgMetrics = [
  'masterNew',
  'doctorNew',
  'pgNew',
  'pgNewF',
  'masterGrads',
  'doctorGrads',
  'master',
  'doctor',
]
export const provinces = Object.keys(civil.people)
export const cities = Object.keys(civil.cities)
export const cyclesFor = (exam) =>
  Object.keys(exam === 'civil' ? civil.years : data.regional).reverse()
const sum = (rows, fn) => rows.reduce((s, r) => s + fn(r), 0)
const empty = jobMetrics.map(() => 0)
export function jobValues(year, key) {
  return Object.fromEntries(
    jobMetrics.map((m, i) => [m, (civil.years[year].geo[key] || empty)[i]]),
  )
}
export function districtRows(year, city) {
  return Object.entries(civil.years[year].fine)
    .filter(([code]) => civil.districts[code][0] === city)
    .map(([code, count]) => ({ code, name: civil.districts[code][1], count }))
    .sort((a, b) => b.count - a.count)
}
export function compare(records) {
  const matched = records.filter(
    (r) => r.base > 0 && Number.isSafeInteger(r.count),
  )
  if (!matched.length || !matched.some((r) => r.count))
    return {
      rows: [],
      gini: null,
      d: null,
      seats: 0,
      population: sum(matched, (r) => r.base),
    }
  const stats = distribution(matched)
  if (matched.length === 1) stats.d = stats.gini = null
  return stats
}

// Use exactly the same matched city universe in both parts. T is additive
// across groups, unlike Gini. Zero intake has the continuous limit 0 log 0 = 0.
export function cityTheil(rows) {
  if (rows.length < 2) return null
  const groups = new Map()
  const term = (share, weight) =>
    share === 0 ? 0 : share * Math.log(share / weight)
  let total = 0
  for (const { key, share, weight } of rows) {
    const province = civil.cities[key][0]
    const group = groups.get(province) || { share: 0, weight: 0 }
    group.share += share
    group.weight += weight
    groups.set(province, group)
    total += term(share, weight)
  }
  if (total < 1e-12) return null
  const between = sum([...groups.values()], (g) => term(g.share, g.weight))
  return {
    total,
    between,
    within: total - between,
    fraction: 1 - between / total,
  }
}

// Geographic analysis always compares like units. Unlocated hires remain in the
// provincial total, and are never distributed down to cities by population.
export function geography({
  exam,
  year,
  level = 'province',
  province,
  measure,
  base,
  positive = false,
}) {
  const jobs = exam === 'civil',
    local = jobs && level !== 'province'
  const keys = local
    ? cities.filter(
        (k) => level === 'cities' || civil.cities[k][0] === province,
      )
    : provinces
  const areas = level === 'within' && jobs ? [province] : provinces
  measure ||= jobs ? 'hires' : 'masterNew'
  base ||= jobs ? 'people' : 'bachelorGrads'
  const get = (k) => (jobs ? jobValues(year, k) : data.regional[year][k])
  const population = (k) => (local ? civil.cities[k][2] : civil.people[k])
  const records = keys.map((key) => {
    const v = get(key)
    return {
      key,
      base: base === 'people' ? population(key) : v[base],
      count: v[measure],
      v,
      people: population(key),
    }
  })
  const valid = records.filter(
    (r) => r.people && (!local || !positive || r.v.hires > 0),
  )
  const stats = compare(valid)
  return {
    ...stats,
    split: level === 'cities' ? cityTheil(stats.rows) : null,
    records,
    measure,
    base,
    year,
    level,
    census: sum(valid, (r) => r.people),
    reference: sum(areas, (k) => civil.people[k]),
    assigned: jobs ? sum(valid, (r) => r.v.hires) : null,
    hires: jobs ? sum(areas, (k) => get(k).hires) : null,
    published: sum(areas, (k) => get(k)[measure]),
    summaries: records.filter((r) => r.people).length,
    noListing: local ? records.filter((r) => r.people && !r.v.hires).length : 0,
  }
}

export const jobSource =
  'https://github.com/xhowu/guokao-jobs-map/tree/b5508f4a40b84aa2a7a5473e8ed699b6ea83af16/data'
export const censusSource =
  'https://github.com/leiii/census/tree/0ba0f1efae092f4aa6569ef38e53b3bb4d2f0087'
export const nbs =
  'https://www.stats.gov.cn/sj/zxfb/202302/t20230203_1901083.html'
export const official =
  'https://www.xjhc.gov.cn/xjhc/c116834/202410/a29382e11a674da3be3353af65f9fcc5.shtml'
export function areaCsv(exam, level = 'province', years = cyclesFor(exam)) {
  const jobs = exam === 'civil'
  const fields = jobs
    ? jobMetrics
    : [...pgMetrics, 'bachelorGrads', 'postgrad', 'postgradF']
  const csv = [
    [
      'year',
      'level',
      'province',
      'city_code',
      'city',
      'residents_2020',
      ...fields,
      'source',
      'population_source',
    ],
  ]
  for (const year of years) {
    for (const key of level === 'province' ? provinces : cities) {
      const [p, name, pop] = civil.cities[key] || [key, null, civil.people[key]]
      const values = jobs ? jobValues(year, key) : data.regional[year][key]
      csv.push([
        year,
        level,
        p,
        name ? key : null,
        name,
        pop,
        ...fields.map((m) => values[m]),
        jobs ? jobSource : sources.regional[year].pg,
        name ? censusSource : nbs,
      ])
    }
  }
  return csv
}
export function fineCsv() {
  return [
    [
      'year',
      'province',
      'city_code',
      'city',
      'district_code',
      'district',
      'explicit_hires',
      'city_hires',
      'source',
    ],
    ...Object.entries(civil.years).flatMap(([year, d]) =>
      Object.entries(d.fine).map(([code, n]) => {
        const [key, name] = civil.districts[code],
          [p, city] = civil.cities[key]
        return [year, p, key, city, code, name, n, d.geo[key][1], jobSource]
      }),
    ),
  ]
}
export function equityCsv(results) {
  return [
    [
      'cycle',
      'scope',
      'numerator',
      'denominator',
      'area',
      'count',
      'base',
      'count_share',
      'base_share',
      'index',
      'proportional_count',
      'difference',
      'contribution_D',
      'weighted_gini',
      'D',
      'city_code',
      'theil_T',
      'theil_between',
      'theil_within',
    ],
    ...results.flatMap((r) =>
      r.rows.map((v) => [
        r.year,
        r.level,
        r.measure,
        r.base,
        civil.cities[v.key]?.[1] || v.key,
        v.count,
        v.base,
        v.share,
        v.weight,
        v.ratio,
        v.expected,
        v.gap,
        v.contribution,
        r.gini,
        r.d,
        civil.cities[v.key] ? v.key : null,
        r.split?.total,
        r.split?.between,
        r.split?.within,
      ]),
    ),
  ]
}
