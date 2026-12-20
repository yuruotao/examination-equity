import { test } from 'node:test'
import assert from 'node:assert/strict'
import {
  civil,
  cities,
  provinces,
  geography,
  graduate,
  programmeStats,
  jobValues,
  jobMetrics,
  districtRows,
  areaCsv,
  programmesCsv,
  fineCsv,
  equityCsv,
} from '../src/research.js'
import { fields, disciplineStats, disciplineCsv } from '../src/disciplines.js'
import { data } from '../src/analysis.js'
import { reports, reportCsv } from '../src/reports.js'
const sum = (items, f) => items.reduce((s, x) => s + f(x), 0)
const close = (a, b) => assert.ok(Math.abs(a - b) < 1e-9, [a, b].join(' vs '))
test('Research series preserve the different units across all three exams', () => {
  assert.equal(data.graduate['2000'], 392000)
  assert.equal(data.civil['2003'], 87609)
  assert.equal(data.civil['2019'], 920000)
  const d = geography({ year: '2024', exam: 'graduate' })
  assert.equal(d.seats, 1185664)
  assert.equal(d.population, 5119577)
  close(d.gini, 0.27298787910191935)
  for (const y in data.regional)
    for (const r of Object.values(data.regional[y])) {
      assert.equal(r.masterNew + r.doctorNew, r.pgNew)
      assert.equal(r.master + r.doctor, r.postgrad)
      assert.ok(r.pgNewF <= r.pgNew)
    }
})
test('Every civil cycle reconciles from the province totals. District and city subsets never exceed parent totals', () => {
  assert.equal(cities.length, 367)
  assert.equal(cities.filter((k) => civil.cities[k][2]).length, 357)
  assert.equal(provinces.length, 31)
  let hires = 0,
    posts = 0,
    exact = 0
  for (const [y, t] of Object.entries(civil.years)) {
    for (const p of provinces) {
      const v = jobValues(y, p)
      hires += v.hires
      posts += v.listings
      const children = cities.filter((k) => civil.cities[k][0] === p)
      for (const [i, k] of jobMetrics.entries()) {
        assert.ok(v[k] <= v.hires)
        assert.ok(sum(children, (c) => t.geo[c]?.[i] || 0) <= v[k])
      }
      assert.ok(
        v.fourConditions <=
          Math.min(
            v.bachelorAllowed,
            v.noExperience,
            v.openService,
            v.openPolitics,
          ),
      )
    }
    const fine = {}
    for (const [code, n] of Object.entries(t.fine)) {
      const city = civil.districts[code][0]
      fine[city] = (fine[city] || 0) + n
      exact += n
      assert.ok(fine[city] <= t.geo[city][1])
    }
  }
  assert.deepEqual([hires, posts, exact], [285825, 150976, 172971])
  assert.ok(districtRows(2027, '370100').length > 0)
})
test('No imputations for province-only jobs, missing census data or single-city inequality', () => {
  const o = { exam: 'civil', year: 2027, level: 'cities' }
  const d = geography(o)
  assert.equal(d.rows.length, 357)
  assert.equal(d.hires, 35691)
  assert.equal(d.assigned, 34771)
  assert.equal(d.noListing, 3)
  assert.equal(geography({ ...o, positive: true }).rows.length, 354)
  assert.equal(
    geography({ ...o, level: 'within', province: '北京' }).gini,
    null,
  )
  assert.equal(
    geography({ ...o, base: 'hires', measure: 'noExperience' }).rows.length,
    354,
  )
  close(d.gini, 0.2647032051165877)
  close(d.split.within + d.split.between, d.split.total)
  const groupD = sum(provinces, (p) => {
    const x = geography({ ...o, level: 'within', province: p })
    return (
      (sum(x.rows, (r) => r.share * Math.log(r.ratio || 1)) * x.seats) / d.seats
    )
  })
  close(d.split.within, groupD)
  close(d.split.fraction, 0.4989416043335215)
})
test('Programme aggregation keeps missing and conflicting cells out of route comparisons', () => {
  assert.equal(programmesCsv().length, 27677)
  assert.equal(Object.keys(graduate.seu).length, 19)
  const s = programmeStats('hdu', 2026, 'firstChoice')
  assert.deepEqual([s.seats, s.population, s.admissions], [2542, 11427, 3190])
  for (const y of ['2022', '2023', '2024', '2025', '2026']) {
    for (const r of graduate.hdu[y].rows) {
      assert.equal(r[4], r[5] + r[7] + r[8])
      assert.ok(r[7] <= r[9] && r[9] <= r[3])
    }
  }
  for (const [y, k] of [
    [2025, '025100'],
    [2026, '085500'],
    [2026, '085801'],
  ]) {
    assert.ok(!programmeStats('seu', y, 'exam').rows.some((r) => r.key === k))
  }
  assert.throws(() => programmeStats('usst', 2022, 'firstChoice'), RangeError)
  assert.equal(
    programmeStats('seu', 2018, 'exam').records.find((r) => r.key === '085208')
      .base,
    null,
  )
  assert.ok(
    programmeStats('hdu', 2026, 'firstChoice', 100).rows.every(
      (r) => r.base >= 100,
    ),
  )
})
test('Ten years of discipline counts reconcile with regional intake and the two sectors', () => {
  for (const [year, d] of Object.entries(fields)) {
    assert.equal(
      d.all.总计[5],
      sum(provinces, (p) => data.regional[year][p].masterNew),
    )
    for (const [k, row] of Object.entries(d.all))
      for (const [i, n] of row.entries()) {
        assert.equal(
          n || 0,
          (d.universities[k][i] || 0) + (d.institutes[k][i] || 0),
        )
      }
    for (const sector of ['all', 'universities', 'institutes'])
      for (const kind of ['masters', 'doctoral']) {
        const a = disciplineStats(year, kind, sector)
        assert.ok(
          a.omitted >= 0 && a.gini >= 0 && a.gini <= 1 && a.d >= 0 && a.d <= 1,
        )
      }
  }
  const d = disciplineStats('2022')
  assert.deepEqual([d.rows.length, d.seats, d.omitted], [12, 1103392, 136])
  close(d.delta, -1.5876815207217287)
})
test('First-section programmes are distinct from rank-only releases in the browser and exports', () => {
  const z = reports.filter((r) => r.scope === 'section')
  assert.equal(z.length, 9)
  const csv = reportCsv(z).slice(1)
  assert.equal(
    sum(csv, (r) => r[9]),
    117558,
  )
  assert.equal(
    sum(csv, (r) => r[6]),
    1186392,
  )
  assert.ok(
    csv.every((r) => r[10] <= r[11] && (r[12] == null || r[12] <= r[13])),
  )
  const sd = reportCsv(reports.filter((r) => r.scope === 'rankOnly')).slice(1)
  assert.equal(
    sum(sd, (r) => r[9]),
    23853,
  )
  assert.ok(sd.every((r) => r[6] === null && r[10] === null))
  for (const a of [
    areaCsv('civil', 'city'),
    areaCsv('graduate'),
    fineCsv(),
    programmesCsv(),
    disciplineCsv(),
    equityCsv([geography({ exam: 'civil', year: 2027 })]),
  ])
    assert.ok(a.every((r) => r.length === a[0].length))
})
