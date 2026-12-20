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
export async function loadYear() {}
