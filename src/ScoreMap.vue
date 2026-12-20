<script setup>
import { computed, ref, watch, nextTick } from 'vue'
import { Download, ChevronDown, ArrowUpRight, Info } from 'lucide-vue-next'
import { zh, t } from './i18n'
import ProvinceMap from './ProvinceMap.vue'
import {
  names,
  sources,
  number,
  years,
  genderYears,
  download,
  signed,
  rank,
} from './analysis'
import {
  archive,
  loadYear,
  cycles,
  papers,
  lookup,
  compare,
  bandAt,
  ranks,
  range,
  headings,
  scoreRows,
} from './scores'

const props = defineProps({ regional: { type: Object, required: true } })
const region = computed({
  get: () => props.regional.region,
  set: (key) => (props.regional.region = key),
})
const settings = new URLSearchParams(location.hash.split('?')[1] || '')
const cycle = ref(
  cycles.includes(settings.get('year')) ? settings.get('year') : cycles[0],
)
const layer = ref(settings.get('layer') === 'capacity' ? 'academic' : 'score')
const academic = computed(() => layer.value === 'academic')
const metric = computed({
  get: () => (academic.value ? props.regional.metric : layer.value),
  set: (m) => {
    if (['capacity', 'gender'].includes(m)) {
      if (m === 'gender' && !genderYears.includes(props.regional.year))
        props.regional.year = genderYears[0]
      props.regional.metric = m
      layer.value = 'academic'
    } else layer.value = m
  },
})
const loadingYear = ref('')
const failedYear = ref('')
async function changeYear(y) {
  if (academic.value) {
    props.regional.year = y
    return
  }
  loadingYear.value = y
  failedYear.value = ''
  try {
    await loadYear(y)
    if (loadingYear.value === y) cycle.value = y
  } catch {
    if (loadingYear.value === y) failedYear.value = y
  } finally {
    if (loadingYear.value === y) loadingYear.value = ''
  }
}
const year = computed(() =>
  academic.value ? props.regional.year : cycle.value,
)
const expanded = ref(false)
const score = ref(600),
  samePaper = ref(false),
  detail = ref(null),
  scroller = ref(null)
const meta = computed(() => archive[cycle.value][region.value])
const covered = computed(() =>
  Object.keys(archive[cycle.value]).filter((k) =>
    Object.values(archive[cycle.value][k].tracks).some(Boolean),
  ),
)
watch(
  cycle,
  (_, previous) => {
    if (!previous && settings.has('region')) return
    if (
      metric.value === 'score' &&
      !covered.value.includes(region.value) &&
      covered.value.length
    )
      region.value = covered.value[0]
  },
  { immediate: true },
)
const subjects = computed(() => Object.keys(meta.value.tracks))
const preferred = ref(
  subjects.value.includes(settings.get('track'))
    ? settings.get('track')
    : '物理类',
)
const track = computed({
  get: () =>
    subjects.value.includes(preferred.value)
      ? preferred.value
      : subjects.value[0],
  set: (v) => (preferred.value = v),
})
const table = computed(() => meta.value.tracks[track.value])
const bands = computed(() => table.value?.bands)
const hit = computed(() => lookup(bands.value, score.value))
const label = (k) => (zh.value ? k : names[k])
const subject = (k) =>
  t(
    {
      综合: 'Combined',
      物理类: 'Physics',
      历史类: 'History',
      理科: 'Science',
      文科: 'Humanities',
    }[k],
    k,
  )
