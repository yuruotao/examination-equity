<script setup>
import { ref, computed, watchEffect, watch } from 'vue'
import {
  Moon,
  Sun,
  Globe2,
  BookOpen,
  Download,
  ArrowUpRight,
  Users,
  MessageSquareText,
  ExternalLink,
  FileText,
  X,
  ChevronDown,
  ArrowLeft,
  Database,
} from 'lucide-vue-next'
import { createVisitTracker, isDashboard } from './visits'
import { zh, t, labels, titles, get, set, measure } from './i18n'
import {
  data,
  exams,
  sources,
  legacy,
  download,
  number,
  signed,
  years,
} from './analysis'
import dashboard from 'virtual:dashboard'
import review from 'virtual:exam-review'
import { lazy } from './lazy'
import './research.css'
import Rank from './Rank.vue'
import Trend from './Trend.vue'
import LatestEquity from './LatestEquity.vue'

const { origin, intakeLinks, papers, settings, plans } = dashboard
const mapYears = [
  ...new Set([...dashboard.mapYears, ...Object.keys(review?.extra || {})]),
]
  .sort()
  .reverse()
const Opportunity = lazy(() => import('./Opportunity.vue'))
const SchoolExplorer = lazy(() => import('./SchoolExplorer.vue'))
const AccessHistory = lazy(() => import('./AccessHistory.vue'))
const ScoreMap = lazy(() => import('./ScoreView.vue'))
const DisciplineEquity = lazy(() => import('./DisciplineEquity.vue'))
const RegionalEquity = lazy(() => import('./RegionalEquity.vue'))
const GraduateProgrammes = lazy(() => import('./GraduateProgrammes.vue'))
const LocalService = lazy(() => import('./LocalService.vue'))
const MajorScores = lazy(() => import('./MajorScores.vue'))
const ReviewCatalogue = review && lazy(() => import('./ReviewCatalogue.vue'))
const ReviewHistory = review && lazy(() => import('./ReviewHistory.vue'))
const repo = 'https://github.com/yuruotao/examination-equity'
const route = ref(location.hash)
const regional = ref(null)
const collegeView = ref('equity')
const schoolView = ref('cutoffs')
const accessSettings = ref({ ...settings })
const historical = ref(true)
const view = ref('geography')
const panels = computed(() => ({
  graduate: {
    geography: t('By province', '省际比较'),
    programmes: t('Outcomes', '院校报录'),
    ...(review ? { catalogue: t('Catalogue', '招生目录') } : {}),
    fields: t('Disciplines', '学科'),
    retests: t('Written & retest scores', '初试与复试'),
    national: t('National trends', '全国趋势'),
  },
  civil: {
    geography: t('National exam · regions', '国考地区'),
    local: t('Provincial exams', '省考招录'),
    national: t('National trends', '国考趋势'),
  },
}))
function schoolMap() {
  historical.value = true
  collegeView.value = 'equity'
  window.scrollTo(0, 0)
}
function seeSchools(subpage) {
  schoolView.value = subpage
  collegeView.value = 'schools'
  window.scrollTo(0, 0)
}
const collegeTabs = computed(() => ({
  equity: t('By province', '省际比较'),
  schools: t('Universities', '院校查询'),
  atlas: t('Scores & papers', '一分一档'),
  ...(review ? { history: t('Archive', '往年分数') } : {}),
  national: t('National trends', '全国趋势'),
}))
const newDownloads = computed(() => [
  [
    'graduate-major-scores',
    t('Written and retest scores by programme', '分专业初试与复试统计'),
  ],
  [
    'disciplines',
    t(
      'Undergraduate and postgraduate disciplines',
      '全国分学科本科与研究生统计',
    ),
  ],
  [
    'graduate-regions',
    t('Postgraduate training by province', '各省研究生培养统计'),
  ],
  [
    'graduate-programmes',
    t('Graduate programmes and admission routes', '硕士分专业报考与录取渠道'),
  ],
  [
    'graduate-pku-plans',
    t('PKU planned recommendations', '北大计划及拟推免名额'),
  ],
  [
    'graduate-pku-indices',
    t('PKU recommendation indices', '北大拟推免差异指数'),
  ],
  [
    'civil-provinces',
    t('Recruitment and requirements by province', '国考分省招录与报考条件'),
  ],
  [
    'civil-cities',
    t('Recruitment and requirements by city', '国考分市招录与报考条件'),
  ],
  [
    'civil-shandong',
    t('Shandong · lists and workplaces', '山东省考 · 职位表及工作地点'),
  ],
  [
    'civil-shandong-indices',
    t('Shandong · eligibility indices', '山东省考 · 资格条件差异指数'),
  ],
  ['civil-local', t('Provincial exams by agency', '省考分单位招录计划')],
  [
    'civil-districts',
    t('Explicit district and county workplaces', '国考明确到区县的工作地点'),
  ],
  [
    'programme-checks',
    t('School and programme count checks', '院校与专业人数核对'),
  ],
  [
    'programme-sources',
    t('Programme coverage and sources', '专业数据覆盖与来源'),
  ],
  [
    'province-filings-2007-2026',
    t('2007–26 · Provincial filing records', '2007–2026 · 各省投档资料'),
  ],
  [
    'university-reports-2013-2023',
    t('2013–23 · University reports', '2013–2023 · 院校公开报告'),
  ],
  [
    'additional-university-labels',
    t('Additional institutions and campuses', '其他院校及校区'),
  ],
  [
    'shaanxi-first-batch-2018-2024',
    t('2018–24 · Shaanxi first-batch tables', '2018–2024 · 陕西本科一批表'),
  ],
  [
    'province-school-2010-2025',
    t(
      '2010–25 · Province × school, all 112 entries',
      '2010–2025 · 全部 112 校分省明细',
    ),
  ],
  [
    'university-indices',
    t(
      '2010–25 · Inequality by university and year',
      '2010–2025 · 逐校逐年不平等指标',
    ),
  ],
  [
    'allocation-indices',
    t('2010–25 · Annual provincial equity indices', '2010–2025 · 省际公平指标'),
  ],
  [
    'allocation-coverage',
    t(
      '2010–25 · Coverage, omissions and sources',
      '2010–2025 · 覆盖范围与来源',
    ),
  ],
  [
    'equity',
    t('Provincial equity indicators & benchmarks', '省际公平指标与参照值'),
  ],
  [
    'plans-2023',
    t(
      '2023 · Project 985 plans, 32 universities',
      '2023 年 · 32 所 985 高校分省计划',
    ),
  ],
  [
    'study-2024',
    t('2024 · Admission estimates from research', '2024 年 · 研究文献录取估计'),
  ],
  [
    'intakes-2024',
    t(
      '2024 · Plans and admissions, four institutions',
      '2024 年 · 四所院校计划与录取',
    ),
  ],
  [
    'shaanxi-2024',
    t(
      '2024 · Shaanxi first batch, plans and files',
      '2024 年 · 陕西本科一批计划与投档',
    ),
  ],
])
watchEffect(() => {
  const params = new URLSearchParams(route.value.split('?')[1] || '')
  schoolView.value = params.get('lookup') === 'series' ? 'series' : 'cutoffs'
  const slug = route.value.split('?')[0].slice(2)
  const keys =
    slug === 'civil'
      ? ['local', 'national']
      : [
          'programmes',
          'fields',
          'retests',
          'national',
          ...(review ? ['catalogue'] : []),
        ]
  view.value = keys.includes(params.get('view'))
    ? params.get('view')
    : 'geography'
  historical.value = true
  accessSettings.value = { ...settings }
  const cycle = params.get('cycle')
  if (plans.includes(cycle))
    Object.assign(accessSettings.value, {
      year: cycle,
      excludeSimulation: true,
    })
  const region = params.get('region')
  const year = params.get('year')
  collegeView.value =
    review && params.get('view') === 'history'
      ? 'history'
      : params.get('view') === 'national'
        ? 'national'
        : params.get('view') === 'schools'
          ? 'schools'
          : year || params.has('layer') || params.get('view') === 'atlas'
            ? 'atlas'
            : 'equity'
  regional.value = {
    region: Object.hasOwn(data.regional[years[0]], region)
      ? region
      : params.has('year') ||
          params.has('layer') ||
          params.get('view') === 'atlas'
        ? '江苏'
        : '山东',
    year: years.includes(year) ? year : years[0],
    metric: 'capacity',
  }
})
window.addEventListener('hashchange', () => {
  route.value = location.hash
  window.scrollTo(0, 0)
})
const page = computed(
  () => exams.find((k) => route.value.split('?')[0] === '#/' + k) || 'overview',
)
const home = computed(() => page.value === 'overview')
const isNational = computed(
  () =>
    !home.value &&
    (page.value === 'college' ? collegeView.value : view.value) === 'national',
)
function relevant([key]) {
  if (home.value || key === 'national') return true
  if (key.startsWith('civil-')) return page.value === 'civil'
  if (['legacy', 'disciplines'].includes(key) || key.startsWith('graduate-'))
    return page.value === 'graduate'
  return page.value === 'college'
}
const dark = ref(
  get('theme')
    ? get('theme') === 'dark'
    : matchMedia('(prefers-color-scheme: dark)').matches,
)
const dialog = ref(null),
  modal = ref('method')
