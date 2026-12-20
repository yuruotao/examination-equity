import { test } from 'node:test'
import assert from 'node:assert/strict'
import {
  breakdown,
  shandongCsv,
  shandongIndices,
  yearsFor,
  municipal,
  criteria,
} from '../src/shandong.js'
import {
  graduate,
  programmesCsv,
  programmeStats,
  programmeMeasures,
} from '../src/research.js'
import sd from '../data/shandong.json' with { type: 'json' }
test('All 16 regular lists reconcile without adding the provincial list', () => {
  const s = breakdown()
  assert.deepEqual(
    [s.matched, s.total, s.listings, s.count],
    [16, 7006, 5307, 452],
  )
  assert.equal(s.ranked[0].name, '济南')
  assert.ok(Math.abs(s.gini - 0.5166639719684013) < 1e-12)
  assert.ok(Math.abs(s.d - 0.3877390807878961) < 1e-12)
  assert.equal(s.ranked.at(-1).share, 0)
  assert.equal(breakdown('潍坊').d, null)
  assert.equal(breakdown('省直').total, 392)
  assert.deepEqual(yearsFor('烟台'), ['2027', '2026', '2025'])
  assert.deepEqual(yearsFor('济南'), ['2027'])
  assert.throws(() => breakdown('', '2025'))
  assert.throws(() => breakdown('青岛', '2026'))
  assert.equal(municipal.length, 16)
  assert.equal(shandongCsv('', '2027').length, 17)
  assert.equal(shandongCsv('烟台', '2026').length, 14)
  assert.equal(shandongCsv().length, 213)
  assert.equal(shandongIndices().length, 201)
})
test('All eligibility counts reconcile by workplace and source for all lists', () => {
  let mirrors = 0
  for (const [year, lists] of Object.entries(sd))
    for (const [name, report] of Object.entries(lists)) {
      if (report.copy) mirrors++
      assert.match(report.url, /^https:/)
      for (const [i] of criteria.entries()) {
        const stats = breakdown(name, year, i)
        assert.equal(stats.total, report.total[1])
        assert.equal(stats.count, report.total[2 + i])
        assert.equal(stats.listings, report.total[0])
        for (const row of stats.ranked)
          assert.ok(row.share >= 0 && row.share <= 1)
        if (stats.count === 0) assert.equal(stats.gini, null)
      }
    }
  assert.equal(mirrors, 6)
})
test('University releases keep cohort, campus and department comparisons distinct', () => {
  const x = programmeStats('xjnu', 2023, 'admissions')
  assert.deepEqual(
    [x.demand, x.admissions, x.records[0].demand, x.records[0].admitted],
    [7923, 1375, 707, 224],
  )
  assert.ok(Math.abs(x.d - (224 / 1375 - 707 / 7923)) < 1e-12)
  const n = programmeStats('njnu', 2024, 'admissions')
  assert.deepEqual(
    [n.records.length, n.demand, n.admissions],
    [27, 25620, 4925],
  )
  const b = programmeStats('ncepu', 2021, 'planFill')
  assert.deepEqual([b.population, b.seats, b.rows.length], [1807, 1806, 49])
  assert.deepEqual(programmeMeasures('ncepu', 2021), ['planFill'])
  assert.equal(graduate.uir[2021], undefined)
  assert.deepEqual(programmeMeasures('hainnu', 2023), ['firstChoice'])
  assert.equal(programmeStats('hainnu', 2023, 'firstChoice').seats, 762)
  assert.equal(programmeStats('hainnu', 2022, 'firstChoice').population, 4612)
  assert.equal(programmeStats('uir', 2023, 'exam').rows.length, 19)
  assert.equal(programmeStats('uir', 2023, 'recommended').rows.length, 21)
  assert.ok(
    programmesCsv(['ncepu', 'uir', 'xjnu'])
      .slice(1)
      .every((r) => r[3] === null),
  )
})
