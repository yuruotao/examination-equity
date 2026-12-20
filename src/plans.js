import earlier from '../data/shaanxi-history.json' with { type: 'json' }
import { archive, graduates, graduateLinks } from './planSource.js'
import { data, names, sources } from './analysis.js'
import { batch, distribution, tiers, total } from './opportunity.js'

const graduateCount = (y, k) =>
  graduates[y]?.[k] ?? data.regional[y]?.[k].highGrads
const graduateUrl = (y) => graduateLinks[y] || sources.regional[y]?.hs
export const benchmarks = (year) =>
  year < '2014'
    ? ['graduates']
    : year === '2025'
      ? ['seniors']
      : ['seniors', 'graduates']
export const cycles = Object.keys(archive.years)
export const regions = Object.keys(names)
export const categories = ['985', '211', 'only211']
export const kinds = ['plans', 'first', 'reported']
export const preferred = '2022'
export const origin =
  'https://www.modelscope.cn/datasets/choucisan/Gaokao-Compass-11M'
export const academy =
  'https://liuxue.ccom.edu.cn/uploads/attached/file/20260113/E113895183690720.pdf#page=8'
const modern = {
  国防科学技术大学: '国防科技大学',
  第二军医大学: '海军军医大学',
  第四军医大学: '空军军医大学',
}
export const roster = archive.schools.map((root, id) => ({
  id,
  root,
  name: modern[root] || root,
  tier: tiers['985'].includes(root) ? '985' : 'only211',
}))
const slugs =
  'beijing tianjin hebei shanxi neimenggu liaoning jilin heilongjiang shanghai jiangsu zhejiang anhui fujian jiangxi shandong henan hubei hunan guangdong guangxi hainan chongqing sichuan guizhou yunnan xizang shaanxi gansu qinghai ningxia xinjiang'.split(
    ' ',
  )
export const bucket = (tier) =>
  roster.filter((s) => tier === '211' || tier === s.tier)
export function release(year, key, kind) {
  const mode = kind === 'reported' ? 'reported' : 'plans'
  const table = archive.years[year]?.[key]?.[mode]
  if (!table) return { status: 'absent', urls: [] }
  const url =
    archive.provider +
    'data/' +
    year +
    '/' +
    slugs[regions.indexOf(key)] +
    '/' +
    (mode === 'plans' ? 'enrollment-plan.csv' : 'school-admission.csv')
  const counts = kind === 'first' ? table.first : table.counts
  const status = table.status === 'ok' && !counts ? 'no-first' : table.status
  return {
    ...table,
    source: table.source || 'compass',
    status,
    counts,
    urls: table.sources || [url],
  }
}
export const availableYears = (kind) =>
  cycles.filter((y) => regions.some((k) => release(y, k, kind).counts))
export const initialSettings = () => ({
  year: preferred,
  kind: 'plans',
  tier: '985',
  school: null,
  benchmark: 'seniors',
  common: false,
  excludeSimulation: false,
  compare: '',
})
export const baseLink = (year, benchmark) =>
  benchmark === 'seniors'
    ? sources.regional[Number(year) - 1]?.hs
    : graduateUrl(year)
export const referenceCount = (year, key, benchmark) =>
  benchmark === 'seniors'
    ? archive.seniors[year][key]
    : graduateCount(year, key)
