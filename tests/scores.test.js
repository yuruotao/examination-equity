import test from 'node:test'
import assert from 'node:assert/strict'
import {
  archive,
  cycles,
  compare,
  bandAt,
  lookup,
  scoreRows,
  ranks,
} from '../src/scores.js'
import geo from '../data/boundaries.json' with { type: 'json' }
import { names } from '../src/analysis.js'

test('geographic layers and recent paper metadata', () => {
  assert.equal(Object.keys(geo).length, 34)
  assert.equal(Object.values(geo).flatMap((m) => m.cities).length, 372)
  for (const key of Object.keys(names)) {
    assert.ok(geo[key].path.startsWith('M') && geo[key].cities.length >= 1)
    assert.ok(geo[key].box.every(Number.isFinite))
  }
  assert.equal(geo.山东.cities.length, 16)
  assert.ok(geo.海南.offshore)
  for (const year of cycles) {
    const regions = archive[year]
    assert.deepEqual(Object.keys(regions).sort(), Object.keys(names).sort())
    if (+year < 2024) continue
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
        if (!series) continue
        const { bands, url } = series
        assert.match(
          url,
          /^https:\/\/(edu\.sina\.com\.cn|gaokao\.eol\.cn|www\.gkzxw\.com|huggingface\.co|www\.gaosan5\.com|aisou\.yydl\.com|www\.sdzk\.cn|www\.shmeea\.edu\.cn|www\.hbfs\.edu\.cn|www\.hualixy\.edu\.cn)\//,
        )
        tables++
        assert.ok(
          bands.length >
            (year === '2010' && region === '广东'
              ? 74
              : year === '2017' && ['广东', '云南'].includes(region)
                ? 85
                : 150),
        )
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
    if (+year >= 2024) assert.equal(tables, 54)
    else if (+year >= 2021) assert.equal(tables, 52)
    else if (+year < 2017)
      assert.equal(tables, ['2010', '2016'].includes(year) ? 4 : 2)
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

test('archival scores retain grouped tails, gaps and unknown paper metadata', () => {
  assert.equal(cycles.at(-1), '2006')
  assert.equal(lookup(archive[2006].广西.tracks.理科.bands, 600).total, 1895)
  assert.equal(archive[2006].北京.paper, null)
  assert.equal(lookup(archive[2017].广东.tracks.理科.bands, 600).hi, 604)
  assert.equal(lookup(archive[2023].湖南.tracks.历史类.bands, 99), null)
  assert.equal(lookup(archive[2022].云南.tracks.文科.bands, 191).lo, 190)
  const counts = cycles.map(
    (y) =>
      Object.values(archive[y]).filter((m) =>
        Object.values(m.tracks).some(Boolean),
      ).length,
  )
  assert.deepEqual(counts.slice(0, 10), [30, 30, 30, 29, 29, 29, 19, 14, 12, 9])
})
test('Shandong upper intervals are counted once and lower publication thresholds stay missing', () => {
  const b = archive[2018].山东.tracks.理科.bands
  assert.deepEqual(lookup(b, 750), {
    lo: 695,
    hi: 750,
    count: 41,
    total: 41,
    first: 1,
  })
  assert.equal(lookup(b, 694).count, 11)
  assert.equal(lookup(b, 694).total, 52)
  assert.equal(lookup(b, 179), null)
  assert.equal(lookup(archive[2017].山东.tracks.文科.bands, 651).count, 22)
  assert.equal(lookup(archive[2020].山东.tracks.综合.bands, 150).total, 524825)
  assert.equal(lookup(archive[2021].山东.tracks.综合.bands, 149), null)
  assert.equal(lookup(archive[2022].山东.tracks.综合.bands, 150).total, 594771)
})
