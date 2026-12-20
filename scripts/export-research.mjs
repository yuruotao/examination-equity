// node scripts/export-research.mjs /path/to/private-export
import { mkdirSync, writeFileSync, copyFileSync } from 'node:fs'
import { join } from 'node:path'
import {
  researchDownloads,
  cyclesFor,
  geography,
  equityCsv,
  graduate,
  programmeStats,
  programmeMeasures,
  schoolsPG,
} from '../src/research.js'
import { fields, disciplineCsv, disciplineStats } from '../src/disciplines.js'
import { reportCsv } from '../src/reports.js'
import {
  local,
  agencyStats,
  cutoffs,
  municipalCsv,
  locationUnit,
  eligibilityCsv,
  siteCsv,
} from '../src/expanded.js'
import { allScores, scoreCoverage } from '../src/scores.js'
const out = process.argv[2]
if (!out) throw new Error('Provide a private output folder')
mkdirSync(out, { recursive: true })
function write(name, rows) {
  const csv = rows
    .map((row) =>
      row
        .map((v) => {
          if (typeof v === 'string' && /^[\s]*[=+@-]/.test(v))
            throw new Error(
              'Unsafe spreadsheet cell ' + name + ' ' + v.slice(0, 40),
            )
          return '"' + String(v ?? '').replaceAll('"', '""') + '"'
        })
        .join(','),
    )
    .join('\r\n')
  writeFileSync(join(out, name + '.csv'), '\uFEFF' + csv + '\r\n')
  console.log(name, rows.length - 1)
}
write('gaokao-score-bands', allScores())
write('gaokao-score-coverage', scoreCoverage())
for (const [name, fn] of Object.entries(researchDownloads)) write(name, fn())
const localIndices = [
  [
    'area',
    'year',
    'condition',
    'agencies',
    'agencies_with_education',
    'listings',
    'planned',
    'known_education',
    'matching',
    'share',
    'weighted_gini',
    'D',
    'announcement',
    'workbook',
  ],
]
for (const [area, cycles] of Object.entries(local))
  for (const [year, report] of Object.entries(cycles))
    for (const field of [4, 5]) {
      const s = agencyStats(report.rows, field)
      localIndices.push([
        area,
        year,
        field === 4 ? 'bachelor_allowed' : 'graduate_required',
        report.rows.length,
        s.matched,
        s.listings,
        s.total,
        s.base,
        s.count,
        s.count / s.base,
        s.gini,
        s.d,
        report.page,
        report.url,
      ])
    }
write('civil-local-indices', localIndices)
write('civil-municipal', municipalCsv())
write('civil-sex-eligibility', eligibilityCsv())
write('civil-workplaces', siteCsv())
const workplaces = [
  [
    'exam',
    'year',
    'criterion',
    'workplace_labels',
    'hires',
    'known_education',
    'matching',
    'weighted_gini',
    'D',
    'source',
  ],
]
for (const [exam, cycles] of Object.entries(local))
  for (const [year, r] of Object.entries(cycles))
    if (r.sites)
      for (const field of [4, 5]) {
        const s = agencyStats(r.sites, field)
        workplaces.push([
          exam,
          year,
          field === 4 ? 'bachelor_allowed' : 'graduate_required',
          s.matched,
          s.total,
          s.base,
          s.count,
          s.gini,
          s.d,
          r.url,
        ])
      }
write('civil-workplace-indices', workplaces)
const municipalIndices = [
  [
    'exam',
    'year',
    'criterion',
    'local_groups',
    'grouping_basis',
    'hires_in_lists',
    'hires_in_other_lists',
    'known_education',
    'matching',
    'weighted_gini',
    'D',
    'source',
  ],
]
for (const [exam, cycles] of Object.entries(local)) {
  for (const [year, report] of Object.entries(cycles)) {
    if (!report.cities) continue
    for (const field of [4, 5]) {
      const s = agencyStats(report.cities, field)
      municipalIndices.push([
        exam,
        year,
        field === 4 ? 'bachelor_allowed' : 'graduate_required',
        s.matched,
        locationUnit(exam),
        s.total,
        report.outsideCities[1],
        s.base,
        s.count,
        s.gini,
        s.d,
        report.url,
      ])
    }
  }
}
write('civil-municipal-indices', municipalIndices)
write('graduate-coverage', [
  [
    'university',
    'year',
    'scope',
    'rows',
    'source',
    'measures',
    'known_demand_rows',
    'known_admission_rows',
    'additional_sources',
    'scope_note',
  ],
  ...Object.entries(graduate).flatMap(([k, tab]) =>
    Object.entries(tab).map(([year, t]) => [
      schoolsPG[k],
      year,
      t.scope,
      t.rows.length,
      t.url,
      programmeMeasures(k, year).join('|'),
      t.rows.filter((r) => r[3] != null).length,
      t.rows.filter((r) => r[4] != null || r[6] != null || r[7] != null).length,
      Object.values(t.extraUrls || {}).join('|'),
      t.note,
    ]),
  ),
])
write('cutoff-coverage', [
  ['province', 'years', 'school_labels', 'rows'],
  ...Object.entries(cutoffs).map(([p, a]) => [
    p,
    Object.keys(a.urls).join('|'),
    a.names,
    a.records,
  ]),
])
write('graduate-disciplines', disciplineCsv())
write('province-filings-2007-2026', reportCsv())
const summary = [
  [
    'exam',
    'year',
    'geography',
    'metric',
    'reference',
    'areas',
    'observed',
    'reference_n',
    'gini',
    'D',
    'T',
    'T_within',
    'T_between',
    'unmatched_hires',
  ],
]
for (const [exam, level, measure, base] of [
  ['civil', 'province', 'hires', 'people'],
  ['civil', 'cities', 'hires', 'people'],
  ['civil', 'cities', 'fourConditions', 'hires'],
  ['graduate', 'province', 'masterNew', 'bachelorGrads'],
  ['graduate', 'province', 'doctorNew', 'people'],
  ['graduate', 'province', 'pgNewF', 'pgNew'],
]) {
  const results = cyclesFor(exam).map((year) =>
    geography({ exam, level, year, measure, base }),
  )
  write([exam, level, measure, base].join('-'), equityCsv(results))
  for (const r of results)
    summary.push([
      exam,
      r.year,
      level,
      measure,
      base,
      r.rows.length,
      r.seats,
      r.population,
      r.gini,
      r.d,
      r.split?.total,
      r.split?.within,
      r.split?.between,
      exam === 'civil' ? r.hires - r.assigned : null,
    ])
}
write('regional-indices', summary)
const fieldSummary = [
  [
    'year',
    'sector',
    'entrants',
    'matched_fields',
    'matched_n',
    'excluded',
    'weighted_gini',
    'D',
    'female_share_all_fields',
    'female_share_previous_stage',
    'difference_pp',
    'professional_degree_share',
  ],
]
for (const year of Object.keys(fields))
  for (const sector of ['all', 'universities', 'institutes'])
    for (const kind of ['masters', 'doctoral']) {
      const r = disciplineStats(year, kind, sector)
      fieldSummary.push([
        year,
        sector,
        kind,
        r.rows.length,
        r.seats,
        r.omitted,
        r.gini,
        r.d,
        r.women,
        r.previous,
        r.delta,
        r.professional,
      ])
    }