function open(key) {
  modal.value = key
  dialog.value.showModal()
  dialog.value.scrollTop = 0
}
watchEffect(() => {
  document.documentElement.dataset.theme = dark.value ? 'dark' : 'light'
  document.documentElement.lang = zh.value ? 'zh-Hans' : 'en'
  document.title =
    labels.value[page.value] + ' · ' + t('Examination Equity', '考试公平观察')
  set('lang', zh.value ? 'zh' : 'en')
  set('theme', dark.value ? 'dark' : 'light')
})
const desc = computed(() => ({
  college: t(
    'How are university places distributed across candidate provinces?',
    '各省生源获得的招生名额，与当地学生规模是否相称？',
  ),
  graduate: t(
    'Explore where students study and how admissions vary by programme.',
    '研究生在哪里就读？不同院校和专业的报录情况有何差异？',
  ),
  civil: t(
    'Compare national exam workplaces or explore provincial recruitment by agency.',
    '按工作地点比较国考名额，或按招录单位查看省考计划和学历条件。',
  ),
}))
const modeTitle = computed(() => ({
  method: t('Methodology', '研究方法'),
  data: t('Data downloads', '数据下载'),
  sources: t('Sources', '数据来源'),
  discussion: t('Discussion', '讨论区'),
}))
const records = computed(() => Object.entries(data[page.value]).reverse())
const visits = ref(null)
const visitsUnavailable = ref(false)
const showCounter =
  isDashboard(location, review) &&
  navigator.doNotTrack !== '1' &&
  !navigator.globalPrivacyControl
