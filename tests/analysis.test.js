import test from 'node:test'
import assert from 'node:assert/strict'
import {
  analyze,
  rank,
  data,
  exams,
  names,
  years,
  sources,
  legacy,
} from '../src/analysis.js'
test('provenance and consistent cycles', () => {
  for (const k of [...exams, 'plans', 'regional']) {
    assert.deepEqual(
      Object.keys(data[k]).sort(),
      Object.keys(sources[k]).sort(),
    )
    for (const x of Object.values(sources[k])) {
      for (const url of typeof x === 'string' ? [x] : Object.values(x))
        assert.match(url, /^https:\/\/[\w.]+\.gov\.cn\//)
    }
  }
  for (const k of exams)
    for (const [y, n] of Object.entries(data[k])) {
      assert.ok(Number.isInteger(n) && n > 0)
      if (y !== '2020') assert.ok(data[k][y - 1] > 0)
    }
})
test('regional ratios use national totals and correct counts', () => {
  const c = analyze('college', '2024'),
    g = analyze('graduate', '2024')
  assert.equal(c.national, (100 * 4899652) / 8909891)
  assert.equal(g.national, (100 * 1185664) / 5119577)
  assert.equal(c.rows[0].key, '山西')
  assert.equal(g.rows.find((r) => r.key === '北京').count, 130369)
  for (const y of years) {
    for (const exam of exams.slice(0, 2))
      for (const metric of ['capacity', 'gender']) {
        const { rows } = analyze(exam, y, metric)
        assert.deepEqual(
          rows.map((r) => r.key).sort(),
          Object.keys(names).sort(),
        )
        for (const [i, r] of rows.entries()) {
          assert.equal(r.rate, (100 * r.count) / r.denominator)
          assert.ok(Number.isFinite(r.gap))
          if (i) assert.ok(Math.abs(r.gap) >= Math.abs(rows[i - 1].gap))
          if (metric === 'gender') assert.ok(r.rate < 100 && r.base < 100)
        }
      }
  }
})
test('ties share ranks, negative and positive gaps compare by absolute value', () => {
  assert.deepEqual(
    rank([{ x: -3 }, { x: 1 }, { x: -1 }], (r) => Math.abs(r.x)).map(
      (r) => r.rank,
    ),
    [1, 1, 3],
  )
})
test('recruitment metrics are kept distinct', () => {
  const all = analyze('civil', null, 'reserved').rows
  const recent = all.find((r) => r.key === '2027')
  assert.equal(recent.rate, (100 * 24600) / 35700)
  assert.equal(recent.pressure, 2704000 / 35700)
  for (const r of all) assert.ok(r.count > r.total && r.total >= r.recent)
  assert.equal(analyze('civil', null, 'pressure').rows[0].key, '2023')
})
test('no candidate fields and no small outcome groups in local research', () => {
  for (const row of legacy) {
    assert.deepEqual(
      Object.keys(row).sort(),
      'zh en year n admitted written retest pairedWritten pairedN'
        .split(' ')
        .sort(),
    )
    assert.ok(
      row.n >= 100 && Math.min(row.n - row.admitted, row.admitted) >= 20,
    )
    if (row.retest != null) assert.ok(row.pairedN >= row.n * 0.9)
  }
})
