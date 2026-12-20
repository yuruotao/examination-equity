import test from 'node:test'
import assert from 'node:assert/strict'
import {
  pairs,
  reports,
  directoryNames,
  directorySize,
  extraRows,
  reportStats,
  reportCsv,
  reportPairs,
  reconciliation,
  graduateCount,
} from '../src/reports.js'
import {
  assess,
  interval,
  regions,
  release,
  schoolRecords,
} from '../src/allocations.js'

test('Provincial tables preserve stage and scope. Selective and priority tables never fill plans.', () => {
  const rows = reportCsv().slice(1)
  assert.equal(reports.length, 41)
  assert.equal(rows.length, 38161)
  assert.equal(rows.filter((r) => r[7] != null).length, 22756)
  assert.ok(
    rows.every(
      (r) =>
        r[8].startsWith('https://') &&
        (r[2] === 'rankOnly'
          ? r[6] === null && r[9] > 0
          : Number.isSafeInteger(r[6]) && r[6] >= 0),
    ),
  )
  assert.equal(release('2007', '广东', 'plans').status, 'absent')
  assert.equal(release('2018', '广东', 'plans').status, 'overlap')
  assert.equal(release('2018', '山东', 'first').status, 'no-first')
  assert.equal(release('2017', '山东', 'plans').source, 'compass')
  assert.equal(release('2017', '广东', 'plans').source, 'filing-广东')
  assert.equal(release('2011', '河南', 'plans').schools, 105)
  assert.equal(assess({ year: '2010' }).gini, null)
  assert.equal(assess({ year: '2012' }).benchmark, 'graduates')
  assert.equal(assess({ year: '2012' }).rows.length, 2)
  assert.equal(assess({ year: '2014' }).benchmark, 'seniors')
  assert.ok(interval({}, '2011', '2015').every((run) => run.rows.length === 2))
  assert.throws(() => interval({}, '2012', '2025'), RangeError)
  assert.deepEqual(
    ['2010', '2011', '2012'].map((y) =>
      regions.reduce((n, k) => n + graduateCount(y, k), 0),
    ),
    [7944335, 7877401, 7915046],
  )
})
test('13 university reports have valid indicators and reproduce published subtotals', () => {
  assert.equal(pairs.length, 13)
  assert.equal(reportPairs().length, 370)
  for (const r of pairs) {
    const { plans, admits, records } = reportStats(r)
    assert.ok(r.url.startsWith('https://'))
    assert.ok(records.every((v) => regions.includes(v.key)))
    for (const run of [plans, admits]) {
      assert.ok(run.d >= 0 && run.d <= 1)
      assert.ok(run.gini >= 0 && run.gini <= 1)
    }
    if (r.name === '海南大学')
      assert.deepEqual([plans.seats, admits.seats], [6246, 6350])
    if (r.name === '苏州大学')
      assert.deepEqual([plans.seats, admits.seats], [6256, 6690])
  }
})
test('Each supplemental label has at most one observation per year, province and measure', () => {
  assert.equal(directorySize, 159591)
  assert.equal(directoryNames.length, 4786)
  assert.ok(!directoryNames.includes('清华大学'))
  for (const name of directoryNames) {
    const rows = extraRows(name)
    assert.ok(
      rows.every(
        (v) =>
          v.count > 0 &&
          regions.includes(v.key) &&
          v.urls.every((u) => u.startsWith('https://')),
      ),
    )
    assert.equal(
      new Set(rows.map((v) => [v.year, v.key, v.metric].join('/'))).size,
      rows.length,
    )
  }
})
test('Programme-level records remain separate and the four affected school counts stay withheld', () => {
  const checks = reconciliation().slice(1)
  assert.equal(checks.length, 4038)
  assert.deepEqual(
    ['agrees', 'partial', 'programme-only', 'withheld'].map(
      (s) => checks.filter((r) => r[5] === s).length,
    ),
    [2717, 906, 411, 4],
  )
  const cells = schoolRecords()
    .slice(1)
    .filter((r) => r.at(-1))
  assert.equal(cells.length, 4)
  for (const r of cells) {
    assert.equal(r[7], null)
    assert.ok(
      checks.some(
        (c) =>
          c[5] === 'withheld' &&
          c[0] === r[0] &&
          c[1] === r[1] &&
          c[2] === r[2],
      ),
    )
  }
})
