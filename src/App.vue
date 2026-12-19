<script setup>
import { ref, computed, watchEffect, onMounted } from 'vue'
import {
  Moon,
  Sun,
  Globe2,
  BookOpen,
  Download,
  ArrowUpRight,
  ArrowDownRight,
  Users,
  MessageSquareText,
  ExternalLink,
  FileText,
  X,
  ChevronDown,
  ArrowLeft,
  Database,
} from 'lucide-vue-next'
import { zh, t, labels, titles, get, set, measure, scale } from './i18n'
import {
  data,
  exams,
  sources,
  legacy,
  download,
  number,
  signed,
  analyze,
  years,
} from './analysis'
import ScoreMap from './ScoreMap.vue'
import { allScores, papers } from './scores'
import Rank from './Rank.vue'
import Trend from './Trend.vue'
import Art from './Art.vue'
const repo = 'https://github.com/yuruotao/examination-equity'
const route = ref(location.hash)
const regional = ref(null)
watchEffect(() => {
  const params = new URLSearchParams(route.value.split('?')[1] || '')
  const region = params.get('region')
  const year = params.get('year')
  regional.value = {
    region: Object.hasOwn(data.regional[years[0]], region) ? region : '江苏',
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
const cards = exams.map((k) => {
  const year = Object.keys(data[k]).at(-1),
    n = data[k][year]
  return { k, year, n, change: 100 * (n / data[k][year - 1] - 1) }
})
const desc = computed(() => ({
  college: t(
    'Explore Gaokao scores, exam papers and access to undergraduate education by region.',
    '对比各地高考一分一档、试卷类型、本科招生规模与女性代表性。',
  ),
  graduate: t(
    'Compare master’s intake across regions and examine the role of written and retest scores.',
    '比较各地区硕士招生规模，探索初试与复试成绩和录取结果的关系。',
  ),
  civil: t(
    'Compare national recruitment, competition and eligibility for recent graduates.',
    '比较国考招录计划、岗位竞争与应届毕业生报考机会。',
  ),
}))
const modeTitle = computed(() => ({
  method: t('Methodology', '研究方法'),
  data: t('Data downloads', '数据下载'),
  sources: t('Sources', '数据来源'),
  discussion: t('Discussion', '讨论区'),
}))
const records = computed(() => Object.entries(data[page.value]).reverse())
const visits = ref(null),
  localVisits = ref(Number(get('visits')) || 0)
const endpoint = import.meta.env.VITE_COUNTER_URL
onMounted(async () => {
  if (navigator.doNotTrack === '1' || navigator.globalPrivacyControl) return
  try {
    const first = !sessionStorage.getItem('ee.seen')
    if (first) {
      sessionStorage.setItem('ee.seen', '1')
      set('visits', String(++localVisits.value))
    }
    if (endpoint && location.origin === 'https://yuruotao.github.io') {
      const res = await fetch(endpoint, {
        method: first ? 'POST' : 'GET',
        credentials: 'omit',
        referrerPolicy: 'no-referrer',
        signal: AbortSignal.timeout(6000),
      })
      const value = (await res.json()).visits
      if (res.ok && Number.isSafeInteger(value)) visits.value = value
    }
  } catch {}
})
function exportData(kind) {
  if (kind === 'scores') return download(allScores(), 'gaokao-scores')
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
        rows.push([y, key, ...Object.values(r), s.hs, s.ug, s.pg])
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
const example = computed(() => analyze('college', years[0]).national.toFixed(2))
const archiveChoice = ref('')
</script>
<template>
  <header>
    <div class="shell navbar">
      <a class="brand" href="#/"
        ><svg width="37" height="37" viewBox="0 0 38 38" aria-hidden="true">
          <path
            fill="currentColor"
            d="M1 7l7 3v17l10 4v5L1 29zm36 0-7 3v17l-10 4v5l17-7zM11 4l7 3v21l-7-3zm16-3-7 3v24l7-3z"
          /></svg
        >{{ t('Examination Equity', '考试公平观察') }}</a
      >
      <nav>
        <a
          v-for="(name, k) in labels"
          :key="k"
          :href="k === 'overview' ? '#/' : '#/' + k"
          :aria-current="page === k ? 'page' : null"
          >{{ name }}</a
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
          {{ t('Examination equity in China', '中国考试公平观察') }}
        </h1>
        <h1 v-else>
          {{ titles[page]
          }}{{ t(page === 'civil' ? ' recruitment' : ' examination', '') }}
        </h1>
        <p>
          {{
            home
              ? t(
                  'Compare participation, access and representation across three national exams.',
                  '比较高考、考研与国考的参与规模、机会分布和群体代表性。',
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
    <div class="cards" v-if="home">
      <a
        v-for="c in cards"
        :key="c.k"
        :href="'#/' + c.k"
        :class="['panel', 'examcard', c.k]"
      >
        <div class="cardtitle">
          <i></i>{{ titles[c.k] }}<ArrowUpRight class="corner" :size="20" />
        </div>
        <div class="num">{{ scale(c.n) }}</div>
        <div class="sourceyear">{{ c.year }} · {{ measure(c.k) }}</div>
        <div class="delta">
          <strong
            ><component
              :is="c.change < 0 ? ArrowDownRight : ArrowUpRight"
              :size="15"
            />{{ Math.abs(c.change).toFixed(1) }}%</strong
          >{{ t('vs. ', '较 ') + (+c.year - 1) + t('', ' 年') }}
        </div>
        <Art class="art" :exam="c.k" />
      </a>
    </div>
    <ScoreMap v-if="page === 'college'" :regional="regional" />
    <div class="panels">
      <Trend :exam="home ? undefined : page" />
      <Rank
        :regional="page === 'college' ? regional : undefined"
        :exam="home ? undefined : page"
      />
    </div>
    <section v-if="page === 'graduate'" class="panel full">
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
    </section>
    <section v-if="!home" class="panel full">
      <h2>{{ t('National figures and sources', '全国数据与来源') }}</h2>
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
    <div class="bottomline">
      <div>
        <Users :size="17" /><span>{{
          visits != null
            ? t('Site visits', '全站访问次数')
            : t('Visits on this browser', '本浏览器访问次数')
        }}</span>
        <b>{{ visits != null ? number(visits) : localVisits || '—' }}</b>
      </div>
      <button @click="open('sources')">
        <Database :size="16" />{{ t('Data sources', '数据来源') }}
      </button>
      <button @click="open('discussion')">
        <MessageSquareText :size="16" />{{ t('Discussion', '讨论区') }}
      </button>
    </div>
  </main>
  <footer class="shell">
    <span
      >{{ t('Independent research project', '独立研究项目') }} ·
      {{ t('Examination Equity', '考试公平观察') }}</span
    ><a :href="repo" target="_blank" rel="noreferrer"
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
        <h3>{{ t('Regional capacity', '地区招生规模') }}</h3>
        <p>
          {{
            t(
              'For college, divide regular undergraduate entrants by regular high school graduates in the same region and year. For graduate study, divide master’s entrants by regular undergraduate graduates and completers. Multiply by 100 and subtract the national ratio calculated from totals.',
              '高考用同年同地区普通本科招生数除以普通高中毕业生数，考研用硕士招生数除以普通本科毕（结）业生数。乘以 100 后减去全国总量计算的比值。',
            )
          }}
        </p>
        <p>
          {{
            t('The national college ratio in ', '全国普通本科在 ') +
            years[0] +
            t(' was ', ' 年的比值为 ') +
            example +
            t(
              ' per 100. Positive gaps indicate more local capacity relative to the benchmark. Rank 1 has the smallest absolute gap. People move across regions and admission routes vary, so this is not an acceptance rate.',
              ' 人／百人。正值表示相对全国的本地招生规模较大。绝对差值最小者排第一。跨省流动和多种招生途径使该比值不能代表录取率。',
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
              'This site stores language, theme and a visit count on your device. One browser tab session counts once. When enabled, the site counter receives a request without a visitor ID. Privacy signals disable counting. GitHub hosts public discussions separately.',
              '本站在本机保存语言、主题与访问次数。每个浏览器标签页会话计一次。启用全站计数后，计数请求不含访客标识。开启隐私保护信号时停止计数。公开讨论由 GitHub 独立托管。',
            )
          }}
        </p>
      </template>
      <template v-if="modal === 'data'">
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
              t('Gaokao score bands, 2024–26', '高考一分一档，2024–2026 年'),
            ],
            ['regional', t('Regional education statistics', '各地区教育统计')],
            ['legacy', t('Graduate study samples', '考研样本汇总')],
          ]"
          :key="key"
          @click="exportData(key)"
        >
          <FileText :size="18" />{{ name }}<Download :size="16" />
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
            {{ t('Gaokao scores and paper types', '高考分档与卷型')
            }}<ChevronDown :size="16" />
          </summary>
          <p>
            {{
              t(
                'Secondary compilations. Each score table links to its source. Check regional authority releases before making application decisions.',
                '分数表为二手汇编，每张表均附来源。报考请以当地考试院公告为准。',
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
            <b>{{ t('Papers', '试卷') }}</b
            ><a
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