function paper(k) {
  if (!k) return t('Paper unavailable', '卷型资料暂缺')
  if (k === '混合' || k === '鲁混') return t('Mixed', '混合卷')
  if (k === '大纲') return t('National · old syllabus', '全国大纲卷')
  if (names[k]) return label(k) + t(' paper', '卷')
  const en = { 甲: 'A', 乙: 'B', 新I: 'New I', 新II: 'New II' }[k] || k
  return t(
    'National ' + en,
    k.startsWith('新') ? '新高考' + k.slice(1) + '卷' : '全国' + k + '卷',
  )
}
const paperKeys = computed(() =>
  [
    ...new Set(
      Object.values(archive[cycle.value])
        .map((m) => m.paper)
        .filter(Boolean),
    ),
  ].sort(),
)
const paperColors = {
  III: '#803b69',
  乙: '#3a7186',
  新I: '#267381',
  新II: '#7b5526',
  大纲: '#213f5e',
  鲁混: '#526875',
  江苏: '#734468',
  广东: '#734468',
  浙江: '#34485d',
  I: '#213f5e',
  II: '#445fa0',
  甲: '#975982',
  北京: '#a84a24',
  天津: '#92621e',
  上海: '#734fb3',
  混合: '#526875',
}
const heat = ['#e0e8f1', '#afc6df', '#759dc8', '#3e6d9f', '#234365', '#142538']
const diverge = [
  '#a64d1f',
  '#dd9a68',
  '#f5d5ad',
  '#d7e2ed',
  '#7498bf',
  '#1f3b58',
]
const cuts = [0.75, 0.9, 1, 1.1, 1.25]
const concentrationLabels = [
  '<0.75',
  '0.75–<0.9',
  '0.9–<1',
  '1–<1.1',
  '1.1–<1.25',
  '≥1.25',
]
const colors = computed(() => (academic.value ? diverge : heat))
const modes = computed(() => ({
  score: t('Score heatmap', '分数热力图'),
  paper: t('Exam papers', '试卷类型'),
  capacity: t('Intake concentration', '招生集中度'),
  gender: t('Gender gap', '性别差距'),
}))
const why = computed(() => ({
  scale: t('Different score scale', '满分不同'),
  paper: t('Different paper', '卷型不同'),
  track: t('Different track', '科类不同'),
  missing: t('No data', '暂无数据'),
  outside: t('Score unavailable', '无此分数档'),
  grouped: t('Grouped scores', '合并分档'),
}))
const rows = computed(() =>
  compare({
    year: year.value,
    region: region.value,
    track: track.value,
    score: score.value,
    metric: metric.value,
    samePaper: samePaper.value,
  }),
)
const index = computed(() =>
  Object.fromEntries(rows.value.map((r) => [r.key, r])),
)
const current = computed(() => index.value[region.value])
const visible = computed(() => rows.value.filter((r) => r.value != null))
const peers = computed(() =>
  metric.value === 'score'
    ? rank(visible.value, (r) => -r.value).map((r) => ({
        ...r,
        band: lookup(
          archive[year.value][r.key].tracks[track.value].bands,
          score.value,
        ),
      }))
    : [],
)
function showAvailable() {
  region.value = covered.value[0]
  preferred.value = subjects.value.find((k) => meta.value.tracks[k])
}
function savePeers() {
  download(
    [
      [
        'Year',
        'Order by count',
        'Region',
        '地区',
        'Paper',
        'Track',
        'Max',
        'Threshold',
        'In band',
        'At or above',
        'Source',
      ],
      ...peers.value.map((r) => [
        year.value,
        r.rank,
        names[r.key],
        r.key,
        r.paper,
        track.value,
        meta.value.max,
        score.value,
        r.band.count,
        r.value,
        archive[year.value][r.key].tracks[track.value].url,
      ]),
    ],
    [
      'gaokao',
      year.value,
      track.value,
      meta.value.max,
      score.value,
      'regions',
    ].join('-'),
  )
}
const limits = computed(() => {
  const values = visible.value.map((r) => r.value)
  if (!values.length || metric.value === 'paper') return [0, 0]
  const min = Math.min(...values),
    max = Math.max(...values)
  const abs = Math.max(Math.abs(min), Math.abs(max))
  return metric.value === 'gender' ? [-abs, abs] : [min, max]
})
const fmt = (v) =>
  metric.value === 'gender'
    ? signed(v)
    : metric.value === 'capacity'
      ? v.toFixed(2) + '×'
      : number(v)
const showValue = (r) =>
  r.reason
    ? why.value[r.reason]
    : metric.value === 'paper'
      ? paper(r.paper)
      : fmt(r.value)