if (showCounter) {
  const visit = createVisitTracker(
    window,
    (data) => {
      visits.value = data
      visitsUnavailable.value = false
    },
    () => {
      visitsUnavailable.value = true
    },
  )
  watch(page, visit, { immediate: true })
}
const exporting = ref('')
const exportFailed = ref(false)
async function exportData(kind) {
  if (exporting.value) return
  exporting.value = kind
  exportFailed.value = false
  try {
    await saveTable(kind)
  } catch {
    exportFailed.value = true
  } finally {
    exporting.value = ''
  }
}
async function saveTable(kind) {
  if (!['national', 'regional', 'legacy'].includes(kind)) {
    const { table } = await import('./downloads.js')
    const { rows, filename } = await table(kind)
    return download(rows, filename)
  }
  const rows = []
  if (kind === 'national') {
    rows.push([
      'Exam',
      'Cycle',
      'Registrations',
      'Written exam attendees',
      'Planned hires',
      'Recent graduate places',
      'Source',
      'Plan source',
    ])
    for (const k of exams)
      for (const [year, n] of Object.entries(data[k])) {
        const c = k === 'civil',
          p = c ? data.plans[year] : null
        rows.push([
          k,
          year,
          c ? '' : n,
          c ? n : '',
          p?.total,
          p?.recent,
          sources[k][year],
          c ? sources.plans[year] : '',
        ])
      }
  } else if (kind === 'regional') {
    rows.push([
      'Year',
      '地区',
      ...Object.keys(data.regional[years[0]]['北京']),
      'High school source',
      'Undergraduate source',
      'Postgraduate source',
    ])
    for (const [y, regions] of Object.entries(data.regional))
      for (const [key, r] of Object.entries(regions)) {
        const s = sources.regional[y]
        rows.push([
          y,
          key,
          ...Object.keys(data.regional[years[0]]['北京']).map((k) => r[k]),
          s.hs,
          s.ug,
          s.pg,
        ])
      }
  } else {
    rows.push(Object.keys(legacy[0]), ...legacy.map((r) => Object.values(r)))
  }
  download(rows, 'examination-equity-' + kind)
}
const modalSources = computed(() =>
  Object.entries(sources).filter(
    ([k]) =>
      home.value ||
      page.value === k ||
      (k === 'plans' && page.value === 'civil') ||
      (k === 'regional' && page.value !== 'civil'),
  ),
)
const sourceTitles = computed(() => ({
  ...labels.value,
  plans: t('Recruitment plans', '国考招录计划'),
  regional: t('Ministry of Education by region', '教育部分地区统计'),
}))