write('discipline-indices', fieldSummary)
const studies = [
  [
    'school',
    'year',
    'scope',
    'measure',
    'matched_codes',
    'numerator',
    'denominator',
    'weighted_gini',
    'D',
    'source',
    'additional_sources',
  ],
]
for (const [school, tab] of Object.entries(graduate))
  for (const [year, report] of Object.entries(tab)) {
    for (const metric of programmeMeasures(school, year)) {
      const r = programmeStats(school, year, metric)
      if (r.gini != null)
        studies.push([
          schoolsPG[school],
          year,
          report.scope,
          metric,
          r.rows.length,
          r.seats,
          r.population,
          r.gini,
          r.d,
          report.url,
          Object.values(report.extraUrls || {}).join('|'),
        ])
    }
  }
write('programme-indices', studies)
for (const name of [
  'historical-inputs.json',
  'score-history-inputs.json',
  'shanghai-score-inputs.json',
  'paired-history-inputs.json',
  'score-sources.json',
  'university-sources.json',
  'school-search.csv',
  'history-search.csv',
  'school-inputs.json',
  'regional-inputs.json',
  'examinations.csv',
  'research-inputs.json',
  'expansion-inputs.json',
  'verified-inputs.json',
  'quality-inputs.json',
  'shandong-inputs.json',
  'allocation-inputs.json',
  'GaokaoCompass-LICENSE.txt',
  'sources.json',
  'Census-LICENSE.txt',
])
  copyFileSync('data/' + name, join(out, name))
copyFileSync('MAJORS.md', join(out, 'MAJORS.md'))
copyFileSync('RESEARCH.md', join(out, 'README.md'))

// A school can have admission counts, score summaries or both. Keep the streams separate.
import { majorRows } from '../src/majorScores.js'
import { latest, sourcePair } from '../src/latest.js'
const universities = new Set([
  ...Object.keys(graduate).map((k) => schoolsPG[k]),
  ...majorRows.map((r) => r.school),
])
write('graduate-schools', [
  [
    'school',
    'university_report_years',
    'paired_score_years',
    'source_rows',
    'score_groups',
    'paired_records',
    'decision_groups',
    'matched_decisions',
  ],
  ...[...universities]
    .sort((a, b) => a.localeCompare(b, 'zh-CN'))
    .map((name) => {
      const id = Object.keys(graduate).find((k) => schoolsPG[k] === name)
      const reports = graduate[id] || {}
      const groups = majorRows.filter((r) => r.school === name)
      return [
        name,
        Object.keys(reports).join('|'),
        [...new Set(groups.map((r) => r.year))].sort().join('|'),
        Object.values(reports).reduce((sum, r) => sum + r.rows.length, 0),
        groups.length,
        groups.reduce((sum, r) => sum + r.n, 0),
        groups.filter((r) => r.decisions).length,
        groups.reduce((sum, r) => sum + (r.decisions || 0), 0),
      ]
    }),
])
write('latest-equity', [
  [
    'series',
    'cycle',
    'region',
    'measure',
    'reference',
    'count',
    'reference_count',
    'share',
    'reference_share',
    'ratio',
    'weighted_gini',
    'D',
    'regions_in_sample',
    'source',
    'reference_source',
  ],
  ...['college', 'graduate', 'civil'].flatMap((exam) => {
    const s = latest(exam)
    const [measure, base] =
      exam === 'college'
        ? ['985_reported_plans', 'previous_year_grade_12']
        : exam === 'graduate'
          ? ['master_entrants_by_institution', 'local_bachelor_graduates']
          : ['planned_hires_by_workplace', 'residents_2020']
    return [...s.rows]
      .sort((a, b) => b.ratio - a.ratio)
      .map((r) => [
        exam,
        s.year,
        r.key,
        measure,
        base,
        r.count,
        r.base,
        r.share,
        r.weight,
        r.ratio,
        s.gini,
        s.d,
        s.rows.length,
        ...sourcePair(s, r.key),
      ])
  }),
])
