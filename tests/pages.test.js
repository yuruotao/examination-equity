import test from 'node:test'
import assert from 'node:assert/strict'
import { dashboard } from '../scripts/dashboard.js'
import { latest, sourcePair } from '../src/latest.js'
import { table } from '../src/downloads.js'
import { local, cutoffs } from '../src/expanded.js'
import { archive } from '../src/scores.js'
import { pagesData } from '../scripts/pagesData.js'
import { geo } from '../src/geometry.js'

test('small homepage matches every displayed metric and CSV source in the full analysis', () => {
  const { series } = dashboard()
  assert.deepEqual(
    series.map((row) => row.exam),
    ['college', 'graduate', 'civil'],
  )
  for (const item of series) {
    const result = latest(item.exam)
    for (const attr of ['gini', 'year', 'd'])
      assert.equal(item[attr], result[attr])
    assert.equal(item.rows.length, result.rows.length)
    item.rows.forEach(({ sources, ...row }, i) => {
      assert.deepEqual(sources, sourcePair(result, row.key))
      for (const [k, value] of Object.entries(row))
        assert.equal(value, result.rows[i][k])
    })
  }
})

test('Pages partitions preserve every province, cutoff, year and city outline', () => {
  const plugin = pagesData(true)
  const read = (id) =>
    JSON.parse(
      plugin
        .load(plugin.resolveId('virtual:' + id))
        .slice('export default '.length),
    )
  for (const [prefix, records] of Object.entries({
    province: local,
    cutoffs,
    scores: archive,
  })) {
    Object.values(records).forEach((row, i) => {
      assert.deepEqual(
        read(prefix + '-' + i),
        prefix === 'cutoffs' ? row.blob : row,
      )
    })
  }
  const cities = read('city-paths')
  for (const [key, area] of Object.entries(geo))
    assert.deepEqual(cities[key], area.cities)
})

test('archive downloads still include every year and region', async () => {
  const scores = Object.values(archive)
    .flatMap(Object.values)
    .flatMap((row) => Object.values(row.tracks))
    .reduce((sum, v) => sum + (v?.bands.length || 0), 0)
  const positions = Object.values(local)
    .flatMap(Object.values)
    .reduce((sum, v) => sum + v.rows.length, 0)
  assert.equal((await table('scores')).rows.length, scores + 1)
  assert.equal((await table('civil-local')).rows.length, positions + 1)
})
