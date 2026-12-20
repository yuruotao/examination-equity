import test from 'node:test'
import assert from 'node:assert/strict'
import {
  cutoffs,
  linesFor,
  cutoffCsv,
  local,
  localCsv,
  municipalCsv,
  agencyStats,
} from '../src/expanded.js'
import { graduate, programmeStats, compare } from '../src/research.js'
import { reports } from '../src/reports.js'
const sum = (rows, i) => rows.reduce((s, r) => s + r[i], 0)
test('Decode every regional score archive and keep missing ranks missing', async () => {
  assert.equal(Object.keys(cutoffs).length, 31)
  let n = 0,
    years = 0,
    missing = 0
  for (const [p, record] of Object.entries(cutoffs)) {
    const { rows } = await linesFor(p)
    assert.equal(record.records, rows.length)
    n += rows.length
    years += Object.keys(record.urls).length
    assert.ok(
      rows.every(
        ([y, name, t, b, lo, hi, a, z, m, k]) =>
          name &&
          t &&
          b &&
          lo > 100 &&
          hi >= lo &&
          hi <= 900 &&
          m >= k &&
          m > 0 &&
          ((k === 0 && a === null && z === null) ||
            (a > 0 && z >= a && k > 0)) &&
          record.urls[y],
      ),
    )
    missing += rows.filter((r) => r[6] === null).length
    const csv = cutoffCsv(p, rows.slice(0, 1))
    assert.equal(csv[0].length, csv[1].length)
    assert.ok(csv[1].at(-1).endsWith('/school-admission.csv'))
  }
  assert.equal(n, 497066)
  assert.equal(years, 207)
  assert.ok(missing > 0)
  assert.equal(cutoffs['北京'].urls[2023], undefined)
})
test('Guangdong groups reconcile by track and preserve suppressed cutoffs', () => {
  const gd = reports.filter((r) => r.scope === 'groups')
  assert.deepEqual(
    gd.map((r) => sum(r.rows, 7)),
    [4014, 4177, 4681, 5140, 6047],
  )
  const rows = gd.at(-1).rows
  assert.equal(
    sum(
      rows.filter((r) => r[1] === '物理类'),
      5,
    ),
    239161,
  )
  assert.equal(
    sum(
      rows.filter((r) => r[1] === '历史类'),
      5,
    ),
    74979,
  )
  assert.ok(gd[0].rows.some((r) => r[5] > 0 && r[8] == null))
  assert.ok(
    gd.every((t) =>
      t.rows.every((r) => r[4] >= 0 && r[5] >= 0 && t.urls[r[0]]),
    ),
  )
})
test('Graduate reports preserve scope, merged programmes and route sums', () => {
  assert.equal(Object.keys(graduate).length, 55)
  assert.equal(Object.values(graduate).flatMap(Object.keys).length, 252)
  assert.equal(graduate.dlut[2023].scope, 'department')
  assert.equal(graduate.dlut[2016].rows.length, 153)
  assert.equal(graduate.dlut[2016].rows[0][3], 195)
  assert.match(graduate.dlut[2016].rows[0][0], /070101.*070102/)
  assert.equal(graduate.fjnu[2024].rows.length, 130)
  for (const y of [2024, 2026]) {
    for (const r of graduate.fjnu[y].rows)
      assert.equal(r[4], r[5] + r[7] + r[8])
  }
  assert.equal(sum(graduate.njupt[2026].rows, 3), 11969)
  assert.equal(sum(graduate.njupt[2026].rows, 4), 3294)
  assert.equal(sum(graduate.dgut[2026].rows, 8), 389)
  assert.equal(programmeStats('tongji', 2026, 'exam').admissions, 3927)
  assert.throws(() => programmeStats('dlut', 2023, 'firstChoice'))
})
test('Every provincial workbook excludes unknown education from eligibility rates', () => {
  const runs = Object.values(local).flatMap(Object.values)
  assert.equal(runs.length, 63)
  const rows = runs.flatMap((x) => x.rows)
  assert.deepEqual(
    [rows.length, sum(rows, 1), sum(rows, 2), sum(rows, 3)],
    [126262, 292698, 429950, 423348],
  )
  assert.ok(
    rows.every(
      (r) =>
        r.length === 6 &&
        r[4] + r[5] <= r[3] &&
        r[3] <= r[2] &&
        r[1] <= r[2] &&
        r[1] > 0,
    ),
  )
  assert.equal(localCsv().length, rows.length + 1)
  assert.equal(agencyStats(local['广东'][2020].rows).total, 12308)
  assert.equal(agencyStats(local['广东'][2020].rows).base, 10744)
  assert.equal(agencyStats(local['河南'][2026].rows).total, 10429)
  for (const x of runs) {
    assert.ok(x.page.startsWith('https://') && x.url.startsWith('https://'))
    assert.equal(new Set(x.rows.map((r) => r[0])).size, x.rows.length)
  }
  const sample = [
    ['a', 1, 3, 0, 0, 0],
    ['b', 2, 5, 4, 2, 1],
    ['c', 1, 1, 1, 0, 1],
    ['d', 2, 12, 12, 12, 0],
  ]
  for (const field of [4, 5]) {
    const { gini, d } = agencyStats(sample, field)
    const check = compare(
      sample.map((r) => ({ key: r[0], base: r[3], count: r[field] })),
    )
    assert.ok(Math.abs(check.gini - gini) < 1e-12)
    assert.ok(Math.abs(check.d - d) < 1e-12)
  }
})
test('Liaoning covers uppercase XLS, WPS, and Huludao variant headers, with separate municipal totals', () => {
  const csv = municipalCsv(['辽宁'])
  assert.equal(csv.length, 57)
  assert.ok(csv.every((r) => r.length === csv[0].length))
  for (const [year, posts, planned, municipal] of [
    [2023, 6161, 7492, 4486],
    [2024, 5944, 6996, 4230],
    [2025, 6511, 7841, 4635],
    [2026, 5268, 6007, 3963],
  ]) {
    const r = local.辽宁[year]
    assert.equal(new Set(r.cities.map((x) => x[0])).size, 14)
    assert.equal(sum(r.rows, 1), posts)
    assert.equal(sum(r.rows, 2), planned)
    assert.equal(sum(r.cities, 2), municipal)
    assert.ok(r.cities.every((c) => c[2] === c[3] && c[3] > 0))
    for (let i = 1; i <= 5; i++)
      assert.equal(sum(r.cities, i) + r.outsideCities[i - 1], sum(r.rows, i))
  }
})
