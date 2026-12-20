import { roster } from './allocations.js'
import { agencyStats } from './expanded.js'
import { rank } from './analysis.js'

const roots = new Map(roster.map((s) => [s.name, s]))
export const rootOf = (name) =>
  roots.get(name) ||
  roots.get(
    name.replace(
      /^(中国地质大学|中国石油大学|中国矿业大学|华北电力大学)\((武汉|北京|华东|保定)\)$/,
      '$1',
    ),
  )
export function directoryStats(
  years,
  { year, region = '', tier = '', field = '', fixed = false, mode = 2 },
) {
  const schools = []
  for (const [id, [name, p, all]] of Object.entries(years[year])) {
    const root = rootOf(name)
    if (
      (region && p !== region) ||
      (tier && !(tier === '211' ? root : root?.tier === tier))
    )
      continue
    if (
      fixed &&
      !Object.values(years).every(
        (tab) => tab[id]?.[0] === name && tab[id]?.[1] === p,
      )
    )
      continue
    const rows = field ? all.filter((r) => r[2] === field) : all
    if (!rows.length) continue
    const base = rows.length
    const count = rows.filter((r) =>
      mode === 3 ? r[3] === 3 : !!(r[3] & mode),
    ).length
    schools.push({
      id,
      name,
      p,
      root: root?.root,
      rows,
      base,
      count,
      share: count / base,
    })
  }
  const groups = Object.values(
    schools.reduce((acc, s) => {
      const g = (acc[s.p] ??= { id: s.p, name: s.p, base: 0, count: 0, n: 0 })
      g.base += s.base
      g.count += s.count
      g.n++
      g.share = g.count / g.base
      return acc
    }, {}),
  )
  function compare(rows) {
    const stats = agencyStats(
      rows.map((r) => [r.id, 1, r.base, r.base, r.count]),
    )
    return { ...stats, ranked: rank(rows, (r) => -r.share) }
  }
  return {
    schools: compare(schools),
    regions: compare(groups),
    roots: new Set(schools.map((s) => s.root).filter(Boolean)).size,
  }
}
