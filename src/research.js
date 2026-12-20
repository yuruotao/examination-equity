import { shandongCsv, shandongIndices } from './shandong.js'
import civil from '../data/civil-service.json' with { type: 'json' }
import { localCsv } from './expanded.js'
import extension from '../data/graduate-extension.json' with { type: 'json' }
import verified from '../data/verified-graduate.json' with { type: 'json' }
import original from '../data/graduate-programmes.json' with { type: 'json' }
import { data, sources } from './analysis.js'
import { distribution } from './opportunity.js'

import quality from '../data/quality-graduate.json' with { type: 'json' }
import intake from '../data/school-intake.json' with { type: 'json' }
import earlier from '../data/graduate-history.json' with { type: 'json' }
import additions from '../data/university-archive.json' with { type: 'json' }
import { majorCsv } from './majorScores.js'
const graduate = {
  ...original,
  ...extension,
  ...verified,
  ...quality,
  ...intake,
}
for (const batch of [additions, earlier])
  for (const [school, years] of Object.entries(batch)) {
    if (Object.keys(years).some((y) => graduate[school]?.[y]))
      throw new Error('Conflicting graduate report ' + school)
    graduate[school] = { ...graduate[school], ...years }
  }
export { civil, graduate }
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

export const programmeFields = [
  'code',
  'programme',
  'description',
  'demand',
  'admissions',
  'recommended',
  'exam',
  'firstChoice',
  'transfer',
  'aboveLine',
  'retestLine',
  'partTimeApplications',
  'plan',
]
export const schoolsPG = {
  xjnu: '新疆师范大学',
  njnu: '南京师范大学',
  uir: '国际关系学院',
  hainnu: '海南师范大学',
  ncepu: '华北电力大学（保定）',
  ecnu: '华东师范大学',
  dhu: '东华大学',
  ujs: '江苏大学',
  ymu: '云南民族大学',
  scnu: '华南师范大学',
  hznu: '杭州师范大学',
  dgut: '东莞理工学院',
  dlut: '大连理工大学',
  fjnu: '福建师范大学',
  cueb: '首都经济贸易大学',
  njupt: '南京邮电大学',
  tongji: '同济大学',
  hdu: '杭州电子科技大学',
  seu: '东南大学',
  usst: '上海理工大学',
  nw: '西北师范大学',
  ...Object.fromEntries(
    Object.entries({ ...intake, ...additions, ...earlier }).map(
      ([key, reports]) => [key, Object.values(reports)[0].name],
    ),
  ),
}
export function programmeMeasures(school, year) {
  const { scope, measures } = graduate[school][year]
  if (measures) return measures
  if (scope === 'baoding') return ['planFill']
  if (scope === 'namedExam') return ['exam', 'recommended']
  if (scope === 'eligibleFirst' || school === 'ecnu') return ['firstChoice']
  if (scope.startsWith('mode')) return ['partTime']
  if (school === 'dhu' && +year === 2025) return ['admissions', 'recommended']
  if (scope === 'confirmed') return ['exam', 'transfer']
  if (scope === 'examIntake') return ['exam']
  if (scope === 'examRoutes')
    return school === 'fjnu' ? ['exam', 'recommended', 'transfer'] : ['exam']
  if (school === 'njupt') return ['admissions', 'recommended']
  if (scope === 'first')
    return ['firstChoice', 'aboveLine', 'recommended', 'transfer', 'exam']
  if (school === 'seu') return ['recommended', 'exam']
  if (scope === 'examOnly') return ['exam']
  if (school === 'nw') return ['exam']
  return ['admissions']
}
export function programmeStats(
  school,
  year,
  metric = 'recommended',
  minimum = 0,
) {
  const report = graduate[school][year]
  if (
    metric === 'firstChoice' &&
    !programmeMeasures(school, year).includes(metric)
  )
    throw new RangeError('First-choice populations cannot be matched')
  const [numerator, denominator] = {
    size: [4, null],
    demandSize: [3, null],
    examSize: [6, null],
    partTime: [11, 3],
    planFill: [4, 12],
    recommended: [5, 4],
    firstChoice: [7, 3],
    exam: [6, 3],
    transfer: [8, 4],
    admissions: [4, 3],
    aboveLine: [9, 3],
  }[metric]
  // Pool repeated codes (departments, modes or directions) only inside a school-year.
  // A missing cell invalidates the pooled cell, even when sibling rows are known.
  const groups = new Map()
  for (const r of report.rows) {
    if (!groups.has(r[0])) groups.set(r[0], [])
    groups.get(r[0]).push(r)
  }
  const records = [...groups].map(([key, parts]) => {
    const add = (i) =>
      parts.some((p) => p[i] == null) ? null : sum(parts, (p) => p[i])
    return {
      key,
      name: [...new Set(parts.map((r) => r[1]))].join(' / '),
      parts,
      // Size concentration has one equal unit per distinct programme, even with several rows.
      base: denominator === null ? 1 : add(denominator),
      count: add(numerator),
      admitted: add(4),
      demand: add(3),
    }
  })
  const valid = records.filter(
    (r) =>
      (denominator === null || r.base >= minimum) &&
      r.base > 0 &&
      r.count != null,
  )
  return {
    ...compare(valid),
    records,
    report,
    admissions:
      report.scope.startsWith('mode') ||
      ['demandOnly', 'eligibleOnly'].includes(report.scope)
        ? null
        : sum(
            report.rows,
            (r) =>
              r[
                school === 'ecnu'
                  ? 7
                  : [
                        'examRoutes',
                        'examIntake',
                        'namedExamOnly',
                        'examSize',
                      ].includes(report.scope)
                    ? 6
                    : 4
              ] ?? 0,
          ),
    partTime: report.scope.startsWith('mode')
      ? sum(report.rows, (r) => r[11])
      : null,
    demand: report.rows.every((r) => r[3] == null)
      ? null
      : sum(report.rows, (r) => r[3] || 0),
    missing: report.rows.filter((r) => r[3] == null).length,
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
export function programmesCsv(schools = Object.keys(graduate), years) {
  return [
    ['university', 'year', 'scope', ...programmeFields, 'source'],
    ...schools.flatMap((k) =>
      (years || Object.keys(graduate[k])).flatMap((y) => {
        const r = graduate[k][y]
        return r.rows.map((row) => [
          schoolsPG[k],
          y,
          r.scope,
          ...programmeFields.map((_, i) =>
            i === 0 &&
            [
              'named',
              'namedExam',
              'namedExamOnly',
              'fullTimeNamed',
              'intakeNamed',
              'homeCohort',
              'baoding',
            ].includes(r.scope)
              ? null
              : (row[i] ?? null),
          ),
          r.extraUrls?.[row[2]] || r.url,
        ])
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
import { pkuCsv, pkuIndices } from './pku.js'
export const researchDownloads = {
  'graduate-pku-plans': () => pkuCsv(),
  'graduate-pku-indices': pkuIndices,
  'civil-shandong': () => shandongCsv(),
  'civil-shandong-indices': shandongIndices,
  'civil-local': () => localCsv(),
  'civil-provinces': () => areaCsv('civil'),
  'civil-cities': () => areaCsv('civil', 'city'),
  'civil-districts': fineCsv,
  'graduate-regions': () => areaCsv('graduate'),
  'graduate-major-scores': majorCsv,
  'graduate-programmes': () => programmesCsv(),
}
