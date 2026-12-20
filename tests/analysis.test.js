import test from 'node:test'
import assert from 'node:assert/strict'
import {
  analyze,
  rank,
  data,
  exams,
  names,
  years,
  genderYears,
  sources,
  legacy,
} from '../src/analysis.js'
test('provenance and consistent cycles', () => {
  for (const k of [...exams, 'plans', 'regional']) {
    assert.deepEqual(
      Object.keys(data[k]).sort(),
      Object.keys(sources[k]).sort(),
    )
    for (const [year, x] of Object.entries(sources[k])) {
      if (k === 'graduate' && +year < 2020) {
        assert.equal(
          x,
          +year <= 2015
            ? 'https://kaoyan.eol.cn/nnews/201505/t20150511_1257440.shtml'
            : 'https://yzst.chsi.com.cn/yzzt/fxbg2019',
        )
        continue
      }
      if (k === 'civil' && +year < 2019) {
        assert.equal(
          x,
          'https://edu.sina.com.cn/official/2017-10-18/doc-ifymvuyt3948469.shtml',
        )
        continue
      }
      if (k === 'college' && +year < 2017) {
        assert.equal(x, 'https://www.gaokao.com/e/20190325/5c988a0a5dc5a.shtml')
        continue
      }
      for (const url of typeof x === 'string' ? [x] : Object.values(x))
        assert.match(url, /^https:\/\/[\w.]+\.gov\.cn\//)
    }
  }
  for (const k of exams)
    for (const [y, n] of Object.entries(data[k])) {
      assert.ok(Number.isInteger(n) && n > 0)
      if (y !== (k === 'civil' ? '2003' : '2000')) assert.ok(data[k][y - 1] > 0)
    }
})
test('regional ratios use national totals and correct counts', () => {
  const c = analyze('college', '2024'),
    g = analyze('graduate', '2024')
  assert.deepEqual([c.entrants, c.graduates], [4899652, 8909891])
  assert.deepEqual([g.entrants, g.graduates], [1185664, 5119577])
  assert.equal(c.rows[0].key, '山西')
  assert.equal(g.rows.find((r) => r.key === '北京').count, 130369)
  for (const y of years) {
    for (const exam of exams.slice(0, 2))
      for (const metric of ['capacity', 'gender']) {
        if (metric === 'gender' && !genderYears.includes(y)) {
          assert.throws(() => analyze(exam, y, metric), RangeError)
          continue
        }
        const { rows } = analyze(exam, y, metric)
        assert.deepEqual(
          rows.map((r) => r.key).sort(),
          Object.keys(names).sort(),
        )
        for (const [i, r] of rows.entries()) {
          if (metric === 'gender')
            assert.equal(r.rate, (100 * r.count) / r.denominator)
          else {
            assert.equal(r.base, 1)
            const all = rows.reduce((n, a) => n + a.count, 0),
              grads = rows.reduce((n, a) => n + a.denominator, 0)
            assert.equal(r.entrantShare, (100 * r.count) / all)
            assert.equal(r.graduateShare, (100 * r.denominator) / grads)
            assert.equal(r.rate, r.entrantShare / r.graduateShare)
          }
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

test('Beijing compares geography and prevents unsupported historical gender splits', () => {
  assert.equal(data.college[2000], 3750000)
  assert.deepEqual(
    years.slice(-12),
    Array.from({ length: 12 }, (_, i) => String(2024 - i)),
  )
  assert.deepEqual(genderYears.slice(-4), ['2024', '2023', '2022', '2021'])
  for (const [exam, entrants, grads, multiple] of [
    ['college', 149282, 59988, '4.53'],
    ['graduate', 130369, 135261, '4.16'],
  ]) {
    const b = analyze(exam, '2024').rows.find((x) => x.key === '北京')
    assert.equal(b.count, entrants)
    assert.equal(b.denominator, grads)
    assert.equal(b.rate.toFixed(2), multiple)
  }
})
