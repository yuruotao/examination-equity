import test from 'node:test'
import assert from 'node:assert/strict'
import {
  archive,
  cycles,
  tiles,
  compare,
  bandAt,
  lookup,
  scoreRows,
  ranks,
} from '../src/scores.js'
import { names } from '../src/analysis.js'

test('31 distinct tiles and complete paper metadata each year', () => {
  assert.equal(tiles.length, 31)
  assert.deepEqual(tiles.map((t) => t[0]).sort(), Object.keys(names).sort())
  for (const year of cycles) {
    const regions = archive[year]
    assert.deepEqual(Object.keys(regions).sort(), Object.keys(names).sort())
    assert.equal(
      Object.values(regions).filter((m) => m.paper === 'I').length,
      11,
    )
    assert.equal(regions.上海.max, 660)
    assert.equal(regions.海南.max, 900)
    assert.equal(regions.西藏.tracks.理科, null)
    assert.equal(
      Object.values(regions).filter((m) =>
        Object.values(m.tracks).some(Boolean),
      ).length,
      30,
    )
  }
  assert.equal(archive[2024].四川.paper, '甲')
  assert.equal(archive[2024].河南.mode, '3+综合')
  assert.equal(archive[2025].河南.mode, '3+1+2')
  assert.equal(archive[2024].西藏.paper, '混合')
  assert.equal(archive[2025].西藏.paper, 'II')
})

test('all score rows are disjoint, ordered, traced and consistent', () => {
  for (const year of cycles) {
    let tables = 0
    for (const [region, r] of Object.entries(archive[year])) {
      for (const [track, series] of Object.entries(r.tracks)) {
        if (region === '西藏') continue
        const { bands, url } = series
        assert.match(
          url,
          /^https:\/\/(huggingface\.co|www\.gaosan5\.com|aisou\.yydl\.com)\//,
        )
        tables++
        assert.ok(bands.length > 150)
        let last = r.max + 1,
          prev = 0
        for (let i = 0; i < bands.length; i++) {
          const { lo, hi, count, total, first } = bandAt(bands, i)
          assert.ok(bands[i].every(Number.isSafeInteger))
          assert.ok(0 <= lo && lo <= hi && hi < last)
          assert.ok(count >= 0 && total === prev + count)
          assert.equal(first, count ? prev + 1 : null)
          prev = total
          last = lo
        }
        assert.equal(scoreRows(year, region, track).length, bands.length)
      }
    }
    assert.equal(tables, 54)
  }
})
test('reported benchmark counts and tie endpoints', () => {
  for (const [y, r, t, s, n, cum] of [
    [2025, '北京', '综合', 692, 27, 228],
    [2026, '江苏', '物理类', 600, 896, 35398],
    [2026, '广东', '物理类', 600, 910, 30891],
    [2026, '青海', '物理类', 600, 17, 484],
    [2026, '新疆', '理科', 600, 74, 3450],
    [2024, '新疆', '理科', 600, 23, 560],
    [2025, '山西', '历史类', 600, 83, 1918],
  ]) {
    const b = lookup(archive[y][r].tracks[t].bands, s)
    assert.deepEqual(b, {
      lo: s,
      hi: s,
      count: n,
      total: cum,
      first: cum - n + 1,
    })
  }
  assert.equal(
    ranks(lookup(archive[2026].江苏.tracks.物理类.bands, 600)),
    '34,503–35,398',
  )
})
test('exact thresholds only, respecting paper, scale, missing and zero counts', () => {
  const options = {
    year: '2026',
    region: '江苏',
    track: '物理类',
    score: 600,
    metric: 'score',
  }
  const value = (key, extra = {}) =>
    compare({ ...options, ...extra }).find((r) => r.key === key)
  assert.equal(value('江苏').value, 35398)
  assert.equal(value('北京').reason, 'track')
  assert.equal(value('四川', { samePaper: true }).reason, 'paper')
  assert.equal(value('上海', { region: '北京', track: '综合' }).reason, 'scale')
  assert.equal(
    value('西藏', { region: '新疆', track: '理科' }).reason,
    'missing',
  )
  assert.equal(value('江苏', { score: 700 }).reason, 'grouped')
  assert.equal(value('江苏', { score: 689 }).value, 110)
  assert.equal(value('江苏', { score: 1 }).reason, 'outside')
  assert.equal(
    lookup(
      [
        [602, 650, 14],
        [601, 601, 14],
      ],
      601,
    ).first,
    null,
  )
  assert.equal(lookup([[600, 600, 10]], 599), null)
  assert.equal(lookup([[600, 600, 10]], 600.5), null)
  assert.equal(lookup(archive[2025].新疆.tracks.理科.bands, 664), null)
})
