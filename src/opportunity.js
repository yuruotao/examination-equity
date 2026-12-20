import evidence from '../data/opportunity.json' with { type: 'json' }
import intakes from '../data/intakes.json' with { type: 'json' }
import { names, data, sources } from './analysis.js'
export const { schools, plans, printedTotals, study, tiers } = evidence
export const links = { ...evidence.sources, ...intakes.sources }
export const groups = {
  p985: '985',
  all211: '211 (含985)',
  only211: '211 (不含985)',
  undergrad: '本科',
}
export const scopes = {
  bdic: [
    '北京工业大学北京-都柏林国际学院',
    'Joint college only · 211 parent',
    '仅中外合作学院 · 母校 211',
  ],
  xa: ['西安航空学院', 'Regular undergraduate programmes', '普通类本科'],
  ha: ['河南城建学院', 'Published batches outside Henan', '外省本科批次'],
  fj: [
    '福州大学至诚学院',
    'All listed batches, including art',
    '独立学院 · 含艺术类',
  ],
}
export const paired = Object.entries(scopes).flatMap(([id, [school]]) =>
  Object.entries(evidence[id] || intakes[id]).map(([key, [plan, actual]]) => ({
    id,
    school,
    key,
    plan,
    actual,
    change: actual - plan,
  })),
)
// Match only reviewed campuses and renamed schools. An affiliated independent
// college must never inherit an institution's designation by prefix alone.
export function classify(name) {
  const root =
    {
      国防科技大学: '国防科学技术大学',
      海军军医大学: '第二军医大学',
      空军军医大学: '第四军医大学',
      北京大学医学部: '北京大学',
      复旦大学医学院: '复旦大学',
      上海交通大学医学院: '上海交通大学',
      东北大学秦皇岛分校: '东北大学',
      山东大学威海分校: '山东大学',
      '中国石油大学(北京)克拉玛依校区': '中国石油大学',
    }[name] ||
    name.replace(
      /\((北京|保定|华东|武汉|威海|深圳|苏州校区|威海校区|宏福校区|宣城校区|荣昌校区|盘锦校区|沙河校区)\)$/,
      '',
    )
  return tiers['985'].includes(root)
    ? '985'
    : tiers['211'].includes(root)
      ? '211'
      : 'other'
}
export const batch = intakes.batch.map(
  ([track, code, school, plan, filed]) => ({
    track,
    code,
    school,
    plan,
    filed,
    tier: classify(school),
  }),
)

export const total = (values) => values.reduce((a, b) => a + b, 0)
// Compare the two distributions on the same support. Normalize weights to one,
// and each provincial rate to a weighted mean of one for the pairwise Gini.
export function distribution(records) {
  if (
    !records.length ||
    new Set(records.map((r) => r.key)).size !== records.length ||
    records.some(
      (r) =>
        !Number.isSafeInteger(r.count) ||
        r.count < 0 ||
        !Number.isSafeInteger(r.base) ||
        r.base <= 0,
    )
  )
    throw new RangeError('Missing count, invalid population or repeated region')
  const seats = total(records.map((r) => r.count)),
    population = total(records.map((r) => r.base))
  if (!seats) throw new RangeError('No places')
  const rows = records.map(({ key, count, base }) => {
    const share = count / seats,
      weight = base / population,
      expected = weight * seats
    return {
      key,
      count,
      base,
      share,
      weight,
      expected,
      ratio: share / weight,
      gap: count - expected,
      rate: (count / base) * 10000,
      contribution: Math.abs(share - weight) / 2,
    }
  })
  const d = total(rows.map((r) => r.contribution))
  const gini =
    total(
      rows.map((a) =>
        total(
          rows.map((b) => a.weight * b.weight * Math.abs(a.ratio - b.ratio)),
        ),
      ),
    ) / 2
  return {
    rows,
    seats,
    population,
    gini,
    d,
    mean: (seats / population) * 10000,
  }
}

