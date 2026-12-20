import fields from '../data/disciplines.json' with { type: 'json' }
import { compare } from './geography.js'
export { fields }
export const fieldNames = {
  哲学: 'Philosophy',
  经济学: 'Economics',
  法学: 'Law',
  教育学: 'Education',
  文学: 'Literature',
  历史学: 'History',
  理学: 'Science',
  工学: 'Engineering',
  农学: 'Agriculture',
  医学: 'Medicine',
  军事学: 'Military science',
  管理学: 'Management',
  艺术学: 'Arts',
  交叉学科: 'Interdisciplinary studies',
}
export function disciplineStats(year, kind = 'masters', sector = 'all') {
  const table = fields[year],
    pg = table[sector],
    master = kind === 'masters',
    i = master ? 5 : 4
  const records = Object.keys(fieldNames)
    .filter((k) => pg[k])
    .map((key) => ({
      key,
      base: master ? table.ug[key]?.[0] : table.all[key][2],
      count: pg[key][i],
    }))
  const stats = compare(records)
  const women = pg['女性'][i] / pg['总计'][i]
  const previous = master
    ? table.ug['女性'][0] / table.ug['总计'][0]
    : table.all['女性'][2] / table.all['总计'][2]
  return {
    ...stats,
    year,
    kind,
    sector,
    omitted: pg['总计'][i] - stats.seats,
    women,
    previous,
    delta: (women - previous) * 100,
    professional: pg['专业学位'][i] / pg['总计'][i],
  }
}
export function disciplineCsv() {
  const csv = [
    [
      'year',
      'sector',
      'field_or_subtotal',
      'pg_completions',
      'doctor_completions',
      'master_completions',
      'pg_entrants',
      'doctor_entrants',
      'master_entrants',
      'pg_enrolled',
      'doctor_enrolled',
      'master_enrolled',
      'bachelor_completions',
      'bachelor_entrants',
      'bachelor_enrolled',
      'source',
    ],
  ]
  for (const [y, t] of Object.entries(fields)) {
    for (const [i, k] of [
      'all',
      'universities',
      'institutes',
      'ug',
    ].entries()) {
      for (const [name, row] of Object.entries(t[k]))
        csv.push([
          y,
          k,
          name,
          ...(k === 'ug'
            ? [...Array(9).fill(null), ...row]
            : [...row, null, null, null]),
          t.urls[i],
        ])
    }
  }
  return csv
}
