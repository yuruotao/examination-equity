import extension from '../data/graduate-extension.json' with { type: 'json' }
import verified from '../data/verified-graduate.json' with { type: 'json' }
import original from '../data/graduate-programmes.json' with { type: 'json' }
import quality from '../data/quality-graduate.json' with { type: 'json' }
import intake from '../data/school-intake.json' with { type: 'json' }
import earlier from '../data/graduate-history.json' with { type: 'json' }
import additions from '../data/university-archive.json' with { type: 'json' }
import { compare } from './geography.js'
const sum = (rows, fn) => rows.reduce((s, r) => s + fn(r), 0)
export { graduate }
const graduate = {
  ...original,
  ...extension,
  ...verified,
  ...quality,
  ...intake,
}
for (const batch of [additions, earlier])
  for (const [school, years] of Object.entries(batch)) {
    if (Object.keys(years).some((y) => graduate[school]?.[y]))
      throw new Error('Conflicting graduate report ' + school)
    graduate[school] = { ...graduate[school], ...years }
  }
export const programmeFields = [
  'code',
  'programme',
  'description',
  'demand',
  'admissions',
  'recommended',
  'exam',
  'firstChoice',
  'transfer',
  'aboveLine',
  'retestLine',
  'partTimeApplications',
  'plan',
]
export const schoolsPG = {
  xjnu: '新疆师范大学',
  njnu: '南京师范大学',
  uir: '国际关系学院',
  hainnu: '海南师范大学',
  ncepu: '华北电力大学（保定）',
  ecnu: '华东师范大学',
  dhu: '东华大学',
  ujs: '江苏大学',
  ymu: '云南民族大学',
  scnu: '华南师范大学',
  hznu: '杭州师范大学',
  dgut: '东莞理工学院',
  dlut: '大连理工大学',
  fjnu: '福建师范大学',
  cueb: '首都经济贸易大学',
  njupt: '南京邮电大学',
  tongji: '同济大学',
  hdu: '杭州电子科技大学',
  seu: '东南大学',
  usst: '上海理工大学',
  nw: '西北师范大学',
  ...Object.fromEntries(
    Object.entries({ ...intake, ...additions, ...earlier }).map(
      ([key, reports]) => [key, Object.values(reports)[0].name],
    ),
  ),
}
export function programmeMeasures(school, year) {
  const { scope, measures } = graduate[school][year]
  if (measures) return measures
  if (scope === 'baoding') return ['planFill']
  if (scope === 'namedExam') return ['exam', 'recommended']
  if (scope === 'eligibleFirst' || school === 'ecnu') return ['firstChoice']
  if (scope.startsWith('mode')) return ['partTime']
  if (school === 'dhu' && +year === 2025) return ['admissions', 'recommended']
  if (scope === 'confirmed') return ['exam', 'transfer']
  if (scope === 'examIntake') return ['exam']
  if (scope === 'examRoutes')
    return school === 'fjnu' ? ['exam', 'recommended', 'transfer'] : ['exam']
  if (school === 'njupt') return ['admissions', 'recommended']
  if (scope === 'first')
    return ['firstChoice', 'aboveLine', 'recommended', 'transfer', 'exam']
  if (school === 'seu') return ['recommended', 'exam']
  if (scope === 'examOnly') return ['exam']
  if (school === 'nw') return ['exam']
  return ['admissions']
}
export function programmeStats(
  school,
  year,
  metric = 'recommended',
  minimum = 0,
) {
  const report = graduate[school][year]
  if (
    metric === 'firstChoice' &&
    !programmeMeasures(school, year).includes(metric)
  )
    throw new RangeError('First-choice populations cannot be matched')
  const [numerator, denominator] = {
    size: [4, null],
    demandSize: [3, null],
    examSize: [6, null],
    partTime: [11, 3],
    planFill: [4, 12],
    recommended: [5, 4],
    firstChoice: [7, 3],
    exam: [6, 3],
    transfer: [8, 4],
    admissions: [4, 3],
    aboveLine: [9, 3],
  }[metric]
  // Pool repeated codes (departments, modes or directions) only inside a school-year.
  // A missing cell invalidates the pooled cell, even when sibling rows are known.
  const groups = new Map()
  for (const r of report.rows) {
    if (!groups.has(r[0])) groups.set(r[0], [])
    groups.get(r[0]).push(r)
  }
  const records = [...groups].map(([key, parts]) => {
    const add = (i) =>
      parts.some((p) => p[i] == null) ? null : sum(parts, (p) => p[i])
    return {
      key,
      name: [...new Set(parts.map((r) => r[1]))].join(' / '),
      parts,
      // Size concentration has one equal unit per distinct programme, even with several rows.
      base: denominator === null ? 1 : add(denominator),
      count: add(numerator),
      admitted: add(4),
      demand: add(3),
    }
  })
  const valid = records.filter(
    (r) =>
      (denominator === null || r.base >= minimum) &&
      r.base > 0 &&
      r.count != null,
  )
  return {
    ...compare(valid),
    records,
    report,
    admissions:
      report.scope.startsWith('mode') ||
      ['demandOnly', 'eligibleOnly'].includes(report.scope)
        ? null
        : sum(
            report.rows,
            (r) =>
              r[
                school === 'ecnu'
                  ? 7
                  : [
                        'examRoutes',
                        'examIntake',
                        'namedExamOnly',
                        'examSize',
                      ].includes(report.scope)
                    ? 6
                    : 4
              ] ?? 0,
          ),
    partTime: report.scope.startsWith('mode')
      ? sum(report.rows, (r) => r[11])
      : null,
    demand: report.rows.every((r) => r[3] == null)
      ? null
      : sum(report.rows, (r) => r[3] || 0),
    missing: report.rows.filter((r) => r[3] == null).length,
  }
}

export function programmesCsv(schools = Object.keys(graduate), years) {
  return [
    ['university', 'year', 'scope', ...programmeFields, 'source'],
    ...schools.flatMap((k) =>
      (years || Object.keys(graduate[k])).flatMap((y) => {
        const r = graduate[k][y]
        return r.rows.map((row) => [
          schoolsPG[k],
          y,
          r.scope,
          ...programmeFields.map((_, i) =>
            i === 0 &&
            [
              'named',
              'namedExam',
              'namedExamOnly',
              'fullTimeNamed',
              'intakeNamed',
              'homeCohort',
              'baoding',
            ].includes(r.scope)
              ? null
              : (row[i] ?? null),
          ),
          r.extraUrls?.[row[2]] || r.url,
        ])
      }),
    ),
  ]
}
