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
export const locationUnit = (p) =>
  ({
    贵州: 'exam_district',
    重庆: 'district_county_or_zone',
    海南: 'affiliated_area',
    新疆: 'prefecture_list',
  })[p] || 'municipal_list'
export async function linesFor(province) {
  const bytes = Uint8Array.from(atob(cutoffs[province].blob), (c) =>
    c.charCodeAt(0),
  )
  const stream = new Blob([bytes])
    .stream()
    .pipeThrough(new DecompressionStream('gzip'))
  const [names, tracks, batches, rows] = await new Response(stream).json()
  return {
    names,
    tracks,
    batches,
    rows: rows.map(([year, n, t, b, ...v]) => [
      year,
      names[n],
      tracks[t],
      batches[b],
      ...v,
    ]),
  }
}
export function cutoffCsv(province, rows) {
  return [
    [
      'province',
      'year',
      'school_label',
      'track',
      'batch',
      'minimum_low',
      'minimum_high',
      'best_rank',
      'last_rank',
      'unique_records',
      'with_rank',
      'source',
    ],
    ...rows.map((r) => [province, ...r, cutoffs[province].urls[r[0]]]),
  ]
}
export function localCsv(regions = Object.keys(local), year) {
  return [
    [
      'exam',
      'year',
      'agency',
      'listings',
      'planned_hires',
      'education_reported',
      'bachelor_allowed',
      'graduate_required',
      'source',
    ],
    ...regions.flatMap((p) =>
      Object.entries(local[p])
        .filter(([y]) => !year || year === y)
        .flatMap(([y, a]) => a.rows.map((r) => [p, y, ...r, a.url])),
    ),
  ]
}
// Restrict both parts of the comparison to posts with an education field.
// Lorenz trapezoids avoid a quadratic pairwise pass over several thousand agencies.
export function agencyStats(rows, field = 4) {
  const sum = (i) => rows.reduce((n, r) => n + r[i], 0)
  const base = sum(3),
    count = sum(field)
  const valid = rows
    .filter((r) => r[3] > 0)
    .sort((a, b) => a[field] / a[3] - b[field] / b[3])
  let running = 0,
    area = 0,
    d = 0
  if (count > 0)
    for (const r of valid) {
      const w = r[3] / base,
        share = r[field] / count
      area += w * (2 * running + share)
      running += share
      d += Math.abs(share - w) / 2
    }
  const defined = count > 0 && valid.length > 1
  return {
    total: sum(2),
    listings: sum(1),
    base,
    count,
    matched: valid.length,
    gini: defined ? Math.max(0, 1 - area) : null,
    d: defined ? d : null,
  }
}

// These are the municipal lists in the provincial release. Agency names alone
// cannot distinguish the workplace of a provincial system position.
export function municipalCsv(regions = Object.keys(local), year) {
  const rows = [
    [
      'exam',
      'year',
      'local_group',
      'listings',
      'planned_hires',
      'education_reported',
      'bachelor_allowed',
      'graduate_required',
      'non_municipal_hires_in_exam',
      'announcement',
      'workbook_or_release',
      'grouping_basis',
    ],
  ]
  for (const p of regions) {
    for (const [y, a] of Object.entries(local[p])) {
      if ((year && y !== String(year)) || !a.cities) continue
      for (const r of a.cities)
        rows.push([
          p,
          y,
          ...r,
          a.outsideCities[1],
          a.page,
          a.url,
          locationUnit(p),
        ])
    }
  }
  return rows
}

// The unrestricted group belongs in both eligibility sets, but once in the total.
export function sexEligibility(rows) {
  const [open, male, female] = [1, 2, 3].map((i) =>
    rows.reduce((n, r) => n + r[i], 0),
  )
  const total = open + male + female
  return {
    open,
    male,
    female,
    total,
    men: open + male,
    women: open + female,
    gap: total ? (100 * (male - female)) / total : null,
  }
}

export function eligibilityCsv(regions = Object.keys(local), year) {
  const rows = [
    [
      'exam',
      'year',
      'level',
      'area',
      'unrestricted',
      'men_only',
      'women_only',
      'total',
      'men_eligible_by_sex',
      'women_eligible_by_sex',
      'men_minus_women_pp',
      'source',
    ],
  ]
  for (const p of regions)
    for (const [y, r] of Object.entries(local[p])) {
      if (!r.eligibility || (year && y !== String(year))) continue
      function add(level, area, values) {
        const { open, male, female, total, men, women, gap } =
          sexEligibility(values)
        rows.push([
          p,
          y,
          level,
          area,
          open,
          male,
          female,
          total,
          men,
          women,
          gap,
          r.url,
        ])
      }
      add('all', p, r.eligibility)
      if (r.cities)
        for (const line of r.eligibility)
          add(line[0] === '其他' ? 'other' : locationUnit(p), line[0], [line])
    }
  return rows
}
export function siteCsv(regions = Object.keys(local), year) {
  const rows = [
    [
      'exam',
      'year',
      'reported_workplace',
      'listings',
      'planned_hires',
      'education_reported',
      'bachelor_allowed',
      'graduate_required',
      'source',
    ],
  ]
  for (const p of regions)
    for (const [y, r] of Object.entries(local[p])) {
      if (!r.sites || (year && y !== String(year))) continue
      for (const site of r.sites) rows.push([p, y, ...site, r.url])
    }
  return rows
}
