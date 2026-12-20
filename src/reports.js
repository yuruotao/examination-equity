import more from '../data/filing-extra.json' with { type: 'json' }
import programme from '../data/programmes.json' with { type: 'json' }
import original from '../data/allocations.json' with { type: 'json' }
import extension from '../data/filing-extension.json' with { type: 'json' }
import historical from '../data/historical.json' with { type: 'json' }
import directory from '../data/directory.json' with { type: 'json' }
import { data, sources } from './analysis.js'
import { distribution } from './opportunity.js'

export const reports = [...historical.reports, ...extension, ...more]
export const { pairs, graduates, graduateLinks, seniors } = historical
export const directoryNames = Object.keys(directory.records)
export const directorySize = Object.values(directory.records).reduce(
  (n, rows) => n + rows.length,
  0,
)
export const graduateCount = (y, k) =>
  graduates[y]?.[k] ?? data.regional[y]?.[k].highGrads
export const graduateUrl = (y) => graduateLinks[y] || sources.regional[y]?.hs

// The first-batch releases cover a different population than merged undergraduate
// batches. Only fill empty years. Keep selective lists out of comparative indices.
export function supplement(archive) {
  const years = { ...archive.years }
  for (const r of historical.reports) {
    if (
      !['regular', 'first'].includes(r.scope) ||
      years[r.year]?.[r.region]?.plans?.counts
    )
      continue
    const counts = archive.schools.map(() => null)
    for (const [, , , , plan, , id] of r.rows)
      if (id != null && plan > 0) counts[id] = (counts[id] || 0) + plan
    const schools = counts.filter(Boolean).length
    if (schools < 85) continue
    const table = {
      counts,
      schools,
      first: r.scope === 'first' ? counts : undefined,
      incomplete: [],
      status: 'ok',
      source: 'filing-' + r.region,
      sources: r.urls,
      scope: r.scope,
    }
    const year = years[r.year] || {}
    years[r.year] = { ...year, [r.region]: { ...year[r.region], plans: table } }
  }
  // Four programme subtotals depend on indistinguishable row repeats.
  // Preserve both source values in the audit but suppress the comparison cell.
  for (const [file, id, n, reported, partial] of programme.comparisons) {
    if (partial || reported == null || n === reported) continue
    const [y, key] = programme.files[file]
    const row = years[y][key]
    const counts = row.reported.counts.slice()
    counts[id] = null
    years[y] = {
      ...years[y],
      [key]: {
        ...row,
        reported: {
          ...row.reported,
          counts,
          withheld: [...(row.reported.withheld || []), id],
        },
      },
    }
  }
  return { ...archive, years, seniors: { ...archive.seniors, ...seniors } }
}

export function extraRows(label) {
  return (directory.records[label] || []).map(([index, n]) => {
    const [year, key, metric, url, source] = directory.sources[index]
    return {
      year,
      key,
      metric,
      count: Math.abs(n),
      partial: n < 0,
      source,
      urls: Array.isArray(url) ? url : [url],
    }
  })
}
export function directoryCsv(labels = directoryNames) {
  const rows = [
    [
      'year',
      'province',
      'source_label',
      'metric',
      'observed',
      'partial',
      'scope',
      'sources',
    ],
  ]
  for (const name of labels)
    for (const r of extraRows(name))
      rows.push([
        r.year,
        r.key,
        name,
        r.metric,
        r.count,
        r.partial,
        r.source,
        r.urls.join('|'),
      ])
  return rows
}
export function reportCsv(list = reports) {
  return [
    [
      'year',
      'province',
      'scope',
      'track',
      'code',
      'institution',
      'plan',
      'forwarded',
      'url',
      'programmes_or_groups',
      'min_cutoff',
      'max_cutoff',
      'best_published_rank',
      'last_published_rank',
    ],
    ...list.flatMap((r) =>
      r.rows.map(
        ([i, track, code, name, plan, forwarded, , n, lo, hi, top, bottom]) => [
          r.year,
          r.region,
          r.scope,
          track,
          code,
          name,
          plan,
          forwarded,
          r.urls[i],
          n,
          lo,
          hi,
          top,
          bottom,
        ],
      ),
    ),
  ]
}
export function reportStats(report) {
  const records = Object.entries(report.values).map(
    ([key, [plan, admitted]]) => ({
      key,
      plan,
      admitted,
      base: graduateCount(report.year, key),
    }),
  )
  const run = (column) =>
    distribution(
      records.map(({ key, base, ...counts }) => ({
        key,
        base,
        count: counts[column],
      })),
    )
  return { records, plans: run('plan'), admits: run('admitted') }
}
export function reportPairs(selected = pairs) {
  const rows = [
    [
      'cycle',
      'university',
      'scope',
      'province',
      'plan_column',
      'admitted',
      'same_year_graduates',
      'plan_D',
      'plan_Gini',
      'admitted_D',
      'admitted_Gini',
      'source',
      'graduates_source',
    ],
  ]
  for (const r of selected) {
    const { records, plans, admits } = reportStats(r)
    for (const v of records)
      rows.push([
        r.scope === 'intake' ? '2018-2019' : r.year,
        r.name,
        r.scope,
        v.key,
        v.plan,
        v.admitted,
        v.base,
        plans.d,
        plans.gini,
        admits.d,
        admits.gini,
        r.url,
        graduateUrl(r.year),
      ])
  }
  return rows
}
export function reconciliation() {
  const rows = [
    [
      'year',
      'province',
      'ministry_name',
      'programme_subtotal',
      'school_reported',
      'result',
      'programme_file',
      'school_file',
    ],
  ]
  for (const [file, i, n, reported, partial] of programme.comparisons) {
    const [y, k, , , , , url] = programme.files[file]
    const state = partial
      ? 'partial'
      : reported == null
        ? 'programme-only'
        : n === reported
          ? 'agrees'
          : 'withheld'
    rows.push([
      y,
      k,
      original.schools[i],
      n,
      reported,
      state,
      url,
      url.replace('major-admission', 'school-admission'),
    ])
  }
  return rows
}
export const reportExports = {
  'programme-checks': reconciliation,
  'programme-sources': () => [
    [
      'year',
      'province',
      'status',
      'universities_with_counts',
      'missing_rows',
      'duplicate_rows',
      'url',
    ],
    ...programme.files,
  ],

  'province-filings-2007-2026': () => reportCsv(),
  'university-reports-2013-2023': () => reportPairs(),
  'additional-university-labels': () => directoryCsv(),
}