export function observation(year, region, kind, id) {
  return release(year, region, kind).counts?.[id] ?? null
}
// Where a school is not listed or lacks a usable count, leave the cell missing.
// The stricter comparison uses the intersection across all included regions
// (and both years, when a comparison year has been selected).
export function assess(settings = {}) {
  const options = { ...initialSettings(), ...settings }
  if (
    !settings.benchmark &&
    (options.year < '2014' || (options.compare && options.compare < '2014'))
  )
    options.benchmark = 'graduates'
  const periods = options.compare
    ? [options.year, options.compare]
    : [options.year]
  const [current, prior = null] = summaries(options, periods)
  return { ...current, prior }
}
export function interval(settings, start, end) {
  if (!cycles.includes(start) || !cycles.includes(end) || start >= end)
    throw new RangeError('Choose at least two years')
  const periods = cycles.filter((y) => start <= y && y <= end)
  return summaries(
    {
      ...initialSettings(),
      benchmark: benchmarks(start)[0],
      ...settings,
      common: true,
    },
    periods,
  )
}
function summaries(options, periods) {
  const { kind, tier, school, benchmark, common, excludeSimulation } = options
  const chosen = bucket(tier).filter((s) => school == null || s.id === school)
  if (
    !chosen.length ||
    !kinds.includes(kind) ||
    !['seniors', 'graduates'].includes(benchmark) ||
    periods.some(
      (y) => !cycles.includes(y) || !benchmarks(y).includes(benchmark),
    ) ||
    new Set(periods).size !== periods.length
  )
    throw new RangeError('Invalid allocation selection')
  const candidates = regions
    .filter(
      (key) =>
        !excludeSimulation || !periods.some((y) => isSimulation(key, y, kind)),
    )
    .map((key) => ({
      key,
      tables: periods.map((y) => release(y, key, kind)),
    }))
  const strict = common || periods.length > 1
  const included = candidates.filter(({ tables }) =>
    tables.every(
      (t) =>
        t.counts &&
        chosen.some(
          (s) =>
            t.counts[s.id] > 0 && (!strict || !t.incomplete.includes(s.id)),
        ),
    ),
  )
  const basket = included.length
    ? chosen.filter((s) =>
        strict
          ? included.every(({ tables }) =>
              tables.every(
                (t) => t.counts[s.id] > 0 && !t.incomplete.includes(s.id),
              ),
            )
          : included.some(({ tables }) => tables[0].counts[s.id] > 0),
      )
    : []
  function stats(y, i) {
    const records = basket.length
      ? included.map(({ key, tables }) => {
          const observed = basket.filter((s) => tables[i].counts[s.id] > 0)
          return {
            key,
            base: referenceCount(y, key, benchmark),
            count: total(observed.map((s) => tables[i].counts[s.id])),
            observed: observed.length,
            incomplete: observed.some((s) =>
              tables[i].incomplete.includes(s.id),
            ),
            source: tables[i].source,
          }
        })
      : []
    const summary =
      records.length > 1
        ? distribution(records)
        : {
            rows: [],
            gini: null,
            d: null,
            mean: null,
            seats: total(records.map((r) => r.count)),
            population: total(records.map((r) => r.base)),
          }
    const rows = records.map((r, index) => ({
      ...r,
      rate: (10000 * r.count) / r.base,
      ...summary.rows[index],
    }))
    return {
      ...summary,
      rows,
      byKey: Object.fromEntries(rows.map((r) => [r.key, r])),
      year: y,
      kind,
      tier,
      school,
      benchmark,
      strict,
      periods,
      excludeSimulation,
      basket,
      chosen,
    }
  }
  return periods.map(stats)
}
export const isSimulation = (key, year, kind) =>
  key === '陕西' && kind !== 'reported' && year >= '2018' && year <= '2023'
export function series(settings, key) {
  return cycles.map((year) => {
    const counts =
      settings.excludeSimulation && isSimulation(key, year, settings.kind)
        ? null
        : release(year, key, settings.kind).counts
    const list = bucket(settings.tier).filter(
      (s) =>
        (settings.school == null || s.id === settings.school) &&
        counts?.[s.id] > 0,
    )
    const count = list.length ? total(list.map((s) => counts[s.id])) : null
    const base = !benchmarks(year).includes(settings.benchmark)
      ? null
      : referenceCount(year, key, settings.benchmark)
    return {
      year,
      count,
      n: list.length,
      rate: count && base ? (count / base) * 10000 : null,
    }
  })
}

