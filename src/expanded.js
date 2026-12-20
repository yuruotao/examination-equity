import { local, cutoffs, loadCutoffs } from './regionSource.js'
export { local, cutoffs }
export const locationUnit = (p) =>
  ({
    贵州: 'exam_district',
    重庆: 'district_county_or_zone',
    海南: 'affiliated_area',
    新疆: 'prefecture_list',
  })[p] || 'municipal_list'
export async function linesFor(province) {
  await loadCutoffs(province)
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
export { agencyStats } from './agencyStats.js'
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
