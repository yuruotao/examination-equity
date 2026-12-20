<script setup>
import { computed, ref, nextTick, watch } from 'vue'
import { Search, Download } from 'lucide-vue-next'
import {
  graduate,
  schoolsPG,
  programmesCsv,
  programmeStats,
  programmeMeasures,
} from './programmes'
import { number, download, rank } from './analysis'
import { t } from './i18n'
import PkuPlans from './PkuPlans.vue'
const plans = ref(false)
const school = ref('hdu'),
  year = ref('2026'),
  metric = ref('firstChoice'),
  minimum = ref(0),
  query = ref(''),
  sort = ref('ratio'),
  chosen = ref('')
const years = computed(() => Object.keys(graduate[school.value]).reverse())
const schoolCount = Object.keys(graduate).length
const reports = Object.values(graduate).reduce(
  (a, b) => a + Object.keys(b).length,
  0,
)
const directory = ref(null),
  filter = ref(''),
  majorFilter = ref(''),
  selectedYear = ref(''),
  selectedMeasure = ref('')
const reportYears = [...new Set(Object.values(graduate).flatMap(Object.keys))]
  .sort()
  .reverse()
const catalogue = computed(() =>
  Object.entries(graduate)
    .map(([id, tab]) => ({
      id,
      name: schoolsPG[id],
      available: Object.keys(tab)
        .reverse()
        .filter(
          (y) =>
            (!selectedYear.value || selectedYear.value === y) &&
            (!majorFilter.value.trim() ||
              tab[y].rows.some((row) =>
                (row[0] + ' ' + row[1])
                  .toLowerCase()
                  .includes(majorFilter.value.trim().toLowerCase()),
              )) &&
            (!selectedMeasure.value ||
              programmeMeasures(id, y).includes(selectedMeasure.value)),
        ),
    }))
    .filter(
      (s) =>
        s.available.length &&
        (s.name + s.id).includes(filter.value.trim().toLowerCase()),
    )
    .sort(
      (a, b) =>
        b.available.length - a.available.length ||
        a.name.localeCompare(b.name, 'zh-CN'),
    ),
)

