import test from 'node:test'
import assert from 'node:assert/strict'
import {
  graduate,
  programmeStats,
  programmeMeasures,
  schoolsPG,
} from '../src/research.js'
import {
  local,
  municipalCsv,
  siteCsv,
  sexEligibility,
  eligibilityCsv,
} from '../src/expanded.js'
import schoolPins from '../data/school-inputs.json' with { type: 'json' }
import provincialPins from '../data/regional-inputs.json' with { type: 'json' }
const sum = (rs, i) => rs.reduce((n, r) => n + (r[i] ?? 0), 0)
test('Public report totals, routes and comparison populations', () => {
  let reports = 0,
    rows = 0
  for (const [k, tab] of Object.entries(schoolPins)) {
    assert.ok(schoolsPG[k])
    for (const [y, pin] of Object.entries(tab)) {
      const r = graduate[k][y]
      assert.equal(r.url, pin.url)
      assert.ok(new URL(r.url).hostname.endsWith('.edu.cn'))
      assert.deepEqual(
        [
          r.rows.length,
          ...[3, 4, 5, 6, 7, 8, 9, 11, 12].map((i) =>
            r.rows.some((v) => v[i] != null) ? sum(r.rows, i) : null,
          ),
        ],
        pin.counts,
      )
      rows += r.rows.length
      reports++
      for (const measure of programmeMeasures(k, y)) {
        const z = programmeStats(k, y, measure)
        assert.ok(z.rows.length > 1 && z.seats && z.population, k + y + measure)
        assert.ok(z.d >= 0 && z.d <= 1 && z.gini >= 0 && z.gini <= 1)
        if (
          [
            'recommended',
            'transfer',
            'partTime',
            'aboveLine',
            'firstChoice',
          ].includes(measure)
        ) {
          assert.ok(
            z.rows.every((v) => v.count <= v.base),
            k + y + measure,
          )
        }
      }
    }
  }
  assert.deepEqual(
    [Object.keys(schoolPins).length, reports, rows],
    [26, 98, 12019],
  )
  const a = programmeStats('whu', 2024, 'recommended')
  assert.deepEqual(
    [a.demand, a.admissions, a.seats, a.population],
    [19171, 6702, 3057, 6702],
  )
  assert.deepEqual(
    graduate.cufe[2025].rows.reduce((s, r) => s + (r[6] || 0), 0),
    2146,
  )
  assert.equal(Object.keys(graduate.cumt).length, 15)
  assert.equal(Object.keys(graduate.shisu).length, 16)
})
test('Missing fields stay unavailable and ambiguous sources do not enter route indices', () => {
  for (const measure of ['recommended', 'exam'])
    assert.ok(
      !programmeStats('shisu', 2013, measure).rows.some(
        (v) => v.key === '125100',
      ),
    )
  for (const measure of ['recommended', 'firstChoice', 'transfer'])
    assert.ok(
      !programmeStats('cumt', 2026, measure).rows.some((v) =>
        ['081901', '085705'].includes(v.key),
      ),
    )
  assert.equal(graduate.nku[2022], undefined)
  assert.equal(graduate.sit[2022], undefined)
  const intake = programmeStats('njmu', 2024, 'size')
  assert.equal(intake.demand, null)
  assert.equal(intake.seats, 2061)
  assert.equal(
    intake.population,
    new Set(graduate.njmu[2024].rows.map((v) => v[0])).size,
  )
  assert.equal(programmeStats('ustb', 2024, 'demandSize').admissions, null)
  assert.equal(programmeStats('ustb', 2024, 'demandSize').seats, 12661)
  assert.equal(programmeStats('nchu', 2025, 'examSize').admissions, 1576)
})
test('Geographic partitions and employer totals match reviewed recruitment workbooks', () => {
  let cycles = 0,
    posts = 0,
    hires = 0
  for (const [p, tab] of Object.entries(provincialPins)) {
    for (const [y, pin] of Object.entries(tab)) {
      const r = local[p][y]
      assert.equal(r.page, pin.page)
      assert.deepEqual(
        [sum(r.rows, 1), sum(r.rows, 2)],
        [pin.listings, pin.places],
      )
      cycles++
      posts += pin.listings
      hires += pin.places
      for (let i = 1; i <= 5; i++) {
        if (r.sites) assert.equal(sum(r.sites, i), sum(r.rows, i))
        if (r.cities)
          assert.equal(
            sum(r.cities, i) + r.outsideCities[i - 1],
            sum(r.rows, i),
          )
      }
      if (r.eligibility) {
        assert.equal(sexEligibility(r.eligibility).total, pin.places)
        for (const city of r.cities || [])
          assert.equal(
            sexEligibility(r.eligibility.filter((row) => row[0] === city[0]))
              .total,
            city[2],
          )
      }
    }
  }
  assert.deepEqual([cycles, posts, hires], [30, 104455, 150574])
  assert.equal(municipalCsv().length, 495)
  assert.equal(municipalCsv(['贵州'])[1].at(-1), 'exam_district')
  assert.equal(siteCsv().length, 503)
  assert.equal(eligibilityCsv().length, 156)
  const hn = sexEligibility(local.湖南['2026'].eligibility)
  assert.deepEqual(
    [hn.total, hn.open, hn.male, hn.female, hn.men, hn.women],
    [10198, 5033, 3328, 1837, 8361, 6870],
  )
  assert.equal(hn.gap.toFixed(2), '14.62')
})
