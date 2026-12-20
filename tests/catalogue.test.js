import test from 'node:test'
import assert from 'node:assert/strict'
import { directoryStats } from '../src/catalogue.js'
import { planned, pkuCsv, pkuIndices, planYears } from '../src/pku.js'
import sources from '../data/pku-inputs.json' with { type: 'json' }
const demo = {
  2023: {
    a: ['北京大学', '北京', [['010101', 'A', '01', 1]]],
    b: ['中国地质大学(武汉)', '湖北', [['080111', 'B', '08', 3]]],
    d: ['丁', '湖北', [['080112', 'C', '08', 2]]],
  },
  2024: {
    a: ['北京大学', '北京', [['010101', 'A', '01', 1]]],
    b: ['中国地质大学(武汉)', '湖北', [['080111', 'B', '08', 3]]],
    c: ['中国地质大学(北京)', '北京', [['080113', 'D', '08', 2]]],
    d: ['丁', '重庆', [['080112', 'C', '08', 2]]],
  },
}
test('Programme modes, campus codes, zero shares and changes of location', () => {
  const q = { year: 2024, tier: '211' }
  const r = directoryStats(demo, q)
  assert.equal(r.roots, 2)
  assert.equal(r.schools.matched, 3)
  assert.equal(r.regions.total, 3)
  assert.equal(r.regions.count, 2)
  assert.equal(r.schools.ranked.at(-1).share, 0)
  assert.equal(
    directoryStats(demo, { year: 2024, tier: 'only211' }).schools.matched,
    2,
  )
  assert.equal(directoryStats(demo, { year: 2024, mode: 3 }).schools.count, 1)
  assert.equal(
    directoryStats(demo, { year: 2024, tier: '985', mode: 2 }).regions.gini,
    null,
  )
  assert.equal(
    directoryStats(demo, { year: 2024, field: '08', fixed: true }).schools
      .matched,
    1,
  )
  const v = directoryStats(demo, { year: 2024, fixed: true }).regions
  assert.equal(v.matched, 2)
  assert.equal(v.gini, 0.5)
  assert.equal(v.d, 0.5)
})
test('PKU yearly plans reconcile by mode, programme, matched roster and PDF', () => {
  const data = pkuCsv().slice(1)
  assert.equal(data.length, 1309)
  assert.equal(new Set(data.map((r) => r.at(-1))).size, 300)
  assert.deepEqual(
    new Set(data.map((r) => r.at(-1))),
    new Set(Object.values(sources).map((r) => r.url)),
  )
  assert.equal(pkuIndices().length, 49)
  for (const y of planYears) {
    const s = planned(y),
      f = planned(y, 'full'),
      p = planned(y, 'part')
    assert.equal(planned(y, 'all', true).matched, 30)
    assert.equal(s.total, f.total + p.total)
    assert.equal(s.count, f.count + p.count)
    for (const r of s.rows) {
      const m = planned(y, 'all', false, r.id)
      assert.equal(m.total, r.base)
      assert.equal(m.count, r.count)
      assert.ok(m.rows.every((p) => p.share >= 0 && p.share <= 1))
    }
  }
  const v = planned(2024, 'all', false, '023')
  assert.deepEqual([v.matched, v.total, v.count], [8, 44, 29])
  assert.equal(planned(2024, 'all', false, '233').total, 0)
  assert.throws(() => planned(2019))
})
