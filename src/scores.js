import { analyze, number } from './analysis.js'
import scores from '../data/scores.json' with { type: 'json' }

export const cycles = Object.keys(scores.years).reverse()
export const { papers, years: archive } = scores
// Equal-area tile cartogram. Offsets are schematic, never boundary coordinates.
export const tiles = [
  ['黑龙江', 7, 0, 'HL'],
  ['新疆', 0.5, 1, 'XJ'],
  ['内蒙古', 3.5, 1, 'NM'],
  ['北京', 5.5, 1, 'BJ'],
  ['辽宁', 6.5, 1, 'LN'],
  ['吉林', 7.5, 1, 'JL'],
  ['青海', 1, 2, 'QH'],
  ['甘肃', 2, 2, 'GS'],
  ['宁夏', 3, 2, 'NX'],
  ['山西', 4, 2, 'SX'],
  ['河北', 5, 2, 'HE'],
  ['天津', 6, 2, 'TJ'],
  ['西藏', 0.5, 3, 'XZ'],
  ['四川', 2.5, 3, 'SC'],
  ['陕西', 3.5, 3, 'SN'],
  ['河南', 4.5, 3, 'HA'],
  ['山东', 5.5, 3, 'SD'],
  ['江苏', 6.5, 3, 'JS'],
  ['重庆', 3, 4, 'CQ'],
  ['湖北', 4, 4, 'HB'],
  ['安徽', 5, 4, 'AH'],
  ['上海', 6, 4, 'SH'],
  ['云南', 1.5, 5, 'YN'],
  ['贵州', 2.5, 5, 'GZ'],
  ['湖南', 3.5, 5, 'HN'],
  ['江西', 4.5, 5, 'JX'],
  ['浙江', 5.5, 5, 'ZJ'],
  ['广西', 3, 6, 'GX'],
  ['广东', 4, 6, 'GD'],
  ['福建', 5, 6, 'FJ'],
  ['海南', 3.5, 7, 'HI'],
]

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
    if (metric === 'paper') return { key, value: paper, paper }
    const bands = meta.tracks[track]?.bands
    const b = lookup(bands, score)
    const reason =
      meta.max !== reference.max
        ? 'scale'
        : samePaper && paper !== reference.paper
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
  'Secondary source 二手来源',
]
export function allScores() {
  const rows = [headings]
  for (const y of cycles)
    for (const [key, r] of Object.entries(archive[y]))
      for (const track of Object.keys(r.tracks))
        rows.push(...scoreRows(y, key, track))
  return rows
}
