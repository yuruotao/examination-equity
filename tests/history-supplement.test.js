import assert from 'node:assert/strict'
import test from 'node:test'
import { archive, scoreCoverage, lookup } from '../src/scores.js'
import { local } from '../src/expanded.js'
import { graduate, programmeStats } from '../src/research.js'
import { majorRows } from '../src/majorScores.js'
import pins from '../data/historical-inputs.json' with { type: 'json' }
import scorePins from '../data/score-history-inputs.json' with { type: 'json' }
import shanghai from '../data/shanghai-score-inputs.json' with { type: 'json' }
const sum = (rows, key) => rows.reduce((a, r) => a + (r[key] ?? 0), 0)
test('Source totals and unpublished tails survive the score merge', () => {
  const coverage = scoreCoverage().slice(1)
  assert.equal(coverage.length, 21 * 31)
  assert.equal(sum(coverage, 3), 219126)
  for (const item of scorePins) {
    const v = archive[item.year][item.region].tracks[item.track]
    assert.equal(v.url, item.url)
    assert.equal(v.bands.at(-1)[2], item.total)
  }
  assert.equal(lookup(archive[2010].广东.tracks.文科.bands, 666).lo, 665)
  for (const [y, p] of Object.entries(shanghai)) {
    const t = archive[y].上海.tracks.综合
    assert.equal(t.url, p.url)
    assert.equal(t.bands.at(-1)[2], p.total)
    assert.equal(lookup(t.bands, t.bands.at(-1)[0] - 1), null)
  }
})
test('Programme reports have traceable actual intake, separate plans and no repeated subtotals', () => {
  for (const [k, years] of Object.entries(pins.graduate))
    for (const [year, pin] of Object.entries(years)) {
      const report = graduate[k][year]
      assert.equal(report.url, pin.url)
      assert.match(new URL(pin.url).hostname, /\.edu\.cn$/)
      for (const measure of report.measures) {
        const stats = programmeStats(k, year, measure)
        assert.ok(
          stats.rows.length > 1 &&
            stats.gini >= 0 &&
            stats.gini <= 1 &&
            stats.d >= 0 &&
            stats.d <= 1,
        )
      }
    }
  assert.equal(sum(graduate.spu[2013].rows, 3), 1783)
  assert.equal(sum(graduate.spu[2013].rows, 4), 668)
  assert.equal(
    graduate.spu[2010].rows.every((r) => r[4] === null),
    true,
  )
  assert.equal(
    graduate.upc[2014].rows.every((r) => r[3] === null),
    true,
  )
  assert.equal(sum(graduate.cufe[2006].rows, 3), 5982)
  assert.equal(sum(graduate.seu[2008].rows, 4), 2926)
  assert.equal(sum(majorRows, 'decisions'), 4694)
  assert.ok(
    majorRows
      .filter((r) => r.school === '山东农业大学')
      .every((r) => !r.decisions),
  )
})
test('Provincial schedules match listed posts and seats, including nonmunicipal positions', () => {
  for (const [p, years] of Object.entries(pins.civil))
    for (const [year, pin] of Object.entries(years)) {
      const r = local[p][year]
      assert.deepEqual(
        r.files,
        pin.files.map((v) => v.url),
      )
      assert.deepEqual(
        [sum(r.rows, 1), sum(r.rows, 2)],
        [pin.listings, pin.places],
      )
      if (r.cities)
        for (let i = 1; i <= 5; i++)
          assert.equal(
            sum(r.rows, i),
            sum(r.cities, i) + r.outsideCities[i - 1],
          )
    }
  assert.equal(sum(local.湖北[2022].rows, 2), 9545)
  assert.deepEqual(
    [local.江苏[2027].cities.length, local.江苏[2027].outsideCities[1]],
    [13, 306],
  )
})
