import reports from '../data/major-scores.json' with { type: 'json' }
import supplementary from '../data/score-expansion.json' with { type: 'json' }
export const offerList = (r) =>
  (!r.decisions && r.offersOnly) ||
  (/拟录取名单|建议录取名单|拟录取结果公示-研究生院/.test(r.title) &&
    !r.decisions &&
    !/复试结果|复试成绩/.test(r.title))
export const majorRows = [...reports, ...supplementary].flatMap(
  ({ rows, ...report }) => rows.map((r) => ({ ...r, ...report })),
)
export const majorSchools = [...new Set(majorRows.map((r) => r.school))].sort(
  (a, b) => a.localeCompare(b, 'zh-CN'),
)
export const majorYears = [...new Set(majorRows.map((r) => r.year))].sort(
  (a, b) => b - a,
)
export function majorCsv(rows = majorRows) {
  const keys = [
    'school',
    'year',
    'unit',
    'code',
    'major',
    'n',
    'firstLabel',
    'written',
    'secondLabel',
    'retest',
    'rho',
    'shift',
    'decisions',
    'yes',
    'rWritten',
    'rRetest',
    'scope',
    'title',
    'url',
  ]
  return [
    [
      'university',
      'year',
      'unit',
      'programme_code',
      'programme',
      'paired_n',
      'written_label',
      'mean_written',
      'retest_label',
      'mean_retest',
      'spearman_rho',
      'mean_absolute_percentile_change_pp',
      'decision_n',
      'positive_decisions',
      'written_decision_r',
      'retest_decision_r',
      'outcome_scope',
      'source_title',
      'source_url',
    ],
    ...rows.map((r) =>
      keys.map((k) =>
        k === 'scope'
          ? r.decisions
            ? 'paired_decisions'
            : offerList(r)
              ? 'offer_list'
              : 'scores_only'
          : (r[k] ?? null),
      ),
    ),
  ]
}