const lookupPage = ref(0)
const matches = computed(() => {
  const text = majorFilter.value.trim().toLowerCase()
  if (!text) return []
  return catalogue.value
    .flatMap(({ id, available }) =>
      available.flatMap((y) => {
        const rep = graduate[id][y]
        return rep.rows
          .filter((r) => (r[0] + ' ' + r[1]).toLowerCase().includes(text))
          .map((r) => ({ id, y, rep, r }))
      }),
    )
    .sort((a, b) => b.y - a.y)
})
const limit = 12
const shown = computed(() =>
  matches.value.slice(lookupPage.value * limit, (lookupPage.value + 1) * limit),
)
watch(matches, () => (lookupPage.value = 0))
function exportMatches() {
  const csv = [programmesCsv([])[0]]
  const search = majorFilter.value.trim().toLowerCase()
  for (const { id, available } of catalogue.value)
    for (const y of available) {
      const rows = programmesCsv([id], [y])
      graduate[id][y].rows.forEach((r, i) => {
        if ((r[0] + ' ' + r[1]).toLowerCase().includes(search))
          csv.push(rows[i + 1])
      })
    }
  download(csv, 'programme-search')
}
async function openReport(id, y) {
  school.value = id
  year.value = y
  minimum.value = 0
  metric.value = selectedMeasure.value || options.value[0]
  reset(false)
  query.value = majorFilter.value.trim()
  directory.value.open = false
  await nextTick()
  document.getElementById('programmes').scrollIntoView({ block: 'start' })
}
const sizeOnly = computed(() =>
  ['size', 'examSize', 'demandSize'].includes(metric.value),
)
const department = computed(() => stats.value.report.scope === 'department')
const byCohort = computed(() => stats.value.report.scope === 'homeCohort')
const byMode = computed(() => stats.value.report.scope.startsWith('mode'))
const hideCode = computed(
  () =>
    department.value ||
    [
      'named',
      'namedExam',
      'namedExamOnly',
      'fullTimeNamed',
      'intakeNamed',
      'homeCohort',
      'baoding',
    ].includes(stats.value.report.scope),
)
const studentLabel = computed(() => ({
  eligibleOnly: t('Exam-eligible candidates', '确认后准考人数'),
  demandOnly:
    school.value === 'spu' && year.value === '2016'
      ? t('Confirmed registrations', '确认报名人数')
      : school.value === 'tjnu'
        ? t('Exam applications', '统考报考人数')
        : t('Applications', '报考人数'),
  namedExamOnly: t(
    'Exam applications by programme name',
    '按专业名称统计的统考报名人数',
  ),
  fullTimeNamed: t('Full-time applications', '全日制报考人数'),
  examOnlyTotal: t('Exam applications', '统考报考人数'),
  homeCohort: t('Applications by cohort', '分群体报名人数'),
  baoding: t('Applications in listed rows', '表内报考人数'),
  eligibleFirst: t('Confirmed eligible for exam', '确认准考人数'),
  namedExam: t('Exam applications', '统考报名人数'),
  examDemand: t(
    'Exam applications excluding transfers',
    '统考报名（不含调剂）',
  ),
  named: t('Applications by programme name', '按专业名称统计的报名人数'),
  modeApplications: t('Applications', '报名人数'),
  modeConfirmed: t('Confirmed applications', '报名且网上确认人数'),
  modeFirst: t('First-choice applications', '一志愿报名人数'),
  confirmed: t('Confirmed exam applications', '统考网报确认人数'),
  department: t('Applications · department totals', '院系报考人数'),
  examRoutes: t('Exam applications', '统考报名人数'),
  examIntake: t('Exam applications', '统考报名人数'),
  inclusive: t('Applications incl. recommendations', '报考人数（含推免）'),
  first: t('First-choice applications', '一志愿报考'),
  applications: t('Applications', '报考人数'),
  attendance: t('Exam attendees', '考试人数'),
  eligible: t('Cleared for exam', '准考人数'),
  firstExam: t('First-choice exam attendees', '一志愿考试人数'),
  examOnly: t('Exam applications', '统考报考人数'),
  mixed: t('Exam applications', '统考报考人数'),
  noRec: t('Applications excluding recommendations', '报考人数（不含推免）'),
}))
const measures = computed(() => ({
  size:
    school.value === 'ksu'
      ? t('Intake / discipline', '录取人数 / 学科')
      : t('Intake / programme', '录取人数 / 专业'),
  demandSize:
    school.value === 'ustb'
      ? t('Eligible candidates / programme', '准考人数 / 专业')
      : t('Applications / programme', '报考人数 / 专业'),
  examSize: t('Exam admissions / programme', '统考录取 / 专业'),
  planFill: t('Admissions / planned intake', '实际录取 / 招生计划'),
  partTime: t(
    'Part-time applications / all applications',
    '非全日制报名 / 全部报名',
  ),
  firstChoice:
    stats.value.report.scope === 'eligibleFirst'
      ? t(
          'First-choice admissions / exam-eligible candidates',
          '一志愿录取 / 确认准考人数',
        )
      : stats.value.report.scope === 'firstExam'
        ? t(
            'First-choice admissions / exam attendees',
            '一志愿录取 / 一志愿实考',
          )
        : t(
            'First-choice admissions / applications',
            '一志愿录取 / 一志愿报考',
          ),
  aboveLine: t(
    'Above line / first-choice applications',
    '一志愿上线 / 一志愿报考',
  ),
  recommended: t('Recommended / admitted', '推免 / 录取'),
  transfer: t('Transfers / admitted', '调剂 / 录取'),
  exam: t('Exam-route intake / demand', '统考渠道录取 / 对应需求'),
  admissions: t('Total admissions / demand', '总录取 / 对应需求'),
}))
const archiveMetrics = computed(() => ({
  ...measures.value,
  firstChoice: t('First-choice admissions', '一志愿录取'),
  aboveLine: t('Above line', '上线人数'),
  exam: t('Exam-route intake', '统考录取'),
  admissions: t('Intake and demand', '录取与报考规模'),
  demandSize: t('Demand concentration', '报考或准考人数集中度'),
  examSize: t('Exam intake concentration', '统考录取集中度'),
  size: t('Intake concentration', '录取集中度'),
}))
const options = computed(() => programmeMeasures(school.value, year.value))
function reset(newSchool) {
  sort.value = 'ratio'
  if (newSchool) {
    year.value = years.value[0]
    minimum.value = 0
  }
  if (newSchool || !options.value.includes(metric.value))
    metric.value = options.value[0]
  chosen.value = ''
  query.value = ''
}
const stats = computed(() =>
  programmeStats(school.value, year.value, metric.value, minimum.value),
)
const comparisonYears = computed(() =>
  years.value
    .filter((y) => {
      if (!programmeMeasures(school.value, y).includes(metric.value))
        return false
      const scope = graduate[school.value][y].scope
      return (
        scope === stats.value.report.scope ||
        (metric.value === 'recommended' && school.value === 'seu')
      )
    })
    .map((y) => ({
      year: y,
      ...programmeStats(school.value, y, metric.value, minimum.value),
    }))
    .reverse(),
)
const peak = computed(() =>
  Math.max(0.01, ...comparisonYears.value.map((a) => a.d || 0)),
)
const demand = computed(() => studentLabel.value[stats.value.report.scope])
const all = computed(() =>
  Object.fromEntries(stats.value.records.map((v) => [v.key, v])),
)
const sorted = computed(() =>
  rank(stats.value.rows, (r) =>
    sort.value === 'low' ? r.ratio : -r[sort.value],
  ).filter((v) =>
    (v.key + all.value[v.key].name + groupName(v.key))
      .toLowerCase()
      .includes(query.value.toLowerCase()),
  ),
)
function groupName(key) {
  if (byCohort.value)
    return key === 'home'
      ? t('Current graduates of this university', '本校应届生')
      : t('All other applicants', '其他考生')
  return all.value[key].name
}
const selected = computed(
  () => sorted.value.find((v) => v.key === chosen.value) || sorted.value[0],
)
const base = computed(() =>
  sizeOnly.value
    ? t('Programmes', '专业数')
    : metric.value === 'planFill'
      ? t('Plan', '计划')
      : ['recommended', 'transfer'].includes(metric.value)
        ? t('Admissions', '录取')
        : demand.value,
)
const display = (x) => (x == null ? '—' : number(x))
const caption = computed(() => metricsNote())
function metricsNote() {
  if (metric.value === 'demandSize')
    return t(
      'Each programme has equal weight. The indices show the concentration of recorded demand. This measure uses demand only.',
      '各专业等权，指标仅衡量报考或准考人数的集中程度。此项不使用录取结果。',
    )
  if (school.value === 'ksu')
    return t(
      'The university reports first-level disciplines. Each discipline has equal weight. The indices describe the concentration of intake.',
      '按原表一级学科等权计算，指数只反映各学科录取人数的集中程度。',
    )
  if (sizeOnly.value)
    return t(
      'Each programme has equal weight. Gini and D show how concentrated intake is compared with an equal number of places per programme. This report has no applicant counts, so it cannot measure differences in admission chances.',
      '每个专业权重相同。基尼系数和差异指数衡量录取人数相对于各专业等额分配的集中程度。原表没有报考人数，不能推断录取机会差异。',
    )
  if (metric.value === 'planFill' && school.value === 'cumt')
    return t(
      'Compare total intake with the published catalogue plan. Intake can exceed the original plan.',
      '实际录取人数与目录计划数比较，实际人数可能高于初始计划。',
    )
  if (byCohort.value)
    return t(
      'The two groups are current graduates of this university and everyone else, including its earlier graduates. Differences in their shares of applications and admissions can reflect programme mix or entry routes. They do not establish a preference.',
      '比较本校应届生与其余考生的报名和录取份额。其余考生包含本校往届生。专业构成和录取渠道均可能影响差异，不能据此判断是否存在优待。',
    )
  if (school.value === 'ncepu')
    return t(
      'Baoding only. Compare actual admissions with planned places within each programme and study mode. The tables contain 5,276 applications, six fewer than the narrative. Application counts are excluded from the indices.',
      '仅保定校区。按专业及学习方式比较计划与实际录取。表内报考合计 5,276 人，比正文少 6 人，报考人数不参与指数计算。',
    )
  if (school.value === 'hainnu')
    return t(
      'First-choice admissions are compared with confirmed exam eligibility. The published table totals for all admissions are three below the narrative in both years. No overall admission rate is calculated.',
      '以一志愿录取人数对照确认准考人数。两年表内录取总数均比正文少 3 人，未计算总录取率。',
    )
  if (school.value === 'njnu')
    return t(
      'The report covers departments and includes recommended admissions. This comparison measures intake relative to applications. It cannot estimate exam-only admission chances.',
      '本表按院系汇总，录取人数含推免。指标比较录取规模与报考规模，不能推算统考录取概率。',
    )
  if (byMode.value)
    return t(
      'This report covers applications only. The indices show how part-time applicants are distributed across programmes compared with all applicants. They do not measure admission chances.',
      '该表只公布报名数据。指数比较非全日制报名与全部报名在各专业的分布差异，不能据此推断录取机会。',
    )
  if (school.value === 'ecnu')
    return t(
      'Only first-choice, regular national exam candidates are counted. The denominator is applications in 2024 and exam attendance in 2025. Transfers, recommendations and special plans are excluded.',
      '仅计全国统考一志愿非专项考生。2024 年分母为报考人数，2025 年为实考人数。均不含调剂、推免及专项计划。',
    )
  if (metric.value === 'firstChoice')
    return t(
      'Both columns refer to the first choice. Transfers and recommendations are excluded.',
      '分子和分母均为一志愿，剔除调剂及推免。',
    )
  if (metric.value === 'exam' || metric.value === 'admissions')
    return t(
      'Capacity comparison only. Transfers, recommendations or changes of programme can push intake above recorded demand. A value over 100 per 100 is possible.',
      '这是供需规模比较。调剂、推免或改录等可使录取人数多于该专业报考或实考人数，每百人对应的名额可超过 100。',
    )
  return t(
    'Compare how this share varies across programme codes in the same intake.',
    '比较同校同年不同专业代码下该比例的差异。',
  )
}
const fields = computed(() => [
  t('Published detail', '表内分组'),
  demand.value,
  t('Admitted', '录取'),
  t('Recommended', '推免'),
  t('Exam route', '统考渠道'),
  t('First choice', '一志愿录取'),
  t('Transfer', '调剂'),
  t('Above line', '上线'),
  t('Retest threshold met', '上复试线'),
  t('Part-time applications', '非全日制报名'),
  t('Planned intake', '招生计划'),
])
const detailColumns = computed(() =>
  fields.value
    .map((_, i) => i)
    .filter(
      (i) =>
        !i ||
        (selected.value &&
          all.value[selected.value.key].parts.some((r) => r[i + 2] != null)),
    ),
)
function exportStats() {
  download(
    [
      [
        'school',
        'year',
        'measure',
        'demand_scope',
        'minimum',
        'rank',
        'code',
        'programme',
        'numerator',
        'denominator',
        metric.value === 'demandSize'
          ? 'demand_per_programme'
          : sizeOnly.value
            ? 'admitted_per_group'
            : 'per_100',
        'index',
        'Gini',
        'D',
        'source',
      ],
      ...sorted.value.map((r) => [
        schoolsPG[school.value],
        year.value,
        metric.value,
        stats.value.report.scope,
        minimum.value,
        r.rank,
        hideCode.value ? null : r.key,
        all.value[r.key].name,
        r.count,
        r.base,
        sizeOnly.value ? r.count : r.rate / 100,
        r.ratio,
        stats.value.gini,
        stats.value.d,
        stats.value.report.extraUrls?.[all.value[r.key].parts[0][2]] ||
          stats.value.report.url,
      ]),
    ],
    school.value + '-' + year.value + '-' + metric.value,
  )
}
function chooseYear(value) {
  year.value = value
  reset(false)
}
</script>
<template>
  <div class="research-nav">
    <button
      class="btn"
      :class="{ primary: !plans }"
      :aria-pressed="!plans"
      @click="plans = false"
    >
      {{ t('University reports', '院校报录统计') }}
    </button>
    <button
      class="btn"
      :class="{ primary: plans }"
      :aria-pressed="plans"
      @click="plans = true"
    >
      {{ t('PKU recommendation plans', '北大推免计划') }}
    </button>
  </div>
  <PkuPlans v-if="plans" />
  <section v-else id="programmes" class="panel full research">
    <div class="row controls">
      <h2>
        {{
          byCohort
            ? t(
                'Representation of the university’s own graduates',
                '本校应届生报考与录取份额',
              )
            : school === 'ksu'
              ? t('Master’s intake by discipline', '硕士分学科录取')
              : byMode || metric === 'demandSize'
                ? t('Master’s applications by programme', '硕士分专业报名')
                : department
                  ? t('Master’s admissions by department', '硕士分院系报录')
                  : t('Master’s admissions by programme', '硕士分专业报录')
        }}
      </h2>
      <button
        class="btn"
        @click="
          download(
            programmesCsv([school], [year]),
            school + '-' + year + '-source',
          )
        "
      >
        <Download :size="15" /> {{ t('Source rows', '原表数据') }} CSV
      </button>
    </div>
    <p>
      {{
        t(
          `${schoolCount} universities · ${reports} university-year tables. Choose a university to see its available years.`,
          `${schoolCount} 所院校 · ${reports} 份院校年度表。选择院校后查看已收录年份。`,
        )
      }}
    </p>
    <details class="school-archive" ref="directory">
      <summary>
        {{
          t(
            'Search all schools by major, year or measure',
            '按专业、院校、年份或指标查找原表',
          )
        }}
      </summary>
      <input
        type="search"
        class="cross-major"
        v-model="majorFilter"
        :placeholder="
          t('Major or code across schools', '跨校检索专业名称或代码')
        "
        :aria-label="t('Major across schools', '跨校检索专业')"
      />
      <div class="archive-filters">
        <input
          type="search"
          v-model="filter"
          :placeholder="t('School name or abbreviation', '校名或英文缩写')"
          :aria-label="t('School name', '校名')"
        />
        <div
          class="archive-options"
          role="group"
          :aria-label="t('Year', '年份')"
        >
          <button :aria-pressed="!selectedYear" @click="selectedYear = ''">
            {{ t('All years', '全部年份') }}
          </button>
          <button
            v-for="y in reportYears"
            :key="y"
            :aria-pressed="selectedYear === y"
            @click="selectedYear = y"
          >
            {{ y }}
          </button>
        </div>
        <div
          class="archive-options"
          role="group"
          :aria-label="t('Measure', '指标')"
        >
          <button
            :aria-pressed="!selectedMeasure"
            @click="selectedMeasure = ''"
          >
            {{ t('All measures', '全部指标') }}
          </button>
          <button
            v-for="(name, m) in archiveMetrics"
            :key="m"
            :aria-pressed="selectedMeasure === m"
            @click="selectedMeasure = m"
          >
            {{ name }}
          </button>
        </div>
      </div>

      <div v-if="majorFilter.trim()" class="matches">
        <div class="row">
          <b
            >{{ number(matches.length) }} {{ t('source rows', '条原表记录') }} ·
            {{ catalogue.length }} {{ t('universities', '所院校') }}</b
          >
          <button v-if="matches.length" @click="exportMatches">
            {{ t('Download matches', '下载匹配行') }} CSV
          </button>
        </div>
        <template v-if="matches.length">
          <p>
            {{
              t(
                'All matching source rows are shown, including rows excluded from indices. Select a school to view its definition of demand. A dash indicates unavailable data.',
                '这里保留未纳入指数的原表记录。点击院校查看需求口径，横线表示该字段无可用数据。',
              )
            }}
          </p>
          <div class="scroll">
            <table>
              <thead>
                <tr>
                  <th>{{ t('University', '院校') }}</th>
                  <th>{{ t('Year', '年份') }}</th>
                  <th>{{ t('Programme', '专业') }}</th>
                  <th>{{ t('Demand', '需求') }}</th>
                  <th>{{ t('Intake', '录取') }}</th>
                  <th>{{ t('By exam', '统考') }}</th>
                  <th>{{ t('First choice', '一志愿') }}</th>
                  <th>{{ t('Recommended', '推免') }}</th>
                  <th>{{ t('Source', '来源') }}</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="({ id, y, r, rep }, idx) in shown" :key="idx">
                  <td>
                    <button @click="openReport(id, y)">
                      {{ schoolsPG[id] }}
                    </button>
                  </td>
                  <td>{{ y }}</td>
                  <td>
                    {{ r[1] }} <small>{{ r[2] }}</small>
                  </td>
                  <td v-for="col in [3, 4, 6, 7, 5]" :key="col">
                    {{ display(r[col]) }}
                  </td>
                  <td>
                    <a
                      :href="rep.extraUrls?.[r[2]] || rep.url"
                      target="_blank"
                      rel="noreferrer"
                      >{{ t('Report', '原表') }} ↗</a
                    >
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
          <div class="row" v-if="matches.length > limit">
            <button :disabled="lookupPage === 0" @click="lookupPage--">
              ← {{ t('Previous', '上页') }}</button
            ><span
              >{{ lookupPage + 1 }} /
              {{ Math.ceil(matches.length / limit) }}</span
            ><button
              :disabled="(lookupPage + 1) * limit >= matches.length"
              @click="lookupPage++"
            >
              {{ t('Next', '下页') }} →
            </button>
          </div>
        </template>
      </div>
      <p>
        {{ catalogue.length }}
        {{
          t(
            'universities. Select a year to open its report.',
            '所院校，点击年份查看该年数据。',
          )
        }}
      </p>
      <div class="archive-list">
        <div v-for="item in catalogue" :key="item.id">
          <b>{{ item.name }}</b>
          <div class="archive-options">
            <button
              v-for="y in item.available"
              :key="y"
              :aria-label="item.name + ' ' + y"
              :aria-pressed="school === item.id && year === y"
              @click="openReport(item.id, y)"
            >
              {{ y }}
            </button>
          </div>
        </div>
      </div>
    </details>
    <div class="fields">
      <label
        >{{ t('University', '院校')
        }}<select v-model="school" @change="reset(true)">
          <option v-for="(name, k) in schoolsPG" :key="k" :value="k">
            {{ name }}
          </option>
        </select></label
      >
      <label
        >{{ t('Year', '年份')
        }}<select v-model="year" @change="reset(false)">
          <option v-for="y in years" :key="y">{{ y }}</option>
        </select></label
      >
      <label v-if="options.length > 1"
        >{{ t('Comparison', '比较指标')
        }}<select v-model="metric">
          <option v-for="k in options" :key="k" :value="k">
            {{ measures[k] }}
          </option>
        </select></label
      >
      <label v-if="!sizeOnly"
        >{{ t('Minimum denominator', '最小分母')
        }}<select v-model="minimum">
          <option v-for="n in [0, 10, 30, 100]" :key="n" :value="n">
            {{ n || t('All positive', '所有正值') }}
          </option>
        </select></label
      >
    </div>
    <p>
      <template v-if="stats.demand != null"
        >{{ demand }} <b>{{ number(stats.demand) }}</b> ·
      </template>
      <template v-else
        >{{ t('Application counts unavailable', '暂无可用报考人数') }} ·
      </template>
      <template v-if="metric !== 'demandSize'"
        >{{
          byMode
            ? t('Part-time applications', '非全日制报名')
            : school === 'ecnu'
              ? t('First-choice admissions', '一志愿录取')
              : [
                    'examOnly',
                    'examRoutes',
                    'examIntake',
                    'namedExamOnly',
                    'examSize',
                  ].includes(stats.report.scope)
                ? t('Exam admissions', '统考录取')
                : t('Reported admissions', '表内录取')
        }}
        <b>{{ display(byMode ? stats.partTime : stats.admissions) }}</b> ·
      </template>
      <a :href="stats.report.url" target="_blank" rel="noreferrer"
        >{{
          stats.report.extraUrls
            ? t('Academic degrees', '学术型原表')
            : t('University source', '院校原表')
        }}
        ↗</a
      ><a
        v-for="(url, label) in stats.report.extraUrls"
        :key="label"
        :href="url"
        target="_blank"
        rel="noreferrer"
        >{{ t('Professional degrees', label + '原表') }} ↗</a
      >
      <span v-if="stats.demand != null && stats.missing">
        · {{ stats.missing }}
        {{ t('rows missing demand', '行缺需求人数') }}</span
      >
    </p>
    <a class="related" href="#/graduate?view=retests"
      >{{
        t('Written and retest scores by programme', '查看分专业初试与复试成绩')
      }}
      →</a
    >
    <p v-if="stats.report.note" class="notice">
      {{ t(stats.report.noteEn, stats.report.note) }}
    </p>
    <div class="measures">
      <div>
        <small>{{
          byCohort
            ? t('Groups included', '纳入群体')
            : department
              ? t('Departments included', '纳入院系')
              : school === 'ksu'
                ? t('Disciplines included', '纳入学科数')
                : t('Groups included', '纳入专业组数')
        }}</small
        ><b>{{ stats.rows.length }} / {{ stats.records.length }}</b>
      </div>
      <div>
        <small>{{
          metric === 'demandSize'
            ? t('Mean demand per programme', '专业平均人数')
            : school === 'ksu'
              ? t('Mean per discipline', '学科平均录取人数')
              : sizeOnly
                ? t('Mean intake per programme', '专业平均录取人数')
                : t('Per 100 in comparison', '比较范围内每百人')
        }}</small
        ><b>{{
          stats.seats ? (stats.mean / (sizeOnly ? 10000 : 100)).toFixed(2) : '—'
        }}</b>
      </div>
      <div>
        <small>{{ t('Weighted Gini', '加权基尼') }}</small
        ><b>{{ stats.gini?.toFixed(3) ?? '—' }}</b>
      </div>
      <div>
        <small>{{ t('Dissimilarity D', '差异指数 D') }}</small
        ><b>{{ stats.d != null ? (100 * stats.d).toFixed(2) + '%' : '—' }}</b>
      </div>
    </div>
    <p>
      <b v-if="options.length === 1">{{ measures[metric] }} · </b>{{ caption }}
    </p>
    <p class="notice" v-if="school === 'cumt' && year === '2026'">
      {{
        t(
          'Part-time detail rows sum to 1,954 first-choice applications. The printed total is 2,063. The dashboard uses the rows. Two inconsistent mining programme breakdowns are excluded from route comparisons.',
          '非全日制一志愿报名明细合计 1,954 人，原表总计 2,063 人，采用明细。采矿工程、矿业工程两行渠道数与总数不符，相关代码不参与渠道比较。',
        )
      }}
    </p>
    <p class="notice" v-if="school === 'shisu' && year === '2013'">
      {{
        t(
          'The MBA row reports 191 admissions, 175 by exam and zero by recommendation. The 16-person gap is unresolved. The two route counts are withheld from comparisons.',
          '工商管理专业录取 191 人，统考 175 人、推免 0 人，差额 16 人。该行保留总数，两项渠道统计不参与比较。',
        )
      }}
    </p>
    <p class="notice" v-if="school === 'ccmu' && year === '2024'">
      {{
        t(
          'Two programme rows have missing or inconsistent route counts. The totals are retained and the affected codes are excluded from the route comparison.',
          '两行录取渠道数字缺失或与总数冲突。保留录取总数，相关代码不参与渠道比较。',
        )
      }}
    </p>
    <p class="notice" v-if="school === 'nku'">
      {{
        t(
          'Rows with identical programme names are pooled. The full-time series ends in 2020. The 2022 table is excluded because some departments and programmes appear misaligned.',
          '按同名专业合并。2020 年及以前为全日制口径。2022 年院系与专业疑似错位，暂不纳入。',
        )
      }}
    </p>
    <p class="notice" v-if="school === 'zjgsu' && year < '2024'">
      {{
        t(
          'The transfer column excludes the retired student soldier plan.',
          '调剂录取人数不含退役大学生士兵计划。',
        )
      }}
    </p>
    <p class="notice" v-if="byCohort">
      {{
        t(
          'Current graduates of this university made up',
          '本校应届生占报名人数的',
        )
      }}
      <b>{{ ((100 * all.home.demand) / stats.demand).toFixed(2) }}%</b>
      {{ t('of applicants and', '，占录取人数的') }}
      <b>{{ ((100 * all.home.admitted) / stats.admissions).toFixed(2) }}%</b>
      {{ t('of admissions.', '。') }}
    </p>
    <p
      class="notice"
      v-if="stats.report.scope === 'named' && school !== 'fudan'"
    >
      {{
        t(
          'The university gives names only. Rows with the same name are pooled. Admissions include recommendations and transfers.',
          '原表未列专业代码，按同名专业合并。录取包含推免和调剂。',
        )
      }}
    </p>
    <p class="notice" v-if="school === 'dhu'">
      {{
        t(
          'Total admissions include recommended students. In 2024 the application count excludes transfers.',
          '总录取包含推免生。2024 年报名统计为统考报名，不含调剂。',
        )
      }}
    </p>
    <p class="notice" v-if="school === 'dlut'">
      {{
        department
          ? t(
              'The university reports departments for this year. Degree categories are pooled within each department.',
              '本年公布到院系层级，学术学位和专业学位按院系合并。',
            )
          : t(
              'Programme codes with a shared total stay together. Missing route counts are excluded from that comparison.',
              '合并单元格中的多个专业代码作为一组。对应渠道缺数时不参与该项比较。',
            )
      }}
    </p>
    <p class="notice" v-if="stats.report.scope === 'examOnly'">
      {{
        t(
          'In the 2022 mechanics row, the report lists three exam applications and nine first-choice admissions. No first-choice rate is calculated for this report.',
          '该表力学列出统考报考 3 人、一志愿录取 9 人。此表不计算一志愿录取率。',
        )
      }}
    </p>
    <details v-if="comparisonYears.length > 1">
      <summary>
        {{ t('Compare years with the same definition', '比较同口径年份') }}
      </summary>
      <div class="by-year">
        <h3>
          {{
            t('Dissimilarity · matching definitions', '差异指数 · 同口径年份')
          }}
        </h3>
        <div>
          <button
            v-for="s in comparisonYears"
            :key="s.year"
            @click="chooseYear(s.year)"
            :aria-pressed="year === s.year"
          >
            <span>{{ s.d == null ? '—' : (s.d * 100).toFixed(1) + '%' }}</span
            ><i :style="{ height: (55 * (s.d || 0)) / peak + 'px' }"></i
            >{{ s.year }}
          </button>
        </div>
        <p class="definition">
          {{
            t(
              'The groups covered can change each year.',
              '各年按原表范围计算，分组、专业方向和学习方式可能变化。',
            )
          }}
        </p>
      </div>
    </details>
    <p v-if="school === 'seu' && year >= '2025'" class="notice">
      {{
        t(
          'The published route totals conflict for finance in 2025 and for mechanical and electrical engineering in 2026. Their exam-route comparisons are withheld.',
          '2025 年金融、2026 年机械与电气工程的录取分项和总数不符，相关代码不参与统考渠道比较。',
        )
      }}
    </p>
    <div class="row controls">
      <label class="search"
        ><Search :size="15" /><input
          type="search"
          v-model.trim="query"
          :placeholder="
            byCohort
              ? t('Applicant group', '考生群体')
              : department
                ? t('Department', '院系名称')
                : school === 'ksu'
                  ? t('Discipline or code', '学科或代码')
                  : t('Programme or code', '专业名称或代码')
          "
      /></label>
      <select v-model="sort" :aria-label="t('Sort programmes', '专业排序')">
        <option value="ratio">{{ t('Highest index', '指数从高到低') }}</option>
        <option value="low">{{ t('Lowest index', '指数从低到高') }}</option>
        <option v-if="!sizeOnly" value="base">
          {{ t('Largest denominator', '分母从大到小') }}
        </option>
        <option value="contribution">
          {{ t('Contribution to D', '对差异指数的贡献') }}
        </option>
      </select>
      <button class="btn" @click="exportStats">
        <Download :size="15" />{{ t('Ranking', '排名') }} CSV
      </button>
    </div>
    <div class="scroll">
      <table>
        <thead>
          <tr>
            <th>#</th>
            <th>
              {{
                byCohort
                  ? t('Applicant group', '考生群体')
                  : department
                    ? t('Department', '院系')
                    : school === 'ksu'
                      ? t('Discipline', '学科')
                      : t('Programme', '专业')
              }}
            </th>
            <th>{{ measures[metric].split(' / ')[0] }}</th>
            <th v-if="!sizeOnly">{{ base }}</th>
            <th v-if="!sizeOnly">{{ t('Per 100', '每百人') }}</th>
            <th>{{ t('Index', '指数') }}</th>
            <th>{{ t('D contribution', '差异贡献') }}</th>
          </tr>
        </thead>
        <tbody>
          <tr
            v-for="r in sorted"
            :key="r.key"
            :class="{ focusRow: r.key === selected?.key }"
          >
            <td>{{ r.rank }}</td>
            <td>
              <button @click="chosen = r.key">
                {{ hideCode ? '' : r.key + ' · ' }}{{ groupName(r.key) }}
              </button>
            </td>
            <td>{{ number(r.count) }}</td>
            <td v-if="!sizeOnly">{{ number(r.base) }}</td>
            <td v-if="!sizeOnly">{{ (r.rate / 100).toFixed(2) }}</td>
            <td>{{ r.ratio.toFixed(2) }}×</td>
            <td>{{ (100 * r.contribution).toFixed(2) }}%</td>
          </tr>
        </tbody>
      </table>
    </div>
    <details v-if="selected" class="breakdown" :open="!!chosen">
      <summary>
        {{ t('Published details', '原表分项') }} · {{ groupName(selected.key) }}
      </summary>
      <p>
        <b
          >{{ hideCode ? '' : selected.key + ' · '
          }}{{ groupName(selected.key) }}</b
        >
        ·
        {{
          t(
            'Select a row above to see the published counts.',
            '点击上表条目查看原表分项。',
          )
        }}
      </p>
      <div class="scroll">
        <table>
          <thead>
            <tr>
              <th v-for="i in detailColumns" :key="i">{{ fields[i] }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(r, i) in all[selected.key].parts" :key="i">
              <td v-for="j in detailColumns" :key="j">
                {{ j === 0 ? r[2] || r[1] : display(r[2 + j]) }}
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </details>
    <p v-else>
      {{ t('No programme meets these filters.', '没有符合条件的专业。') }}
    </p>
    <p class="definition">
      {{
        t(
          'The analysis compares groups in the same institution and year. Groups follow programme codes, names, study modes, departments or applicant cohorts, as available. Incomplete counts and zero denominators are excluded from the index. The denominator sets the weights. Search changes the display only. Differences can reflect field, study mode and programme mix.',
          '同校同年按原表的专业代码、名称、学习方式、院系或考生群体分组。指标缺失或分母为零的分组不参与指数计算。按分母人数加权，搜索仅筛选显示内容。差异也可能来自学科、学习方式与项目构成。',
        )
      }}
    </p>
  </section>
</template>

<style scoped>
.matches {
  background: var(--paper);
  padding: 12px;
  margin: 12px 0;
  font-size: 14px;
  min-width: 0;
}
.matches button,
.matches a {
  color: var(--green);
  font-weight: 600;
}
.matches button:disabled {
  opacity: 0.5;
}
.matches .row {
  gap: 10px;
  flex-wrap: wrap;
  margin-block: 8px;
}
.matches small {
  display: block;
  color: var(--muted);
  max-width: 260px;
  white-space: normal;
}
.matches td:nth-child(3) {
  text-align: left;
}
.matches table {
  min-width: 750px;
}

.school-archive {
  margin: 0.65rem 0 1rem;
  background: var(--soft);
  border: 1px solid var(--line);
  border-radius: 12px;
  padding: 0.8rem 1rem;
}
.school-archive summary {
  font-weight: 650;
  color: var(--green);
  cursor: pointer;
}
.archive-filters {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 10px;
  padding: 14px 0 6px;
}
.cross-major {
  margin-top: 12px;
  width: min(100%, 20rem);
  display: block;
}
.cross-major,
.archive-filters input {
  background: var(--paper);
  color: var(--text);
  border: 1px solid var(--line);
  font-size: 14px;
  padding: 8px 10px;
  max-width: 100%;
  min-width: 0;
  width: 20rem;
}
.archive-options {
  display: flex;
  gap: 5px;
  flex-wrap: wrap;
}
.archive-options button {
  border: 1px solid var(--line);
  color: var(--text);
  background: var(--paper);
  padding: 5px 8px;
  border-radius: 6px;
  font-size: 13px;
}
.archive-options button[aria-pressed='true'],
.archive-options button:hover {
  background: var(--green-bg);
  color: white;
}
.archive-list {
  max-height: 310px;
  overflow-y: auto;
}
.archive-list > div {
  display: grid;
  align-items: center;
  grid-template-columns: minmax(145px, 23%) 1fr;
  gap: 6px;
  border-top: 1px solid var(--line);
  padding: 9px 0;
}
.archive-list b {
  font-size: 14px;
}
@media (max-width: 650px) {
  .archive-list > div {
    grid-template-columns: 1fr;
  }
}
</style>
