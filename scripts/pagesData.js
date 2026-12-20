import { resolve } from 'node:path'
import { geo } from '../src/geometry.js'
import { dashboard } from './dashboard.js'
import {
  archive as plans,
  graduates,
  graduateLinks,
} from '../src/planSource.js'
import { archive, cycles, papers } from '../src/scoreSource.js'
import { local, cutoffs } from '../src/regionSource.js'

// The website and offline builds have the same JS API. Only the website
// replaces the full local tables with small indexes and import functions.
export function pagesData(split) {
  const parts = new Map()
  const json = JSON.stringify
  function loaders(name, records) {
    const entries = Object.entries(records).map(([key, value], i) => {
      const id = 'virtual:' + name + '-' + i
      parts.set(id, value)
      return json(key) + ': () => import(' + json(id) + ')'
    })
    return '{' + entries.join(',') + '}'
  }
  const modules = new Map()
  if (split) {
    const boundaries = {}
    const cities = {}
    for (const [key, { cities: paths, ...province }] of Object.entries(geo)) {
      boundaries[key] = province
      if (paths) cities[key] = paths
    }
    parts.set('virtual:city-paths', cities)
    modules.set(
      resolve('src/geometry.js'),
      `
      export const geo = ${json(boundaries)}
      export async function loadCities() {
        return (await import('virtual:city-paths')).default
      }
    `,
    )
    const provinces = Object.fromEntries(
      Object.entries(local).map(([key, years]) => [
        key,
        Object.fromEntries(Object.keys(years).map((year) => [year, null])),
      ]),
    )
    const links = Object.fromEntries(
      Object.entries(cutoffs).map(([key, row]) => [key, { urls: row.urls }]),
    )
    modules.set(
      resolve('src/regionSource.js'),
      `
      export const local = ${json(provinces)}
      export const cutoffs = ${json(links)}
      const provinces = ${loaders('province', local)}
      const marks = ${loaders('cutoffs', Object.fromEntries(Object.entries(cutoffs).map(([key, row]) => [key, row.blob])))}
      export async function loadProvince(key) {
        local[key] = (await provinces[key]()).default
      }
      export async function loadCutoffs(key) {
        cutoffs[key].blob = (await marks[key]()).default
      }
    `,
    )
    modules.set(
      resolve('src/scoreSource.js'),
      `
      export const archive = {}
      export const cycles = ${json(cycles)}
      export const papers = ${json(papers)}
      const years = ${loaders('scores', archive)}
      export async function loadYear(year) {
        archive[year] = (await years[year]()).default
      }
      export function extendArchive() { throw new Error('Offline review only') }
    `,
    )
    modules.set(
      resolve('src/planSource.js'),
      `
      export const archive = ${json(plans)}
      export const graduates = ${json(graduates)}
      export const graduateLinks = ${json(graduateLinks)}
    `,
    )
  }
  return {
    name: 'dashboard-data',
    enforce: 'pre',
    resolveId(id) {
      if (id === 'virtual:dashboard' || parts.has(id)) return '\0' + id
    },
    load(id) {
      if (id === '\0virtual:dashboard')
        return 'export default ' + json(dashboard())
      if (id.startsWith('\0') && parts.has(id.slice(1)))
        return 'export default ' + json(parts.get(id.slice(1)))
      return modules.get(id)
    },
  }
}
