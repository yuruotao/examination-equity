import test from 'node:test'
import assert from 'node:assert/strict'
import {
  assess,
  interval,
  cycles,
  regions,
  kinds,
  benchmarks,
  release,
  bucket,
  roster,
  availableYears,
  indicators,
  filingRows,
  schoolRecords,
  schoolIndices,
  coverage,
} from '../src/allocations.js'

test('The full historical 211 roster includes all 39 members of 985 and 73 others', () => {
  assert.deepEqual(
    ['985', '211', 'only211'].map((t) => bucket(t).length),
    [39, 112, 73],
  )
  assert.equal(new Set(roster.map((s) => s.root)).size, 112)
  for (const year of cycles)
    for (const kind of kinds) {
      const all = assess({
        year,
        kind,
        benchmark: benchmarks(year)[0],
        tier: '211',
      })
      const elite = assess({
        year,
        kind,
        benchmark: benchmarks(year)[0],
        tier: '985',
      })
      const rest = assess({
        year,
        kind,
        benchmark: benchmarks(year)[0],
        tier: 'only211',
      })
      for (const r of all.rows) {
        assert.equal(
          r.count,
          (elite.byKey[r.key]?.count ?? 0) + (rest.byKey[r.key]?.count ?? 0),
        )
        assert.ok(r.base > 0 && r.rate > 0)
      }
    }
})
test('Annual coverage, withheld tables, blanks and partial counts are auditable', () => {
  assert.deepEqual(
    cycles,
    Array.from({ length: 16 }, (_, i) => String(2010 + i)),
  )
  assert.deepEqual(availableYears('reported'), cycles.slice(12))
  assert.deepEqual(
    kinds.map((k) =>
      cycles.map((y) => regions.filter((r) => release(y, r, k).counts).length),
    ),
    [
      [1, 2, 2, 2, 2, 2, 2, 16, 7, 22, 22, 23, 31, 15, 14, 23],
      [1, 2, 2, 2, 2, 2, 2, 13, 5, 16, 13, 12, 16, 5, 3, 2],
      [...Array(12).fill(0), 15, 7, 6, 3],
    ],
  )
  assert.equal(release('2018', '山东', 'plans').source, 'filing-山东')
  assert.equal(release('2023', '北京', 'reported').status, 'year-conflict')
  assert.equal(coverage().length, 1 + 16 * 31 * 3)
  const records = schoolRecords().slice(1)
  assert.equal(records.length, 16 * 31 * 112)
  assert.deepEqual(
    [5, 6, 7].map((c) => records.filter((r) => r[c] > 0).length),
    [19922, 10305, 3267],
  )
  for (const r of records) {
    if (r[6]) assert.ok(r[6] <= r[5])
    for (const c of [5, 6, 7])
      assert.ok(r[c] == null || (Number.isInteger(r[c]) && r[c] > 0))
  }
  const missing = assess({
    tier: '211',
    school: roster.find((s) => s.name === '中央音乐学院').id,
  })
  assert.deepEqual(
    [missing.rows.length, missing.gini, missing.d],
    [0, null, null],
  )
  assert.throws(
    () => assess({ year: '2025', benchmark: 'graduates' }),
    RangeError,
  )
})
test('2022 population and province totals reconcile including the simulation sensitivity check', () => {
  const run = assess({ tier: '211' })
  assert.equal(assess().seats, 161488)
  assert.equal(run.seats, 456423)
  assert.equal(run.population, 8295719)
  assert.equal(run.rows.length, 31)
  assert.equal(run.basket.length, 111)
  const clean = assess({ tier: '211', excludeSimulation: true })
  assert.equal(clean.rows.length, 30)
  assert.equal(clean.seats, run.seats - run.byKey.陕西.count)
  assert.equal(clean.seats, 439591)
  assert.ok(
    indicators([clean])
      .slice(1)
      .every((row) => row[23] && !row[22]),
  )
  const filings = filingRows().slice(1)
  assert.equal(filings.length, 4030)
  assert.equal(filings.filter((r) => r[3] === 'filing').length, 870)
  assert.ok(
    filings.every((r) => r[10] && (r[0] === '2024') === (r[3] === 'filing')),
  )
})
test('Two-year comparisons are symmetric. Continuous periods enforce the full intersection.', () => {
  const a = assess({ year: '2022', compare: '2025', tier: '211' })
  const b = assess({ year: '2025', compare: '2022', tier: '211' })
  assert.deepEqual(a.rows, b.prior.rows)
  assert.deepEqual(a.prior.rows, b.rows)
  assert.deepEqual([a.rows.length, a.basket.length], [23, 71])
  const history = interval({ tier: '211' }, '2022', '2025')
  assert.equal(history.length, 4)
  for (const r of history) {
    assert.equal(r.rows.length, 12)
    assert.equal(r.basket.length, 86)
    assert.deepEqual(Object.keys(r.byKey), Object.keys(history[0].byKey))
    assert.deepEqual(r.basket, history[0].basket)
    assert.ok(r.rows.every((v) => v.observed === 86 && !v.incomplete))
  }
  const csv = indicators(history)
  assert.equal(csv.length, 49)
  assert.ok(
    csv
      .slice(1)
      .every(
        (row) =>
          row.length === csv[0].length &&
          row.at(-2) === '2022|2023|2024|2025' &&
          row.at(-1).split('|').length === 86,
      ),
  )
  assert.ok(
    interval({}, '2017', '2025').every((v) => v.gini === null && v.d === null),
  )
  assert.throws(() => interval({}, '2022', '2021'), RangeError)
})

test('School-level exports preserve missing institutions, counts and province lists', () => {
  const rows = schoolIndices().slice(1)
  assert.equal(rows.length, 4032)
  assert.equal(rows.filter((r) => r[6] != null).length, 3586)
  for (const r of rows) {
    assert.equal(r[4], r[9].split('|').filter(Boolean).length)
    assert.equal(r[4] < 2, r[6] == null && r[7] == null)
    assert.equal(r[4] === 0, r[5] == null)
    if (r[2] === '中央音乐学院') assert.equal(r[4], 0)
  }
  const row = rows.find(
    (r) => r[2] === '清华大学' && r[0] === '2022' && r[1] === 'plans',
  )
  assert.deepEqual(row.slice(4, 6), [31, 1355])
  assert.equal(row[6], assess({ school: 2 }).gini)
})
