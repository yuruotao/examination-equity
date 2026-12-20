import data from '../data/snapshot.json' with { type: 'json' }
import sources from '../data/sources.json' with { type: 'json' }
import legacy from '../data/legacy.json' with { type: 'json' }
export { data, sources, legacy }
export const exams = ['college', 'graduate', 'civil']
export const years = Object.keys(data.regional).sort().reverse()
export const genderYears = years.filter((y) =>
  Object.values(data.regional[y]).every((r) => Number.isInteger(r.bachelorF)),
)
export const names = Object.fromEntries(
  '北京:Beijing 天津:Tianjin 河北:Hebei 山西:Shanxi 内蒙古:Inner_Mongolia 辽宁:Liaoning 吉林:Jilin 黑龙江:Heilongjiang 上海:Shanghai 江苏:Jiangsu 浙江:Zhejiang 安徽:Anhui 福建:Fujian 江西:Jiangxi 山东:Shandong 河南:Henan 湖北:Hubei 湖南:Hunan 广东:Guangdong 广西:Guangxi 海南:Hainan 重庆:Chongqing 四川:Sichuan 贵州:Guizhou 云南:Yunnan 西藏:Xizang 陕西:Shaanxi 甘肃:Gansu 青海:Qinghai 宁夏:Ningxia 新疆:Xinjiang'
    .split(' ')
    .map((p) => p.replace('_', ' ').split(':')),
)
export function rank(rows, score) {
  const sorted = rows.slice().sort((a, b) => score(a) - score(b))
  let rank = 1
  return sorted.map((r, i) => {
    if (i && score(r) !== score(sorted[i - 1])) rank = i + 1
    return { ...r, rank }
  })
}
export function analyze(exam, year, metric = 'capacity', reverse = false) {
  const dir = reverse ? -1 : 1
  if (exam === 'civil') {
    const rows = Object.entries(data.plans).map(([key, p]) => ({
      key,
      ...p,
      count: data.civil[key],
      rate: (100 * p.recent) / p.total,
      pressure: data.civil[key] / p.total,
    }))
    return {
      rows: rank(
        rows,
        (r) => dir * (metric === 'pressure' ? r.pressure : -r.rate),
      ),
    }
  }
  const college = exam === 'college'
  if (metric === 'gender' && !genderYears.includes(String(year)))
    throw new RangeError('No separate female undergraduate count')
  const group = data.regional[year]
  const a = college ? 'bachelorNew' : 'masterNew',
    b = college ? 'highGrads' : 'bachelorGrads'
  const f = college ? 'bachelor' : 'postgrad',
    g = college ? 'high' : 'bachelor'
  const totals = Object.values(group)
  const entrants = totals.reduce((n, r) => n + r[a], 0)
  const graduates = totals.reduce((n, r) => n + r[b], 0)
  const rows = Object.entries(group).map(([key, r]) => {
    // Relative concentration is the region's share of national entrants
    // divided by its share of graduates. Neither population is a subset.
    const entrantShare = (100 * r[a]) / entrants
    const graduateShare = (100 * r[b]) / graduates
    const rate =
      metric === 'gender'
        ? (100 * r[f + 'F']) / r[f]
        : entrantShare / graduateShare
    const base = metric === 'gender' ? (100 * r[g + 'F']) / r[g] : 1
    const gap = rate - base
    return {
      key,
      entrantShare,
      graduateShare,
      rate,
      base,
      gap,
      count: metric === 'gender' ? r[f + 'F'] : r[a],
      denominator: metric === 'gender' ? r[f] : r[b],
    }
  })
  return { rows: rank(rows, (r) => dir * Math.abs(r.gap)), entrants, graduates }
}
export const number = (x) => x.toLocaleString('en-US')
export const signed = (x, d = 1) =>
  (x < 0 ? '−' : x > 0 ? '+' : '') + Math.abs(x).toFixed(d)
export function download(rows, name) {
  const csv = rows
    .map((row) =>
      row
        .map((v) => '"' + String(v ?? '').replaceAll('"', '""') + '"')
        .join(','),
    )
    .join('\r\n')
  const url = URL.createObjectURL(
    new Blob(['\uFEFF', csv], { type: 'text/csv;charset=utf-8' }),
  )
  const a = document.createElement('a')
  a.href = url
  a.download = name + '.csv'
  a.click()
  setTimeout(() => URL.revokeObjectURL(url), 1000)
}