export function equity(
  group = 'plans',
  denominator = 'graduates',
  school = '',
) {
  const planned = group === 'plans',
    year = planned ? 2023 : 2024
  const index = schools.indexOf(school)
  if (
    (planned && (denominator !== 'graduates' || (school && index < 0))) ||
    (!planned && (!Object.hasOwn(groups, group) || school)) ||
    !['graduates', 'candidates', 'undergrad'].includes(denominator) ||
    (group === 'undergrad' && denominator === 'undergrad')
  )
    throw new RangeError('Unsupported comparison')
  const records = Object.keys(names).map((key) => {
    const reported = study[key]
    const base =
      denominator === 'graduates'
        ? data.regional[year][key].highGrads
        : reported[denominator]
    const count = planned
      ? school
        ? plans[key][index]
        : total(plans[key])
      : group === 'only211'
        ? reported.all211 - reported.p985
        : reported[group]
    return { key, base, count }
  })
  return { ...distribution(records), year, school, group, denominator }
}
export const comparisons = () => [
  equity(),
  ...schools.map((s) => equity('plans', 'graduates', s)),
  ...Object.keys(groups).flatMap((g) =>
    (g === 'undergrad'
      ? ['candidates', 'graduates']
      : ['candidates', 'graduates', 'undergrad']
    ).map((b) => equity(g, b)),
  ),
]
export function exportMetrics(results) {
  return [
    [
      'year',
      'measure',
      'school',
      'reference',
      'province',
      'count',
      'base',
      'per_10000',
      'seat_share',
      'base_share',
      'proportional_count',
      'count_minus_proportional',
      'representation_ratio',
      'D_contribution',
      'D',
      'weighted_Gini',
      'source',
      'base_source',
    ],
    ...results.flatMap(({ year, group, denominator, school, d, gini, rows }) =>
      rows.map((r) => [
        year,
        group,
        school,
        denominator,
        r.key,
        r.count,
        r.base,
        r.rate,
        r.share,
        r.weight,
        r.expected,
        r.gap,
        r.ratio,
        r.contribution,
        d,
        gini,
        group === 'plans' ? links.plans : links.study,
        denominator === 'graduates' ? sources.regional[year].hs : links.study,
      ]),
    ),
  ]
}
export const datasets = {
  equity: () => exportMetrics(comparisons()),
  'plans-2023': () => [
    [
      'province',
      'university',
      '985_plan',
      'school_sum',
      'printed_summary',
      'source',
    ],
    ...Object.entries(plans).flatMap(([k, v]) =>
      schools.map((s, i) => [
        k,
        s,
        v[i],
        total(v),
        printedTotals[k],
        links.plans,
      ]),
    ),
  ],
  'study-2024': () => [
    [
      'province',
      'candidates',
      'undergrad',
      '211_reported',
      '985_reported',
      'source',
    ],
    ...Object.entries(study).map(([k, r]) => [
      k,
      r.candidates,
      r.undergrad,
      r.all211,
      r.p985,
      links.study,
    ]),
  ],
  'intakes-2024': (rows = paired) => [
    ['province', 'school', 'scope', 'plan', 'admitted', 'difference', 'source'],
    ...rows.map((r) => [
      r.key,
      r.school,
      scopes[r.id][2],
      r.plan,
      r.actual,
      r.change,
      links[r.id],
    ]),
  ],
  'shaanxi-2024': (rows = batch) => [
    [
      'province',
      'batch',
      'track',
      'code',
      'school',
      'designation_nonoverlap',
      'plan',
      'filed',
      'source',
    ],
    ...rows.map((r) => [
      '陕西',
      '本科一批',
      r.track,
      r.code,
      r.school,
      r.tier,
      r.plan,
      r.filed,
      links[r.track === '文史' ? 'sn1' : 'sn2'],
    ]),
  ],
}
