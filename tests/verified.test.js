import test from 'node:test'
import assert from 'node:assert/strict'
import {
  graduate,
  programmeStats,
  programmeMeasures,
  programmesCsv,
  schoolsPG,
} from '../src/research.js'
import supplement from '../data/verified-graduate.json' with { type: 'json' }

test('New reports have rectangular source exports and only supported measures', () => {
  assert.equal(Object.keys(supplement).length, 6)
  const csv = programmesCsv()
  assert.ok(
    csv
      .slice(1)
      .every(
        (r) => r.length === csv[0].length && r.at(-1).startsWith('https://'),
      ),
  )
  for (const [school, tab] of Object.entries(supplement)) {
    assert.ok(schoolsPG[school])
    for (const [year, r] of Object.entries(tab)) {
      assert.equal(graduate[school][year], r)
      assert.equal(
        new Set(r.rows.map((row) => JSON.stringify(row.slice(0, 3)))).size,
        r.rows.length,
      )
      for (const metric of programmeMeasures(school, year)) {
        const s = programmeStats(school, year, metric)
        assert.ok(
          s.rows.length > 1 && s.d > 0 && s.d <= 1 && s.gini > 0 && s.gini <= 1,
        )
        assert.ok(s.seats > 0 && s.population > 0)
      }
    }
  }
})
test('Applications without admissions compare study mode alone', () => {
  const s = programmeStats('hznu', 2023, 'partTime')
  assert.deepEqual(
    [s.demand, s.population, s.seats, s.partTime, s.admissions],
    [13922, 13922, 689, 689, null],
  )
  for (const [y, v] of Object.entries(graduate.scnu)) {
    assert.deepEqual(programmeMeasures('scnu', y), ['partTime'])
    assert.equal(v.scope, +y >= 2025 ? 'modeConfirmed' : 'modeApplications')
    assert.ok(
      v.rows.every((r) => r[4] === null && (r[11] === 0 || r[11] === r[3])),
    )
  }
})
test('Keep first-choice applicants separate from actual first-choice attendees', () => {
  for (const [y, scope, n, h] of [
    [2024, 'first', 22720, 3179],
    [2025, 'firstExam', 15308, 3311],
  ]) {
    const s = programmeStats('ecnu', y, 'firstChoice')
    assert.deepEqual(
      [s.report.scope, s.demand, s.admissions, s.seats],
      [scope, n, h, h],
    )
    assert.ok(s.report.rows.every((r) => r[4] === null && r[7] <= r[3]))
    assert.deepEqual(programmeMeasures('ecnu', y), ['firstChoice'])
  }
  assert.throws(() => programmeStats('dhu', 2024, 'firstChoice'))
})
test('Incomplete intake categories and uncoded groups do not invent totals or codes', () => {
  assert.equal(programmeStats('ujs', 2026, 'exam').admissions, 4415)
  assert.equal(programmeStats('dhu', 2025, 'recommended').seats, 780)
  assert.equal(programmeStats('ymu', 2025, 'admissions').records.length, 94)
  assert.ok(
    programmesCsv(['ymu'], [2025])
      .slice(1)
      .every((r) => r[3] === null),
  )
})