const archiveChoice = ref('')
</script>
<template>
  <header>
    <div class="shell navbar">
      <a class="brand" href="#/">{{
        t('Examination Equity', '考试公平观察')
      }}</a>
      <nav>
        <a
          v-for="(name, k) in labels"
          :key="k"
          :href="k === 'overview' ? '#/' : '#/' + k"
          :aria-current="page === k ? 'page' : null"
          >{{ k === 'civil' ? t('Civil service', '公考') : name }}</a
        >
      </nav>
      <div class="tools">
        <button @click="zh = !zh" class="language">
          <Globe2 :size="17" />{{ t('中文', 'EN') }}
        </button>
        <button
          class="icon"
          :aria-label="t('Toggle dark mode', '切换深色模式')"
          @click="dark = !dark"
        >
          <Sun v-if="dark" :size="19" /><Moon v-else :size="19" />
        </button>
      </div>
    </div>
  </header>
  <main class="shell" :class="page" :key="route">
    <a v-if="!home" class="back" href="#/"
      ><ArrowLeft :size="15" />{{ labels.overview }}</a
    >
    <div class="heading">
      <div>
        <h1 v-if="home">
          {{ t('Latest equity indicators', '最新考试公平指标') }}
        </h1>
        <h1 v-else>
          {{ titles[page]
          }}{{ t(page === 'civil' ? ' recruitment' : ' examination', '') }}
        </h1>
        <p>
          {{
            home
              ? t(
                  'Select an exam to compare provincial shares of places with their reference populations.',
                  '选择考试，查看各地名额与参照人口的分布。每项指标采用可比的最新年份。',
                )
              : desc[page]
          }}
        </p>
      </div>
      <div class="actions">
        <button class="btn" @click="open('method')">
          <BookOpen :size="16" />{{ modeTitle.method }}
        </button>
        <button class="btn primary" @click="open('data')">
          <Download :size="16" />{{ t('Get data', '下载数据') }}
        </button>
      </div>
    </div>
    <LatestEquity v-if="home" />
    <nav
      v-if="home && review"
      class="research-nav"
      :aria-label="t('Private review', '本地核查')"
    >
      <b>{{ t('Private review', '本地核查') }}</b>
      <a href="#/college?view=history">{{
        t('Historical scores', '历年分数')
      }}</a>
      <a href="#/graduate?view=catalogue">{{
        t('Graduate catalogue', '考研招生目录')
      }}</a>
      <a href="#/graduate?view=programmes">{{
        t('Outcomes and PKU plans', '报录与北大推免计划')
      }}</a>
      <a href="#/civil?view=local&region=湖南">{{
        t('Provincial recruitment', '各地省考')
      }}</a>
      <a href="#/civil?view=local&region=山东">{{
        t('Shandong recruitment', '山东省考')
      }}</a>
    </nav>
    <template v-if="page === 'graduate' || page === 'civil'">
      <nav class="college-nav" :aria-label="t('Analysis', '分析主题')">
        <button
          v-for="(label, id) in panels[page]"
          :key="id"
          :aria-pressed="view === id"
          @click="view = id"
        >
          {{ label }}
        </button>
      </nav>
      <KeepAlive :key="page">
        <RegionalEquity v-if="view === 'geography'" :exam="page" :key="page" />
        <GraduateProgrammes
          v-else-if="page === 'graduate' && view === 'programmes'"
        />
        <ReviewCatalogue
          v-else-if="review && page === 'graduate' && view === 'catalogue'"
        />
        <DisciplineEquity
          v-else-if="page === 'graduate' && view === 'fields'"
        />
        <LocalService
          :key="route"
          v-else-if="page === 'civil' && view === 'local'"
        />
      </KeepAlive>
    </template>
    <template v-if="page === 'college'">
      <div class="college-nav">
        <button
          v-for="(label, id) in collegeTabs"
          :key="id"
          :aria-pressed="collegeView === id"
          @click="collegeView = id"
        >
          {{ label }}
        </button>
      </div>
      <KeepAlive>
        <AccessHistory
          @other="historical = false"
          v-if="collegeView === 'equity' && historical"
          :settings="accessSettings"
          v-model:region="regional.region"
          @inspect="seeSchools('series')"
        />
        <div v-else-if="collegeView === 'equity'">
          <button
            class="btn"
            style="margin-bottom: 1rem"
            @click="historical = true"
          >
            ← {{ t('Back to 985 / 211', '返回 985 / 211') }}
          </button>
          <Opportunity v-model:region="regional.region" @schools="seeSchools" />
        </div>
        <SchoolExplorer
          :settings="accessSettings"
          @openSchool="schoolMap"
          v-model:lookup="schoolView"
          v-else-if="collegeView === 'schools'"
          v-model:region="regional.region"
        />
        <ReviewHistory v-else-if="review && collegeView === 'history'" />
        <ScoreMap v-else-if="collegeView === 'atlas'" :regional="regional" />
      </KeepAlive>
    </template>
    <details v-if="home" class="historical">
      <summary>
        {{ t('National trends and historical rankings', '全国趋势与历年排名') }}
      </summary>
      <div class="panels"><Trend /><Rank /></div>
    </details>
    <div v-if="isNational" id="national" class="panels">
      <Trend :key="page + '-trend'" :exam="page" />
      <Rank
        :key="page"
        :regional="page === 'college' ? regional : undefined"
        :exam="page"
      />
    </div>
    <template v-if="page === 'graduate' && view === 'retests'">
      <MajorScores />
      <details class="historical">
        <summary>
          {{
            t('Original study · pooled school samples', '原研究 · 院校汇总样本')
          }}
        </summary>
        <section id="retests" class="panel full">
          <div class="row controls">
            <h2>{{ t('Written scores and retests', '初试与复试') }}</h2>
            <select
              v-model="archiveChoice"
              :aria-label="t('Sample year', '样本年份')"
            >
              <option value="">{{ t('All samples', '全部样本') }}</option>
              <option
                v-for="y in [...new Set(legacy.map((r) => r.year))].sort()"
                :key="y"
              >
                {{ y }}
              </option>
            </select>
          </div>
          <p>
            {{
              t(
                'The original study covers selected programs. A positive correlation means higher scores tended to accompany admission. Only three samples support a paired comparison. An em dash marks insufficient retest coverage.',
                '原研究仅覆盖部分专业样本。相关系数为正表示得分越高者往往越可能被录取。仅三个样本支持配对比较，破折号表示复试数据不足。',
              )
            }}
          </p>
          <div class="scroll">
            <table>
              <thead>
                <tr>
                  <th>{{ t('Sample', '样本') }}</th>
                  <th>{{ t('Year', '年份') }}</th>
                  <th>{{ t('Records', '样本量') }}</th>
                  <th>{{ t('Admitted', '录取') }}</th>
                  <th>{{ t('Written r', '初试 r') }}</th>
                  <th>{{ t('Paired n', '配对数') }}</th>
                  <th>{{ t('Paired written r', '配对初试 r') }}</th>
                  <th>{{ t('Paired retest r', '配对复试 r') }}</th>
                </tr>
              </thead>
              <tbody>
                <tr
                  v-for="r in legacy.filter(
                    (v) => !archiveChoice || v.year === archiveChoice,
                  )"
                  :key="r.en + r.year"
                >
                  <td>{{ zh ? r.zh : r.en }}</td>
                  <td>{{ r.year }}</td>
                  <td>{{ r.n }}</td>
                  <td>{{ r.admitted }}</td>
                  <td>{{ r.written }}</td>
                  <td>{{ r.pairedN ?? '—' }}</td>
                  <td>{{ r.pairedWritten ?? '—' }}</td>
                  <td>{{ r.retest ?? '—' }}</td>
                </tr>
              </tbody>
            </table>
          </div>
          <p class="caption">
            {{
              t(
                'Compare the final two columns on the same applicants. No institution-wide conclusion or inference about educational background is possible.',
                '末两列基于同一批考生，不能据此推断整所学校的情况或判断是否存在学历背景歧视。',
              )
            }}
          </p>
          <p>
            {{
              t(
                'Source · Graduate-School-Equity-Analysis, original study workbooks by school and year.',
                '来源 · Graduate-School-Equity-Analysis 原研究分校分年工作簿。',
              )
            }}
          </p>
        </section>
      </details></template
    >
    <section v-if="isNational" class="panel full">
      <h2>{{ t('National figures and sources', '全国数据与来源') }}</h2>
      <p v-if="page === 'college'">
        {{
          t(
            'Historical registration figures are rounded. Counts may include applicants from previous years and vocational pathways. The 2002 series uses the retrospective estimate of 5.10 million.',
            '历年报名人数为约数，可包括往届生和职教等渠道考生。2002 年采用回顾统计的 510 万人。',
          )
        }}
      </p>
      <div class="scroll">
        <table>
          <thead>
            <tr>
              <th>{{ t('Exam cycle', '考试年度') }}</th>
              <th>{{ measure(page) }}</th>
              <th>{{ t('Annual change', '同比') }}</th>
              <th>{{ t('Source', '来源') }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="[year, n] in records" :key="year">
              <td>{{ year }}</td>
              <td>{{ number(n) }}</td>
              <td>
                {{
                  data[page][year - 1]
                    ? signed((n / data[page][year - 1] - 1) * 100) + '%'
                    : '—'
                }}
              </td>
              <td>
                <a :href="sources[page][year]" target="_blank" rel="noreferrer"
                  >{{ t('Report', '年度报道') }} ↗</a
                >
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      <button class="more" @click="open('sources')">
        {{ t('All sources', '全部来源') }} <ExternalLink :size="14" />
      </button>
    </section>
    <section
      v-if="showCounter"
      class="visit-totals"
      :aria-label="t('Visit statistics', '访问统计')"
    >
      <p v-if="visitsUnavailable" role="status">
        {{
          t(
            'Visit totals are temporarily unavailable.',
            '访问统计暂时无法加载。',
          )
        }}
      </p>
      <template v-else>
        <dl aria-live="polite" :aria-busy="!visits">
          <div class="visit-all">
            <dt><Users :size="17" />{{ t('Total visits', '累计访问量') }}</dt>
            <dd>{{ visits ? number(visits.visits) : '…' }}</dd>
          </div>
          <div
            v-for="key in exams"
            :key="key"
            :class="{ current: page === key }"
          >
            <dt>
              {{ key === 'civil' ? t('Civil service', '考公') : labels[key] }}
            </dt>
            <dd>{{ visits ? number(visits[key]) : '…' }}</dd>
          </div>
        </dl>
        <p>
          {{
            t(
              'Each tab session counts once overall and once for each exam opened. Exam counts can overlap.',
              '每个标签页会话计入总量一次，访问同一考试板块只计一次。各板块访问量可重叠。',
            )
          }}
        </p>
      </template>
    </section>
    <div class="bottomline">
      <button @click="open('sources')">
        <Database :size="16" />{{ t('Data sources', '数据来源') }}
      </button>
      <button @click="open('discussion')">
        <MessageSquareText :size="16" />{{ t('Discussion', '讨论区') }}
      </button>
    </div>
  </main>
  <footer class="shell">
    <span>{{ t('Examination Equity', '考试公平观察') }}</span><a
      :href="repo"
      target="_blank"
      rel="noreferrer"
      >GitHub <ArrowUpRight :size="14"
    /></a>
  </footer>
  <dialog ref="dialog" @click.self="dialog.close()">
    <article>
      <div class="row">
        <h2>{{ modeTitle[modal] }}</h2>
        <button
          class="icon"
          :aria-label="t('Close', '关闭')"
          @click="dialog.close()"
        >
          <X :size="20" />
        </button>
      </div>
      <template v-if="modal === 'method'">
        <h3>{{ t('What do the rankings measure?', '排名衡量什么？') }}</h3>
        <p>
          {{
            t(
              'Equality here means similarity to a stated benchmark. Equity also depends on need, resources and barriers. The data cannot determine whether an individual was treated fairly.',
              '这里的平等用与给定参照值的接近程度衡量。公平还取决于需求、资源和障碍。汇总数据无法判断个人是否受到公平对待。',
            )
          }}
        </p>
        <h3>
          {{ t('Access by candidate province', '按生源省份衡量机会差异') }}
        </h3>
        <p>
          {{
            t(
              'Divide each province’s share of places by its share of the reference population. At 1× these shares match. Dissimilarity is half the sum of absolute share gaps. The weighted Gini compares places per person across all pairs of provinces, weighted by their reference populations. Zero means proportional allocation for both indices.',
              '代表比为名额份额除以参照人群份额，1 倍表示两者相等。差异指数为各省份额差绝对值之和的一半。加权基尼比较各省人均名额的两两差距，按参照人数加权。两项指数均以 0 表示完全按比例分配。',
            )
          }}
        </p>
        <p>
          {{
            t(
              'The annual series covers 2010–25, with gaps. The separate 2023 study covers 32 universities. The 2024 study reports separate estimates. Only the university tables pair plans with admissions for the same year and scope. First-batch filing counts describe an earlier stage.',
              '历年表覆盖 2010–2025 年，部分地区缺失。单独的 2023 年汇编只覆盖 32 校，2024 年录取估计来自另一篇研究。仅在院校表中对照同年同口径的计划与录取。一本投档是录取前的环节。',
            )
          }}
        </p>
        <h3>
          {{
            t(
              'Intake concentration by school location',
              '按学校所在地计算招生集中度',
            )
          }}
        </h3>
        <p>
          {{
            t(
              'Divide the region’s share of national intake by its share of graduates at the preceding stage. A value of 1× means the shares match. This compares geographic concentration. A low or high ratio alone cannot establish unequal treatment.',
              '本地招生数占全国的份额除以本地上一阶段毕业生数占全国的份额。1 倍表示两项份额相同。指标衡量地理集中程度，不能单独判断是否存在不公平待遇。',
            )
          }}
        </p>
        <p>
          {{
            t(
              'For Gaokao these counts cover regular undergraduate entrants and regular high school graduates. For graduate study they cover master’s entrants at universities and research institutes, and regular undergraduate graduates and completers. People move between regions and apply in different years. Neither ratio measures acceptance or migration.',
              '高考比较普通本科招生与普通高中毕业人数。考研比较高校及科研机构硕士招生与普通本科毕（结）业人数。考生可跨省或跨年报考，不能据此计算录取率或净流入。',
            )
          }}
        </p>
        <p>
          <a
            href="https://news.ustb.edu.cn/info/2418/64356.htm"
            rel="noreferrer"
            target="_blank"
            style="color: var(--green); text-decoration: underline"
            >{{
              t(
                'University of Science and Technology Beijing, 2024',
                '北京科技大学 2024 级新生数据',
              )
            }}
            ↗</a
          >
          {{
            t(
              'The university admitted more undergraduates from Hebei and Henan individually than from Beijing. Among its 3,925 incoming master’s students, 840 entered by recommendation. This illustrates how cross-province recruitment and multiple admission routes affect the totals.',
              '该校本科录取人数按生源地排序，河北和河南均高于北京。3,925 名硕士新生中有 840 人通过推免入学。这个例子说明了跨省招生和不同入学途径对统计口径的影响。',
            )
          }}
        </p>
        <p>
          {{
            t(
              'Historical tables before 2021 combine undergraduate and short-cycle female enrollment. Those years are excluded from gender comparisons.',
              '2021 年以前的表格合并统计本专科女生，性别比较不纳入这些年份。',
            )
          }}
        </p>
        <h3>{{ t('Gaokao score bands', '高考一分一档') }}</h3>
        <p>
          {{
            t(
              'Each table refers to one regional track. Subtract the previous cumulative count from the current count to get the band size. The next rank after the previous total starts the interval. Grouped scores share one interval. The map only colors exact cumulative thresholds on the selected track and scale. Larger cohorts can have more high scorers. Even with the same core paper, electives, grading and bonus points differ.',
              '各表按地区、科类单独计算。本档人数为本档与上一档累计人数之差，位次区间从上一档累计人数加一开始。合并档不拆分。热力图只为相同科类、满分且累计人数明确的分数线着色。考生规模会影响高分人数，同卷地区的选考、赋分与加分政策也可能不同。',
            )
          }}
        </p>
        <p>
          {{
            t(
              'The standard archive covers Guangxi in 2006–16, Guangdong in 2010 and Hubei in 2016. Coverage reaches 29 regions in 2021–23 and 30 in 2024–26. The map reports coverage for the selected year. Some early tables retain only a central range and a combined upper band. The map uses the same simplified boundaries for all years.',
              '标准版收录 2006–2016 年广西、2010 年广东及 2016 年湖北的分档。各年度收录地区数见地图。2021–2023 年每年 29 个，2024–2026 年每年 30 个。部分早期分数表仅保留中间分数段，并合并高分档。各年份均使用同一套简化边界。',
            )
          }}
        </p>
        <h3>{{ t('Representation', '群体代表性') }}</h3>
        <p>
          {{
            t(
              'Subtract the female share at the previous stage from the share at the next stage, in percentage points. This compares all enrolled students in each stage, including doctoral students for postgraduate study. It does not track individuals or applicants.',
              '后一阶段在校女生占比减去前一阶段占比，以百分点表示。研究生含博士。比较基于不同阶段全体在校生，不追踪同一批学生或申请人。',
            )
          }}
        </p>
        <h3>{{ t('Civil service', '国考') }}</h3>
        <p>
          {{
            t(
              'Rank cycles by the share of planned hires set aside for recent graduates, highest first, or by attendees per planned hire, lowest first. More reserved positions favor one group and limit others. Published totals are rounded. A cycle can begin in the preceding calendar year.',
              '按应届生招录计划占比从高到低，或按每个计划对应实考人数从低到高排列。定向岗位扩大一部分群体的机会，同时限制其他群体。公开总数经过取整。招录年度可在前一自然年启动。',
            )
          }}
        </p>
        <h3>{{ t('Graduate samples', '考研样本') }}</h3>
        <p>
          {{
            t(
              'Pearson correlation with the recorded binary admission outcome. Each sample has at least 100 valid written scores and 20 outcomes of each kind. Paired comparisons require those thresholds and at least 90% positive numeric retest coverage. Missing scores are excluded.',
              '按录取状态（0 或 1）计算皮尔逊相关系数。每组至少包含 100 个有效初试成绩，录取、未录取各至少 20 人。配对比较也需满足上述条件，且有效复试正分覆盖率不低于 90%。剔除缺失成绩。',
            )
          }}
        </p>
        <h3>{{ t('Privacy and visits', '隐私与访问统计') }}</h3>
        <p>
          {{
            t(
              'Language and theme are saved on your device. The dashboard marks each tab’s first visit and the first opening of each exam in session storage. It sends only the event names to a separate Cloudflare counter hosted on ChatGPT Sites. The database stores four totals. Hosting providers may process request metadata. Do Not Track and Global Privacy Control disable counting. GitHub hosts discussions separately.',
              '语言和主题保存在本机。每个标签页会话仅标记首次访问和各考试板块的首次打开。网站只将事件名称发往由 ChatGPT Sites 托管的独立 Cloudflare 计数器，数据库仅保存四项累计数。托管服务商可能处理请求元数据。开启“请勿跟踪”或“全球隐私控制”时不计数。讨论区由 GitHub 独立托管。',
            )
          }}
        </p>
      </template>
      <template v-if="modal === 'data'">
        <p v-if="exportFailed" role="alert">
          {{ t('Download failed. Please retry.', '下载失败，请重试。') }}
        </p>
        <p>
          {{
            t(
              'Download aggregate data as UTF-8 CSV. Each exam page also offers a filtered ranking export.',
              '下载 UTF-8 CSV 汇总数据。各考试分页还可以导出筛选后的排名。',
            )
          }}
        </p>
        <button
          class="file"
          v-for="[key, name] in [
            [
              'national',
              t('National participation and hiring', '全国考试人数与招录计划'),
            ],
            [
              'scores',
              t(
                'Gaokao score bands, ' +
                  mapYears.at(-1) +
                  '–' +
                  mapYears[0] +
                  ' (partial)',
                '高考一分一档，' +
                  mapYears.at(-1) +
                  '–' +
                  mapYears[0] +
                  ' 年（部分地区）',
              ),
            ],
            ['regional', t('Regional education statistics', '各地区教育统计')],
            ...newDownloads,
            ['legacy', t('Graduate study samples', '考研样本汇总')],
          ].filter(relevant)"
          :key="key"
          :disabled="!!exporting"
          @click="exportData(key)"
        >
          <FileText :size="18" />{{
            exporting === key ? t('Preparing CSV…', '正在生成 CSV…') : name
          }}<Download :size="16" />
        </button>
      </template>
      <template v-if="modal === 'sources'">
        <p>
          {{
            t(
              'Official statistical tables and public reports, grouped by exam cycle. Archived links may move. Original graduate samples are available here only as aggregates.',
              '按考试年度整理教育部统计表及公开报道。历史链接可能变更。原考研项目仅展示汇总结果。',
            )
          }}
        </p>
        <details v-if="home || page === 'college'">
          <summary>
            {{ t('Gaokao allocation and admissions', '高考名额分配与录取')
            }}<ChevronDown :size="16" />
          </summary>
          <div class="links">
            <a :href="origin" target="_blank" rel="noreferrer"
              >2017–25 · Gaokao Compass ↗</a
            >
            <a
              v-for="(label, k) in {
                plans: '2023 · 32 校计划',
                study: '黄温瑞 · 表 1',
                985: '教育部 · 985',
                211: '教育部 · 211',
                sn1: '陕西 · 文史',
                sn2: '陕西 · 理工',
                bdic: '北工大都柏林',
                xa: '西安航空学院',
                ha: '河南城建学院',
                fj: '福州大学至诚学院',
              }"
              :key="k"
              :href="intakeLinks[k]"
              target="_blank"
              rel="noreferrer"
              >{{ label }} ↗</a
            >
          </div>
        </details>
        <details v-if="home || page === 'college'">
          <summary>
            {{ t('Gaokao scores and paper types', '高考分档与卷型')
            }}<ChevronDown :size="16" />
          </summary>
          <p>
            {{
              t(
                'Score tables link to exam authorities or secondary compilations. Check regional authority releases before making application decisions.',
                '分数表来自考试院及二手汇编，每张表均附来源。报考请以当地考试院公告为准。',
              )
            }}
          </p>
          <div class="links">
            <a
              href="https://huggingface.co/datasets/choucsan/Gaokao-Compass-11M"
              target="_blank"
              rel="noreferrer"
              >Gaokao Compass ↗</a
            ><a
              :href="repo + '/blob/main/data/GaokaoCompass-LICENSE.txt'"
              target="_blank"
              rel="noreferrer"
              >MIT © 2025 choucisan ↗</a
            >
          </div>
          <div class="links">
            <a
              href="https://www.gaosan5.com/rank/"
              target="_blank"
              rel="noreferrer"
              >高三网 ↗</a
            ><a
              href="https://aisou.yydl.com/tools/yifenyiduan/xinjiang.html"
              target="_blank"
              rel="noreferrer"
              >{{ t('Xinjiang 2026', '新疆 2026') }} ↗</a
            >
          </div>
          <div class="links">
            <b>{{ t('Papers', '试卷') }}</b><a
              v-for="(url, y) in papers"
              :key="y"
              :href="url"
              target="_blank"
              rel="noreferrer"
              >{{ y }} ↗</a
            >
          </div>
        </details>
        <details v-for="[k, obj] in modalSources" :key="k">
          <summary>{{ sourceTitles[k] }}<ChevronDown :size="16" /></summary>
          <div
            v-for="[year, url] in Object.entries(obj).reverse()"
            :key="year"
            class="links"
          >
            <b>{{ year }}</b>
            <template v-if="k === 'regional'"
              ><a
                v-for="sub in ['hs', 'ug', 'pg']"
                :href="url[sub]"
                :key="sub"
                target="_blank"
                rel="noreferrer"
                >{{
                  {
                    hs: t('High school', '高中'),
                    ug: t('Undergrad', '本科'),
                    pg: t('Postgrad', '研究生'),
                  }[sub]
                }}
                ↗</a
              ></template
            >
            <a v-else :href="url" target="_blank" rel="noreferrer"
              >{{ url.split('/')[2] }} ↗</a
            >
          </div>
        </details>
      </template>
      <template v-if="modal === 'discussion'">
        <p>
          {{
            t(
              'Read comments or add a correction in GitHub Issues. A GitHub account is required to post. All posts are public. Please leave out names, application numbers and personal results.',
              '前往 GitHub Issues 浏览评论或提交更正。发言需要 GitHub 账号。内容公开，请勿发布姓名、考号与个人成绩。',
            )
          }}
        </p>
        <a
          class="file"
          :href="repo + '/issues'"
          target="_blank"
          rel="noreferrer"
          ><MessageSquareText :size="18" />{{ t('Read discussions', '浏览讨论')
          }}<ExternalLink :size="16"
        /></a>
        <a
          class="file"
          :href="
            repo +
            '/issues/new?title=' +
            encodeURIComponent('[' + labels[page] + '] ')
          "
          target="_blank"
          rel="noreferrer"
          ><FileText :size="18" />{{ t('Start a discussion', '发起讨论')
          }}<ExternalLink :size="16"
        /></a>
      </template>
    </article>
  </dialog>
</template>
