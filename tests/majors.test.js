import test from 'node:test'
import assert from 'node:assert/strict'
import {
  majorRows,
  majorSchools,
  majorCsv,
  offerList,
} from '../src/majorScores.js'
import { graduate, programmesCsv, programmeStats } from '../src/research.js'
import { latest, sourcePair } from '../src/latest.js'
import extra from '../data/paired-history-inputs.json' with { type: 'json' }
import reports from '../data/score-sources.json' with { type: 'json' }
import archive from '../data/university-archive.json' with { type: 'json' }
test('Homepage uses the latest matched regional data and the indicated source per region', () => {
  for (const [exam, year, n, gini] of [
    ['college', '2025', 23, 0.169],
    ['graduate', '2024', 31, 0.273],
    ['civil', '2027', 31, 0.191],
  ]) {
    const s = latest(exam)
    assert.equal(s.year, year)
    assert.equal(s.rows.length, n)
    assert.equal(+s.gini.toFixed(3), gini)
    for (const row of s.rows) {
      assert.ok(Math.abs(row.ratio - row.share / row.weight) < 1e-10)
      for (const url of sourcePair(s, row.key)) assert.match(url, /^https:\/\//)
    }
  }
})
test('Paired summaries retain linked sources and suppress small or one-sided decision samples', () => {
  const sourceUrls = new Set(
    [...Object.values(reports), ...Object.values(extra)].map((r) => r.url),
  )
  assert.equal(sourceUrls.size, 294)
  assert.equal(majorSchools.length, 67)
  assert.equal(majorRows.length, 3034)
  assert.equal(
    majorRows.reduce((a, b) => a + b.n, 0),
    95337,
  )
  assert.equal(majorRows.filter((x) => x.decisions).length, 95)
  const seen = new Set()
  for (const r of majorRows) {
    assert.ok(
      sourceUrls.has(r.url) &&
        r.major &&
        r.n >= 5 &&
        r.shift >= 0 &&
        r.shift <= 100,
    )
    assert.doesNotMatch(
      [r.unit, r.major, r.title, r.code].join(' '),
      /\d{7}|考生编号|身份证|姓名/,
    )
    assert.ok(r.rho == null || Math.abs(r.rho) <= 1)
    const id = [r.url, r.unit, r.code, r.major].join('|')
    assert.ok(!seen.has(id))
    seen.add(id)
    if (r.decisions) {
      assert.ok(!offerList(r))
      assert.ok(r.decisions <= r.n && r.yes >= 5 && r.decisions - r.yes >= 5)
    } else
      for (const k of ['rWritten', 'rRetest', 'yes'])
        assert.equal(r[k], undefined)
  }
  const sample = majorRows.find(
    (x) =>
      x.year === 2023 &&
      x.school === '北京外国语大学' &&
      x.major === '新闻与传播',
  )
  assert.deepEqual(
    [sample.n, sample.decisions, sample.yes, sample.rWritten, sample.rRetest],
    [88, 88, 62, 0.2599, 0.7285],
  )
  assert.ok(majorCsv().every((a) => a.length === 19))
})
test('Expansion respects missing denominators, merged counts and track-specific sources', () => {
  assert.equal(Object.values(archive).flatMap(Object.keys).length, 55)
  assert.equal(
    graduate.njfu[2024].rows.every((r) => r[3] === null),
    true,
  )
  assert.equal(
    graduate.sufe[2022].rows.reduce((a, r) => a + Number(r[3]), 0),
    13306,
  )
  assert.equal(
    graduate.spu[2016].rows.reduce((a, r) => a + Number(r[3]), 0),
    1943,
  )
  assert.equal(
    graduate.njupt[2020].rows.reduce((a, r) => a + Number(r[4]), 0),
    2496,
  )
  assert.equal(graduate.ucass[2025].rows.length, 159)
  const fd = programmesCsv(['fudan'], ['2017']).slice(1)
  assert.equal(new Set(fd.map((r) => r.at(-1))).size, 2)
  for (const [id, years] of Object.entries(archive))
    for (const [y, rep] of Object.entries(years)) {
      assert.match(rep.url, /^https:\/\//)
      for (const metric of rep.measures) {
        const s = programmeStats(id, y, metric)
        assert.ok(
          s.rows.length > 1 && s.gini > 0 && s.gini < 1 && s.d > 0 && s.d < 1,
        )
      }
    }
})
