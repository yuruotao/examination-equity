import { analyze, number } from './analysis.js'
import scores from '../data/scores.json' with { type: 'json' }

import history from '../data/score-history.json' with { type: 'json' }
import verified from '../data/verified-scores.json' with { type: 'json' }
import shanghai from '../data/shanghai-scores.json' with { type: 'json' }
import extra from '../data/score-additions.json' with { type: 'json' }
export const archive = { ...history.years, ...scores.years }
for (const [year, tracks] of Object.entries(verified)) {
  const regions = archive[year]
  archive[year] = { ...regions, 山东: { ...regions.山东, tracks } }
}
for (const [year, tracks] of Object.entries(shanghai)) {
  const regions = archive[year]
  archive[year] = { ...regions, 上海: { ...regions.上海, tracks } }
}
export const papers = { ...history.papers, ...scores.papers }
export const cycles = Object.keys(archive).reverse()

// Only fill gaps. The separate review build can also supply local historical series.
export function extendArchive(years) {
  for (const [year, regions] of Object.entries(years || {})) {
    const target = (archive[year] ??= Object.fromEntries(
      Object.keys(archive[2024]).map((key) => [
        key,
        {
          max: null,
          paper: null,
          mode: null,
          tracks: { 理科: null, 文科: null },
        },
      ]),
    ))
    for (const [region, item] of Object.entries(regions)) {
      const current = target[region]
      if (!current || (current.max && item.max !== current.max))
        throw new Error('Unknown scale or region ' + year + region)
      const tracks = Object.values(current.tracks).some(Boolean)
        ? { ...current.tracks }
        : {}
      for (const [k, v] of Object.entries(item.tracks)) {
        if (tracks[k])
          throw new Error('Overlapping score source ' + year + region + k)
        tracks[k] = v
      }
      target[region] = {
        ...current,
        ...item,
        max: item.max,
        mode: current.mode ?? item.mode,
        paper: current.paper ?? item.paper,
        tracks,
      }
    }
  }
  cycles.splice(0, cycles.length, ...Object.keys(archive).reverse())
}
extendArchive(extra)
export function scoreCoverage() {
  const rows = [['Year', 'Province', 'Tracks', 'Bands', 'Score sources']]
  for (const year of cycles)
    for (const [region, meta] of Object.entries(archive[year])) {
      const tables = Object.entries(meta.tracks).filter(([, v]) => v)
      rows.push([
        year,
        region,
        tables.map(([t]) => t).join('|'),
        tables.reduce((s, [, x]) => s + x.bands.length, 0),
        [...new Set(tables.map(([, v]) => v.url))].join('|'),
      ])
    }
  return rows
}

export function bandAt(bands, i) {
  if (!bands?.[i]) return null
  const [lo, hi, total] = bands[i]
  const prev = bands[i - 1]?.[2] ?? 0
  return {
    lo,
    hi,
    total,
    count: total - prev,
    first: total > prev ? prev + 1 : null,
  }
}
export const range = (b) => (b.lo === b.hi ? String(b.lo) : b.lo + '–' + b.hi)
export const ranks = (b) =>
  !b?.first
    ? '—'
    : b.first === b.total
      ? number(b.total)
      : number(b.first) + '–' + number(b.total)
export function lookup(bands, score) {
  if (!bands || !Number.isInteger(score)) return null
  return bandAt(
    bands,
    bands.findIndex(([lo, hi]) => score >= lo && score <= hi),
  )
}

// A cumulative value is exact only at the band's lower boundary.
export function compare({ year, region, track, score, metric, samePaper }) {
  if (metric === 'gender' || metric === 'capacity') {
    return analyze('college', year, metric).rows.map((r) => ({
      ...r,
      value: metric === 'gender' ? r.gap : r.rate,
    }))
  }
  const group = archive[year],
    reference = group[region]
  return Object.entries(group).map(([key, meta]) => {
    const paper = meta.paper
    if (metric === 'paper')
      return { key, value: paper, paper, reason: paper ? null : 'missing' }
    const bands = meta.tracks[track]?.bands
    const b = lookup(bands, score)
    const reason =
      !meta.max || !reference.max
        ? 'missing'
        : meta.max !== reference.max
          ? 'scale'
          : samePaper &&
              (!paper || !reference.paper || paper !== reference.paper)
            ? 'paper'
            : !Object.hasOwn(meta.tracks, track)
              ? 'track'
              : !bands
                ? 'missing'
                : !b
                  ? 'outside'
                  : b.lo !== score
                    ? 'grouped'
                    : null
    return { key, paper, reason, value: reason ? null : b.total }
  })
}

export function scoreRows(year, region, track) {
  const groups = archive[year],
    meta = groups[region],
    source = meta.tracks[track]
  if (!source) return []
  return source.bands.map((_, i) => {
    const b = bandAt(source.bands, i)
    return [
      year,
      region,
      meta.paper,
      meta.mode,
      meta.max,
      track,
      b.lo,
      b.hi,
      b.count,
      b.total,
      b.first,
      b.first ? b.total : null,
      source.url,
    ]
  })
}
export const headings = [
  'Year',
  '地区',
  'Paper 卷型',
  'Mode',
  'Max',
  'Track 科类',
  'Low 分段下限',
  'High 分段上限',
  'Count 本档人数',
  'Cumulative 累计人数',
  'First 最前位次',
  'Last 最后位次',
  'Score source 分档来源',
]
export function allScores() {
  const rows = [headings]
  for (const y of cycles)
    for (const [key, r] of Object.entries(archive[y]))
      for (const track of Object.keys(r.tracks))
        rows.push(...scoreRows(y, key, track))
  return rows
}
