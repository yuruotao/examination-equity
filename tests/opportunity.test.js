import test from 'node:test'
import assert from 'node:assert/strict'
import { names, data } from '../src/analysis.js'
import {
  distribution,
  equity,
  schools,
  plans,
  printedTotals,
  study,
  tiers,
  links,
  paired,
  classify,
  batch,
  total,
  comparisons,
  datasets,
} from '../src/opportunity.js'
const close = (v, target) =>
  assert.ok(Math.abs(v - target) < 1e-9 + Math.abs(target)*1e-14, v + ' vs ' + target)
const sum = (rows, key) => total(rows.map((x) => x[key]))
test('equal allocation, unequal populations, zero cells and missing cells', () => {
  const rows = [
    { key: 'a', base: 3, count: 6 },
    { key: 'b', base: 1, count: 2 },
  ]
  const proportional = distribution(rows)
  assert.equal(proportional.d, 0)
  assert.equal(proportional.gini, 0)
  rows[0].count = 0
  const extreme = distribution(rows)
  assert.equal(extreme.d, 0.75)
  assert.equal(extreme.gini, 0.75)
  assert.equal(extreme.rows[0].ratio, 0)
  assert.equal(extreme.rows[1].ratio, 4)
  assert.throws(() => distribution([...rows, rows[1]]))
  for (const val of [-1, null, undefined, NaN])
    assert.throws(() =>
      distribution([
        { key: 'b', base: 2, count: 1 },
        { key: 'a', base: 1, count: val },
      ]),
    )
  assert.throws(() => distribution([{ key: 'a', base: 0, count: 2 }]))
  assert.throws(() => distribution([{ key: 'a', base: 2, count: 0 }]))
})
test('31 provincial allocations reconcile with the school table except the documented Jilin summary', () => {
  assert.equal(tiers['985'].length, 39)
  assert.equal(tiers['211'].length, 112)
  assert.ok(tiers['985'].every((s) => tiers['211'].includes(s)))
  assert.equal(new Set(schools).size, 32)
  assert.ok(schools.every((s) => classify(s) === '985'))
  assert.deepEqual(Object.keys(plans), Object.keys(names))
  for (const [k, v] of Object.entries(plans)) {
    assert.equal(v.length, 32)
    assert.equal(total(v), printedTotals[k] - (k === '吉林' ? 500 : 0))
  }
  assert.equal(plans.吉林[schools.indexOf('吉林大学')], 2040)
  assert.equal(plans.广东[schools.indexOf('哈尔滨工业大学')], 438)
  const summary = equity()
  assert.equal(summary.seats, 156065)
  assert.equal(summary.population, 8604097)
  close(summary.d, 0.13306665915490215)
  close(summary.gini, 0.17912656496732457)
  assert.equal(summary.rows.find((r) => r.key === '北京').count, 2509)
})
test('research series is separate, nested and benchmarked against its own coverage', () => {
  assert.equal(Object.keys(study).length, 31)
  for (const r of Object.values(study)) {
    assert.ok(
      r.candidates >= r.undergrad &&
        r.undergrad >= r.all211 &&
        r.all211 >= r.p985,
    )
  }
  assert.equal(equity('p985', 'candidates').population, 12667000)
  assert.equal(
    data.college[2024] - equity('p985', 'candidates').population,
    753000,
  )
  assert.equal(equity('p985', 'undergrad').population, 4663113)
  assert.equal(equity('p985').seats, 191178)
  assert.equal(equity('all211').seats, 562793)
  assert.equal(equity('only211').seats, 562793 - 191178)
  assert.throws(() => equity('plans', 'candidates'))
  assert.throws(() => equity('plans', 'graduates', '北京大学'))
  assert.throws(() => equity('undergrad', 'undergrad'))
})
test('44 comparisons reconcile and Gini agrees with the Lorenz trapezoid formula', () => {
  const series = comparisons()
  assert.equal(series.length, 44)
  for (const { rows, d, gini, seats } of series) {
    assert.equal(rows.length, 31)
    close(sum(rows, 'gap'), 0)
    close(sum(rows, 'expected'), seats)
    close(sum(rows, 'contribution'), d)
    close(
      sum(
        rows.filter((r) => r.gap > 0),
        'gap',
      ) / seats,
      d,
    )
    let area = 0,
      cum = 0
    for (const r of rows.slice().sort((a, b) => a.ratio - b.ratio)) {
      area += r.weight * (2 * cum + r.share)
      cum += r.share
    }
    close(1 - area, gini)
  }
})
test('batch categories, actual counts and exports preserve units and scope', () => {
  assert.equal(classify('福州大学至诚学院'), 'other')
  assert.equal(classify('北京大学医学部'), '985')
  assert.equal(classify('北京邮电大学(宏福校区)'), '211')
  assert.equal(classify('空军军医大学'), '211')
  assert.equal(classify('北京师范大学-香港浸会大学联合国际学院'), 'other')
  assert.equal(batch.length, 870)
  assert.equal(sum(batch, 'plan'), 66762)
  assert.equal(sum(batch, 'filed'), 65352)
  assert.equal(new Set(batch.map((r) => r.school)).size, 283)
  assert.equal(new Set(paired.map((r) => r.id + r.key)).size, 96)
  assert.equal(new Set(paired.map((r) => r.key)).size, 31)
  for (const [id, [plan, actual]] of Object.entries({
    bdic: [396, 400],
    xa: [2865, 2888],
    ha: [1532, 1531],
    fj: [2802, 2800],
  })) {
    const reports = paired.filter((r) => r.id === id)
    assert.equal(sum(reports, 'plan'), plan)
    assert.equal(sum(reports, 'actual'), actual)
    assert.ok(links[id].startsWith('https://'))
  }
  for (const [k, n] of Object.entries({
    equity: 1364,
    'shaanxi-2024': 870,
    'plans-2023': 992,
    'study-2024': 31,
    'intakes-2024': 96,
  })) {
    const [header, ...rows] = datasets[k]()
    assert.equal(rows.length, n)
    assert.ok(
      rows.every(
        (r) => r.length === header.length && r.every((v) => v != null),
      ),
    )
  }
})