export function indicators(runs) {
  const out = [
    [
      'year',
      'kind',
      'tier',
      'school',
      'benchmark',
      'matched',
      'compared_year',
      'region',
      'reporting_schools',
      'count',
      'population',
      'per_10000',
      'relative_to_parity',
      'proportional',
      'difference',
      'D_contribution',
      'D',
      'weighted_gini',
      'included_regions',
      'source',
      'population_source',
      'incomplete_programmes',
      'simulation',
      'exclude_simulation',
      'matched_years',
      'included_schools',
    ],
  ]
  for (const run of runs) {
    for (const part of [run, run.prior].filter(Boolean)) {
      for (const r of part.rows)
        out.push([
          part.year,
          part.kind,
          part.tier,
          part.school == null ? '' : roster[part.school].name,
          part.benchmark,
          part.strict,
          run.prior ? (part === run ? run.prior.year : run.year) : '',
          r.key,
          r.observed,
          r.count,
          r.base,
          r.rate,
          r.ratio,
          r.expected,
          r.gap,
          r.contribution,
          part.d,
          part.gini,
          part.rows.length,
          r.source,
          baseLink(part.year, part.benchmark),
          r.incomplete,
          isSimulation(r.key, part.year, part.kind),
          part.excludeSimulation,
          part.strict ? part.periods.join('|') : '',
          part.strict ? part.basket.map((s) => s.name).join('|') : '',
        ])
    }
  }
  return out
}
export function schoolRecords(
  keys = regions,
  schools = roster,
  years = cycles,
) {
  const out = [
    [
      'year',
      'province',
      'ministry_name',
      'name',
      'designation_exclusive',
      'plan',
      'first_batch_plan_subset',
      'reported_admit_count',
      'plan_source',
      'reported_source',
      'plan_partial',
      'reported_partial',
      'withheld_after_check',
    ],
  ]
  for (const y of years)
    for (const k of keys) {
      const a = release(y, k, 'plans'),
        b = release(y, k, 'reported')
      for (const { id, name, root, tier } of schools) {
        out.push([
          y,
          k,
          root,
          name,
          tier,
          a.counts?.[id],
          a.first?.[id],
          b.counts?.[id],
          a.counts ? a.source : '',
          b.counts ? b.source : '',
          a.incomplete?.includes(id),
          b.incomplete?.includes(id),
          b.withheld?.includes(id) || false,
        ])
      }
    }
  return out
}
export function coverage() {
  const rows = [
    [
      'year',
      'province',
      'measure',
      'status',
      'schools',
      'source',
      'url',
      'additional_url',
      'exact_rows_removed',
      'possible_shorthand_pairs',
      'grade_3_previous_year',
      'grade_3_source',
      'same_year_graduates',
      'graduates_source',
    ],
  ]
  for (const y of cycles)
    for (const key of regions)
      for (const kind of kinds) {
        const t = release(y, key, kind)
        rows.push([
          y,
          key,
          kind,
          t.status,
          t.counts?.filter(Boolean).length,
          t.source,
          t.urls[0],
          t.urls.slice(1).join('|'),
          t.exactRepeats,
          t.overlap,
          archive.seniors[y]?.[key],
          baseLink(y, 'seniors'),
          graduateCount(y, key),
          graduateUrl(y),
        ])
      }
  return rows
}
export const filingYears = [...Object.keys(earlier), '2024']
export function filings(year) {
  if (year === '2024') return batch
  return earlier[year].map(([track, code, school, plan, filed, id]) => ({
    track,
    code,
    school,
    plan,
    filed,
    tier: id == null ? 'other' : roster[id].tier === '985' ? '985' : '211',
  }))
}
export function filingRows(years = filingYears, subset = null) {
  const out = [
    [
      'year',
      'province',
      'batch',
      'stage',
      'track',
      'code',
      'school',
      'exclusive_tier',
      'plan',
      'forwarded',
      'source',
    ],
  ]
  for (const y of years) {
    const urls = release(y, '陕西', 'plans').urls
    for (const r of subset || filings(y))
      out.push([
        y,
        '陕西',
        '一本',
        y === '2024' ? 'filing' : 'simulation',
        r.track,
        r.code,
        r.school,
        r.tier,
        r.plan,
        r.filed,
        urls[r.track === '文史' ? 0 : 1],
      ])
  }
  return out
}
// Calculate only on demand. Blank cells retain the full roster and missing years.
export function schoolStats(kind, year, item, excludeSimulation = false) {
  const r = assess({
    kind,
    year,
    school: item.id,
    benchmark: benchmarks(year)[0],
    tier: '211',
    excludeSimulation,
  })
  return {
    n: r.rows.length,
    provinces: r.rows.map((row) => row.key),
    partial: r.rows.filter((row) => row.incomplete).map((row) => row.key),
    count: r.rows.length ? r.seats : null,
    gini: r.gini,
    d: r.d,
  }
}
export function schoolIndices(
  schools = roster,
  measures = kinds,
  excludeSimulation = false,
) {
  const rows = [
    [
      'year',
      'kind',
      'university',
      'exclusive_tier',
      'reporting_provinces',
      'total_observed',
      'weighted_gini',
      'D',
      'benchmark',
      'provinces',
      'partial_provinces',
      'includes_simulation',
      'exclude_simulation',
    ],
  ]
  for (const kind of measures)
    for (const year of availableYears(kind))
      for (const item of schools) {
        const r = schoolStats(kind, year, item, excludeSimulation)
        rows.push([
          year,
          kind,
          item.name,
          item.tier,
          r.n,
          r.count,
          r.gini,
          r.d,
          benchmarks(year)[0],
          r.provinces.join('|'),
          r.partial.join('|'),
          r.provinces.some((k) => isSimulation(k, year, kind)),
          excludeSimulation,
        ])
      }
  return rows
}
export const planExports = {
  'university-indices': () => schoolIndices(),
  'shaanxi-first-batch-2018-2024': () => filingRows(),
  'province-school-2010-2025': () => schoolRecords(),
  'allocation-coverage': coverage,
  'allocation-indices': () =>
    indicators(
      kinds.flatMap((kind) =>
        availableYears(kind).flatMap((year) =>
          categories.flatMap((tier) =>
            [true, false].flatMap((common) =>
              benchmarks(year).map((benchmark) =>
                assess({ year, kind, tier, common, benchmark }),
              ),
            ),
          ),
        ),
      ),
    ),
}