const cells = computed(() =>
  Object.keys(names).map((key) => {
    const r = index.value[key]
    const [min, max] = limits.value
    const style = metric.value === 'paper'
    const bin =
      metric.value === 'capacity'
        ? cuts.filter((c) => r.value >= c).length
        : max === min
          ? 3
          : Math.min(5, Math.floor(((r.value - min) * 6) / (max - min)))
    const fill = r.reason
      ? 'var(--soft)'
      : style
        ? paperColors[r.paper]
        : colors.value[bin]
    const ink = r.reason
      ? 'var(--muted)'
      : style || (academic.value ? bin === 0 || bin === 5 : bin >= 4)
        ? '#fff'
        : '#15273a'
    return {
      key,
      missing: !!r.reason,
      fill,
      ink,
      title:
        label(key) +
        ' · ' +
        showValue(r) +
        (r.paper && !style ? ' · ' + paper(r.paper) : ''),
    }
  }),
)
const caption = computed(() => {
  if (metric.value === 'capacity')
    return t(
      'Undergraduate intake concentration · 1× = equal shares',
      '普通本科招生集中度 · 1 倍表示两项份额相等',
    )
  if (metric.value === 'gender')
    return t(
      'Female share in undergraduate education minus high school, pp',
      '本科与高中在校生女生占比之差（百分点）',
    )
  if (metric.value === 'paper')
    return t('Chinese, mathematics and English', '语文、数学、英语试卷')
  return (
    t('Scoring ≥ ', '达到或超过 ') +
    (score.value === '' ? '—' : score.value) +
    t(' points', ' 分的人数') +
    ' · ' +
    subject(track.value) +
    (meta.value.max ? ' · ' + meta.value.max + t(' max', ' 分制') : '')
  )
})
const paperNote = computed(() => {
  if (!meta.value.paper)
    return table.value
      ? t(
          'Paper unavailable · ' + meta.value.max + '-point scale',
          '卷型待核实 · 满分 ' + meta.value.max + ' 分',
        )
      : ''
  if (meta.value.paper === '鲁混')
    return t(
      'Local Chinese paper and national papers in other core subjects.',
      '语文自主命题，其他主科采用全国卷。',
    )
  if (+cycle.value <= 2023)
    return t(
      'Paper family for core subjects. Other subjects can use different papers.',
      '仅标示主要科目卷型，其他科目用卷可能不同。',
    )
  if (meta.value.paper === '混合')
    return t(
      'Chinese II, mathematics, English and science A, humanities on the new curriculum.',
      '语文全国Ⅱ卷，数学、英语、理综全国甲卷，文综新课标卷。',
    )
  if (meta.value.mode === '3+综合')
    return meta.value.paper === '甲'
      ? t(
          'National A also covers science and humanities.',
          '文理综合也采用全国甲卷。',
        )
      : t(
          'New curriculum science and humanities papers.',
          '文理综合使用新课标卷。',
        )
  return t('Elective papers are set locally.', '选考科目由当地命题。')
})
const curve = computed(() => {
  if (!bands.value) return null
  const values = bands.value
    .map((_, i) => bandAt(bands.value, i))
    .filter((b) => b.lo === b.hi)
  if (values.length < 2) return null
  const lo = values.at(-1).lo,
    hi = values[0].lo,
    peak = Math.max(...values.map((b) => b.count))
  const x = (s) => ((s - lo) * 500) / (hi - lo)
  const d = values
    .map(
      (b) =>
        'M' + x(b.lo).toFixed(2) + ' 85v-' + ((82 * b.count) / peak).toFixed(2),
    )
    .join('')
  return { d, lo, hi, x }
})
function plotPick(e) {
  const { lo, hi } = curve.value,
    rect = e.currentTarget.getBoundingClientRect()
  score.value = Math.round(
    lo + ((hi - lo) * (e.clientX - rect.left)) / rect.width,
  )
}
async function reveal() {
  expanded.value = !!detail.value?.open
  if (!expanded.value) return
  await nextTick()
  const el = scroller.value?.querySelector('tr.active')
  if (scroller.value)
    scroller.value.scrollTop = el
      ? el.offsetTop - scroller.value.clientHeight / 2
      : 0
}
const entries = computed(
  () => bands.value?.map((_, i) => bandAt(bands.value, i)) || [],
)
watch([hit, bands, academic], reveal, { flush: 'post' })
watch(meta, (m) => {
  if (!m.paper) samePaper.value = false
  if (m.max && score.value > m.max) score.value = m.max
})
function save() {
  download(
    [headings, ...scoreRows(cycle.value, region.value, track.value)],
    ['gaokao', cycle.value, region.value, track.value].join('-'),
  )
}
</script>
<template>
  <section class="panel atlas">
    <p v-if="loadingYear" role="status">
      {{ t('Loading score bands', '正在加载分数表') }} · {{ loadingYear }}
    </p>
    <button v-if="failedYear" class="btn" @click="changeYear(failedYear)">
      {{ t('Retry loading scores', '重新加载分数表') }} · {{ failedYear }}
    </button>
    <div class="row atlas-top">
      <h2>{{ t('Gaokao by region', '高考地区对比') }}</h2>
      <div class="row atlas-actions">
        <div class="switches">
          <button
            v-for="(title, m) in modes"
            :key="m"
            :aria-pressed="metric === m"
            @click="metric = m"
          >
            {{ title }}
          </button>
        </div>
        <select
          :value="year"
          :disabled="!!loadingYear"
          @change="changeYear($event.target.value)"
          :aria-label="t('Map year', '地图年份')"
        >
          <option
            v-for="y in metric === 'gender'
              ? genderYears
              : academic
                ? years
                : cycles"
            :key="y"
          >
            {{ y }}
          </option>
        </select>
      </div>
    </div>
    <div class="atlas-grid">
      <div class="geo">
        <div class="row map-head">
          <strong>{{ caption }}</strong>
          <label v-if="metric === 'score'"
            ><input
              type="checkbox"
              v-model="samePaper"
              :disabled="!meta.paper"
            />{{ t('Same paper', '仅同卷') }}</label
          >
        </div>
        <ProvinceMap
          :cells="cells"
          :region="region"
          :caption="caption"
          @select="region = $event"
        />
        <div v-if="metric === 'paper'" class="keyline">
          <span v-for="k in paperKeys" :key="k"
            ><i :style="{ background: paperColors[k] }"></i>{{ paper(k) }}</span
          >
        </div>
        <div v-else-if="metric === 'capacity'" class="keyline">
          <span v-for="(c, i) in colors" :key="c"
            ><i :style="{ background: c }"></i
            >{{ concentrationLabels[i] }}×</span
          >
        </div>
        <div v-else class="keyline">
          <template v-if="visible.length">
            {{ fmt(limits[0]) }}
            <div class="scale">
              <i v-for="c in colors" :key="c" :style="{ background: c }"></i>
            </div>
            {{ fmt(limits[1]) }}
          </template>
          <span v-if="metric === 'score'"
            ><i class="blank"></i
            >{{
              t('Outside selection or unavailable', '不在筛选范围或暂无数据')
            }}</span
          >
        </div>
        <p class="footnote">
          {{
            t(
              'Simplified boundaries. Select a region for details.',
              '边界经简化，点击地区查看详情。',
            )
          }}
          <span v-if="metric === 'score'" class="coverage">{{
            t('Tables in ', '收录 ') +
            covered.length +
            t(' of 31 regions · ', ' / 31 个地区 · ') +
            visible.length +
            t(' match', ' 个符合筛选')
          }}</span>
        </p>
        <p class="footnote" v-if="!academic && +cycle < 2024">
          {{
            t(
              'Partial archive. Coverage varies by year, subject and score. Blank regions have no comparable value.',
              '历史资料收录不全，各年科类及分数范围不同。空白表示暂无可比数据。',
            )
          }}
        </p>
      </div>
      <div class="profile">
        <div class="row area-title">
          <select v-model="region" :aria-label="t('Region', '地区')">
            <option v-for="(en, k) in names" :key="k" :value="k">
              {{ label(k) }}
            </option>
          </select>
          <div class="switches" v-if="!academic && subjects.length > 1">
            <button
              v-for="sub in subjects"
              :key="sub"
              :aria-pressed="track === sub"
              @click="track = sub"
            >
              {{ subject(sub) }}
            </button>
          </div>
          <span class="flag" v-else-if="!academic">{{ subject(track) }}</span>
        </div>
        <template v-if="academic">
          <p class="paper-meta">
            {{ year }} · {{ t('Ministry of Education', '教育部') }}
          </p>
          <div class="measure">
            {{ fmt(current.value)
            }}{{ metric === 'gender' ? t(' pp', ' 个百分点') : '' }}
          </div>
          <p>
            {{
              metric === 'capacity'
                ? t(
                    'Share of intake ÷ share of graduates',
                    '招生份额 ÷ 毕业生份额',
                  )
                : caption
            }}
          </p>
          <dl class="numbers">
            <div>
              <dt>
                {{
                  metric === 'gender'
                    ? t('Female undergraduates', '普通本科女生')
                    : t('Undergraduate entrants', '本地高校本科招生')
                }}
              </dt>
              <dd>{{ number(current.count) }}</dd>
            </div>
            <div>
              <dt>
                {{
                  metric === 'gender'
                    ? t('All undergraduates', '普通本科在校生')
                    : t('High school graduates', '本地普通高中毕业生')
                }}
              </dt>
              <dd>{{ number(current.denominator) }}</dd>
            </div>
            <div>
              <dt>
                {{
                  metric === 'gender'
                    ? t('Female share in college', '普通本科女生占比')
                    : t('Share of national intake', '占全国本科招生')
                }}
              </dt>
              <dd>
                {{
                  (metric === 'gender'
                    ? current.rate
                    : current.entrantShare
                  ).toFixed(3)
                }}%
              </dd>
            </div>
            <div>
              <dt>
                {{
                  metric === 'gender'
                    ? t('Female share in high school', '高中女生占比')
                    : t('Share of national graduates', '占全国高中毕业生')
                }}
              </dt>
              <dd>
                {{
                  (metric === 'gender'
                    ? current.base
                    : current.graduateShare
                  ).toFixed(3)
                }}%
              </dd>
            </div>
          </dl>
          <p v-if="metric === 'capacity'">
            {{
              t(
                'Students can leave the region for college. Local universities can admit students from other regions and earlier graduating classes. The two totals cannot tell us how many local candidates were admitted or how many students moved.',
                '本地毕业生可以去外省读大学，本地高校也招收外省及往届学生。两项数据均按学校所在地统计，无法据此推算本地考生录取率或学生净流入。',
              )
            }}
          </p>
          <p v-else>
            {{
              t(
                'This compares students enrolled at each stage. The groups are from different cohorts.',
                '这里比较两个学段的在校生，涉及不同届学生。',
              )
            }}
          </p>
          <div class="row source-line references">
            <a
              :href="sources.regional[year].ug"
              target="_blank"
              rel="noreferrer"
              >{{ t('Undergraduate data', '本科统计') }}
              <ArrowUpRight :size="13"
            /></a>
            <a
              :href="sources.regional[year].hs"
              target="_blank"
              rel="noreferrer"
              >{{ t('High school data', '高中统计') }} <ArrowUpRight :size="13"
            /></a>
          </div>
          <button class="btn explore" @click="metric = 'score'">
            {{ t('Explore score bands', '查看一分一档') }} · {{ cycle }}
            <ArrowUpRight :size="15" />
          </button>
        </template>
        <template v-else>
          <div v-if="meta.paper" class="paper-meta">
            <a
              :href="meta.paperUrl || papers[cycle]"
              target="_blank"
              rel="noreferrer"
              >{{ paper(meta.paper) }} <ArrowUpRight :size="14"
            /></a>
            ·
            {{
              meta.mode === '3+综合' ? t('3 + integrated', '3+综合') : meta.mode
            }}
            · {{ meta.max
            }}{{
              region === '海南'
                ? t(' converted', ' 标准分')
                : t(' points', ' 分')
            }}
          </div>
          <p class="footnote">{{ paperNote }}</p>
          <template v-if="table">
            <div class="score-line">
              <label for="points">{{ t('Score', '高考分数') }}</label>
              <input
                type="range"
                min="0"
                :max="meta.max"
                step="1"
                v-model.number="score"
                :aria-label="t('Adjust score', '调整分数')"
              />
              <input
                id="points"
                type="number"
                min="0"
                :max="meta.max"
                step="1"
                v-model.number="score"
              />
            </div>
            <div class="outcome" aria-live="polite">
              <template v-if="hit">
                <p>
                  {{
                    hit.lo === hit.hi
                      ? t('Rank interval', '位次区间')
                      : t('Grouped ranks', '合并档位次')
                  }}
                  · {{ range(hit) }}{{ t(' points', ' 分') }}
                </p>
                <div class="measure">{{ ranks(hit) }}</div>
                <dl class="numbers">
                  <div>
                    <dt>
                      {{
                        hit.lo === hit.hi
                          ? t('At this score', '同分人数')
                          : t('In this band', '本档人数')
                      }}
                    </dt>
                    <dd>{{ number(hit.count) }}</dd>
                  </div>
                  <div>
                    <dt>{{ t('At or above ', '累计 ≥ ') + hit.lo }}</dt>
                    <dd>{{ number(hit.total) }}</dd>
                  </div>
                </dl>
                <p v-if="hit.lo !== hit.hi" class="footnote">
                  {{
                    t(
                      'The source combines these scores. Exact ranks within this band are unavailable.',
                      '来源将这些分数合并为一档，无法细分位次。',
                    )
                  }}
                </p>
                <p v-else-if="!hit.count" class="footnote">
                  {{
                    t('No candidates recorded at this score.', '此分数无人。')
                  }}
                </p>
              </template>
              <p v-else>
                {{
                  t(
                    'No published band at this score. Choose a whole number within the table, ',
                    '未收录此分数。请选择表内的整数分数，范围为 ',
                  ) +
                  bands.at(-1)[0] +
                  '–' +
                  bands[0][1]
                }}{{
                  t('. Some points may be absent.', '，个别分数可能缺失。')
                }}
              </p>
            </div>
            <div v-if="curve" class="distribution">
              <div class="row">
                <strong>{{
                  t('Candidates per point', '逐分人数')
                }}</strong><span>{{
                  t('Single scores only', '仅单分档')
                }}</span>
              </div>
              <svg
                class="bars"
                viewBox="0 0 500 86"
                preserveAspectRatio="none"
                @click="plotPick"
                aria-hidden="true"
              >
                <path :d="curve.d" />
                <line
                  v-if="score >= curve.lo && score <= curve.hi"
                  :x1="curve.x(score)"
                  :x2="curve.x(score)"
                  y1="0"
                  y2="86"
                />
              </svg>
              <div class="row">
                <span>{{ curve.lo }}</span><span>{{ curve.hi }}</span>
              </div>
            </div>
            <p class="footnote scope">
              {{ t('Table coverage', '收录范围') }} · {{ bands.at(-1)[0] }}–{{
                bands[0][1]
              }}
              {{ t('points', '分') }} · {{ number(bands.at(-1)[2]) }}
              {{ t('candidates in listed bands', '人（仅含表内分档）') }}
            </p>
            <p v-if="bands[0][0] === 601 && +cycle <= 2020" class="footnote">
              {{
                t(
                  'Historical subset. Scores above 600 are combined here.',
                  '历史数据仅保留部分分档，601 分及以上合并展示。',
                )
              }}
            </p>
            <p
              v-if="
                !table.secondary &&
                !table.url.startsWith('https://www.sdzk.cn/') &&
                +cycle >= 2017 &&
                +cycle <= 2020 &&
                bands[0][0] !== 601 &&
                subjects.length > 1
              "
              class="footnote"
            >
              {{
                t(
                  'The source omitted subject labels. The subject shown is inferred from table order and needs confirmation.',
                  '原始汇编缺少科类标题，此处根据表格顺序推定，尚待核实。',
                )
              }}
            </p>
            <p
              v-if="
                table.url.startsWith('https://www.sdzk.cn/') ||
                table.url.startsWith('https://www.shmeea.edu.cn/')
              "
              class="footnote"
            >
              {{
                t(
                  'The top band combines all scores from ' +
                    bands[0][0] +
                    ' upwards. Scores below ' +
                    bands.at(-1)[0] +
                    ' are outside the published range.',
                  bands[0][0] +
                    ' 分及以上合为一档。' +
                    bands.at(-1)[0] +
                    ' 分以下未公布，不按零人计算。',
                )
              }}
            </p>
            <p v-if="table.secondary" class="notice">
              {{
                t(
                  'Private archive · secondary compilation. ',
                  '本地核查 · 二次汇编。',
                )
              }}
              {{
                table.checked
                  ? t(
                      'Cumulative counts agree at ' +
                        number(table.checked) +
                        ' shared thresholds.',
                      '与另一来源重合的 ' +
                        number(table.checked) +
                        ' 个分数线累计人数一致。',
                    )
                  : t(
                      'Single source. Counts passed arithmetic checks only.',
                      '单一来源，仅通过分档及累计数校验。',
                    )
              }}
              {{ t('Unlisted scores are unknown.', '未列分数按缺失处理。') }}
            </p>
            <p v-if="table.excludesBonus" class="notice">
              {{
                t(
                  'The distribution excludes policy bonus points.',
                  '原表不含各项政策性加分。',
                )
              }}
            </p>
            <div class="row source-line">
              <a target="_blank" rel="noreferrer" :href="table.url"
                >{{ t('Score source', '分档来源') }} ·
                {{
                  table.secondary
                    ? 'Gaokao-score-distribution'
                    : table.url.includes('huggingface')
                      ? 'Gaokao Compass'
                      : table.url.split('/')[2]
                }}
                <ArrowUpRight :size="13"
              /></a>
              <button @click="save"><Download :size="14" /> CSV</button>
            </div>
            <p v-if="region === '新疆'" class="footnote">
              {{
                t(
                  'No official distribution verified for Xinjiang. Use this compilation cautiously.',
                  '新疆未核实官方分档表，汇编数据仅供参考。',
                )
              }}
            </p>
          </template>
          <div v-else class="outcome missing">
            <Info :size="22" />
            <h3>{{ t('Score table unavailable', '暂无可核实的分档表') }}</h3>
            <p>
              {{
                t(
                  'Choose a different year or a region with a score table.',
                  '请选择其他年份或有分档表的地区。',
                )
              }}
            </p>
            <button
              v-if="covered.length"
              class="btn explore"
              @click="showAvailable"
            >
              {{ t('Show ', '查看') + label(covered[0]) }}
            </button>
          </div>
        </template>
      </div>
    </div>
    <details
      v-if="!academic && table"
      ref="detail"
      class="score-details"
      @toggle="reveal"
    >
      <summary>
        <strong
          >{{ t('Score table', '一分一档表') }} · {{ cycle }}
          {{ label(region) }} · {{ subject(track) }}</strong
        ><span
          >{{ bands.length }} {{ t('bands', '档') }} <ChevronDown :size="16"
        /></span>
      </summary>
      <div ref="scroller" class="scroll" v-if="expanded">
        <table>
          <thead>
            <tr>
              <th>{{ t('Points', '分数段') }}</th>
              <th>{{ t('In band', '本档人数') }}</th>
              <th>{{ t('Cumulative', '累计人数') }}</th>
              <th>{{ t('Rank interval', '位次区间') }}</th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="b in entries"
              :key="b.lo"
              :class="{ active: hit?.lo === b.lo }"
              @click="score = b.lo"
            >
              <td>
                <button @click="score = b.lo">{{ range(b) }}</button>
              </td>
              <td>{{ number(b.count) }}</td>
              <td>{{ number(b.total) }}</td>
              <td>{{ ranks(b) }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </details>
    <details v-if="peers.length" class="score-details peers">
      <summary>
        <strong
          >{{ t('Compare regions', '地区比较') }} · {{ subject(track) }} ≥
          {{ score }} · {{ meta.max }}{{ t(' max', ' 分制') }}</strong
        ><span
          >{{ peers.length }} {{ t('regions', '个地区') }}
          <ChevronDown :size="16"
        /></span>
      </summary>
      <div class="row peer-info">
        <p class="footnote">
          {{
            t(
              'Ordered by cumulative count. Larger cohorts can have more high scorers.',
              '按累计人数降序排列，考生规模会影响高分人数。',
            )
          }}
        </p>
        <button @click="savePeers"><Download :size="14" /> CSV</button>
      </div>
      <div class="scroll">
        <table>
          <thead>
            <tr>
              <th>#</th>
              <th>{{ t('Region', '地区') }}</th>
              <th>{{ t('Paper', '卷型') }}</th>
              <th>{{ t('In band', '本档人数') }}</th>
              <th>{{ t('At or above', '累计人数') }} ↓</th>
              <th>{{ t('Rank interval', '位次区间') }}</th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="r in peers"
              :key="r.key"
              :class="{ active: r.key === region }"
              @click="region = r.key"
            >
              <td>{{ r.rank }}</td>
              <td>
                <button @click="region = r.key">{{ label(r.key) }}</button>
              </td>
              <td>{{ paper(r.paper) }}</td>
              <td>
                {{ number(r.band.count) }}
                <span v-if="r.band.lo !== r.band.hi"
                  >({{ range(r.band) }})</span
                >
              </td>
              <td>{{ number(r.value) }}</td>
              <td>{{ ranks(r.band) }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </details>
    <p class="footnote note" v-if="!academic">
      <Info :size="15" />{{
        t(
          'Paper types cover Chinese, mathematics and English. Cohort size, electives and scoring rules vary. Counts cannot measure admission chances or paper difficulty.',
          '卷型指语文、数学和英语。各地考生规模、选科与赋分规则有别，无法据此推断录取概率或试卷难度。',
        )
      }}
    </p>
  </section>
</template>
<style scoped>
.references {
  flex-wrap: wrap;
  gap: 8px;
}
.atlas {
  margin: 0 0 20px;
  padding-bottom: 16px;
}
.atlas-top {
  gap: 14px;
  flex-wrap: wrap;
  padding-bottom: 18px;
  border-bottom: 1px solid var(--line);
}
.atlas-actions {
  gap: 14px;
}
.switches {
  display: flex;
  padding: 3px;
  background: var(--soft);
  gap: 2px;
  border-radius: 9px;
  font-size: 13px;
  color: var(--muted);
  font-weight: 600;
}
.switches button {
  padding: 6px 12px;
  border-radius: 6px;
  justify-content: center;
  line-height: 1.4;
}
.switches [aria-pressed='true'] {
  color: var(--green);
  background: var(--paper);
  box-shadow: 0 1px 4px #0e1a2617;
}
.atlas-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.47fr) minmax(345px, 1fr);
  gap: clamp(20px, 2.4vw, 36px);
  margin: 22px 0;
  align-items: stretch;
}
.geo,
.profile {
  min-width: 0;
  display: flex;
  flex-direction: column;
}
.geo {
  justify-content: space-between;
}
.map-head {
  font-size: 14px;
  flex-wrap: wrap;
}
.map-head label,
.keyline,
.keyline span,
.paper-meta,
.score-line,
.score-details span,
.note {
  display: flex;
  align-items: center;
  gap: 6px;
}
.map-head label {
  font-size: 13px;
  cursor: pointer;
  color: var(--muted);
}
.atlas input {
  accent-color: var(--green);
  cursor: pointer;
  margin: 0;
}
.paper-meta a,
.source-line button,
.source-line a,
.score-details span,
.score-details button {
  color: var(--green);
}
.keyline {
  gap: 6px 10px;
  font-size: 12px;
  justify-content: center;
  flex-wrap: wrap;
  color: var(--muted);
}
.keyline i {
  height: 11px;
  width: 11px;
  border-radius: 3px;
  display: inline-block;
}
.keyline .blank {
  border: 1px solid var(--line);
  background: var(--soft);
  margin-left: 6px;
}
.scale {
  display: flex;
  gap: 2px;
}
.scale i {
  width: clamp(16px, 2vw, 28px);
  height: 10px;
  border-radius: 2px;
}
.footnote,
.source-line,
.distribution,
.flag {
  font-size: 12px;
  color: var(--muted);
}
.geo .footnote {
  text-align: center;
  margin-top: 8px;
}
.profile {
  padding: 1px 0 0 clamp(20px, 2.4vw, 36px);
  border-left: 1px solid var(--line);
}
.area-title select {
  min-width: 0;
  font-weight: 650;
  font-size: 17px;
  padding-left: 9px;
}
.area-title .switches {
  flex-shrink: 0;
}
.area-title .switches button {
  padding: 6px 10px;
}
.paper-meta {
  margin: 14px 0 4px;
  flex-wrap: wrap;
  font-weight: 550;
  font-size: 14px;
}
.paper-meta a {
  gap: 1px;
}
.source-line :is(button, a):hover,
.paper-meta a:hover {
  text-decoration: underline;
}
.score-line {
  gap: 14px;
  margin: 19px 0 14px;
  font-weight: 600;
  font-size: 14px;
}
.score-line input[type='range'] {
  min-width: 50px;
  width: 0;
  flex: 1;
}
.score-line input[type='number'] {
  cursor: text;
  width: 81px;
  border: 1px solid var(--line);
  font-weight: 700;
  color: var(--green);
  border-radius: 8px;
  background: var(--paper);
  font-size: 17px;
  text-align: center;
  padding: 4px 6px;
}
.outcome {
  background: color-mix(in srgb, var(--green) 6%, var(--paper));
  border-radius: 12px;
  padding: 15px 19px;
  min-height: 157px;
  display: flex;
  flex-direction: column;
  justify-content: center;
}
.outcome.missing {
  margin-top: 24px;
  gap: 10px;
  align-items: flex-start;
}
.missing h3 {
  margin: 0;
}
.measure {
  font-size: clamp(27px, 2.5vw, 37px);
  letter-spacing: -1px;
  color: var(--green);
  font-weight: 620;
  line-height: 1.2;
  margin: 2px 0 3px;
  font-variant-numeric: tabular-nums;
}
.numbers {
  margin: 12px 0 0;
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
  padding: 13px 0 0;
  border-top: 1px solid var(--line);
}
.profile > .numbers {
  margin-bottom: 24px;
}
.explore {
  align-self: flex-start;
  margin-top: auto;
}
dt {
  font-size: 13px;
  color: var(--muted);
}
dd {
  margin: 0;
  font-weight: 650;
  font-size: 19px;
}
.distribution {
  margin-top: 18px;
}
.distribution strong {
  color: var(--text);
  font-size: 13px;
}
.bars {
  display: block;
  cursor: crosshair;
  width: 100%;
  height: 72px;
  border-bottom: 1px solid var(--line);
  margin: 6px 0 2px;
}
.bars path {
  stroke: var(--green);
  stroke-width: 0.95;
  opacity: 0.74;
}
.bars line {
  stroke: var(--orange);
  stroke-width: 3;
  vector-effect: non-scaling-stroke;
}
.scope {
  margin-top: auto;
  padding-top: 10px;
}
.source-line {
  margin-top: 0;
  padding-top: 12px;
  flex-wrap: wrap;
}
.source-line a,
.source-line button {
  gap: 4px;
}
.source-line button {
  font-weight: 650;
}
.score-details summary {
  font-size: 14px;
}
.score-details[open] summary svg {
  transform: rotate(180deg);
}
.score-details span {
  font-size: 13px;
  white-space: nowrap;
}
.score-details .scroll {
  max-height: 340px;
  overflow: auto;
  position: relative;
  margin-bottom: 14px;
}
.score-details :is(th, td) {
  padding: 8px 12px;
  font-size: 13px;
}
.score-details :is(th, td):nth-child(2) {
  text-align: right;
}
.score-details td button {
  font-weight: 650;
}
.score-details .active {
  background: color-mix(in srgb, var(--green) 13%, var(--paper));
}
.coverage {
  white-space: nowrap;
}
.peer-info {
  padding-bottom: 10px;
  font-size: 13px;
}
.peers :is(th, td):nth-child(2) {
  text-align: left;
}
.note {
  border-top: 1px solid var(--line);
  padding-top: 12px;
  align-items: flex-start;
  gap: 8px;
}
.note svg {
  margin-top: 2px;
}
@media (max-width: 1050px) {
  .atlas-grid {
    grid-template-columns: minmax(0, 1.2fr) minmax(330px, 1fr);
  }
  .area-title .switches button {
    padding-inline: 7px;
  }
}
@media (max-width: 860px) {
  .atlas-grid {
    grid-template-columns: minmax(0, 1fr);
  }
  .atlas-actions {
    width: 100%;
  }
  .geo {
    max-width: 580px;
    width: 100%;
    margin: auto;
  }
  .profile {
    border-left: 0;
    padding: 18px 0 0;
    border-top: 1px solid var(--line);
  }
  .explore {
    margin-top: 14px;
  }
}
@media (max-width: 620px) {
  .atlas-top {
    position: relative;
    gap: 16px;
    padding-bottom: 12px;
  }
  .atlas-actions select {
    position: absolute;
    right: 0;
    top: -3px;
  }
  .atlas-actions .switches {
    width: 100%;
    display: grid;
    grid-template-columns: 1fr 1fr;
    font-size: 13px;
  }
  .atlas-grid {
    margin: 14px 0;
    gap: 14px;
  }
  .area-title {
    flex-wrap: wrap;
  }
  .area-title select {
    font-size: 15px;
    max-width: 100%;
  }
  .keyline {
    gap: 4px 6px;
  }
  .score-details summary {
    font-size: 13px;
  }
  .score-details :is(th, td) {
    padding: 7px 6px;
    font-size: 12px;
  }
}
</style>
