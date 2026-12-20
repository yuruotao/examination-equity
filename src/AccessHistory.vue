<script setup>
import { computed, ref } from 'vue'
import { ArrowRight, Download, ChevronDown } from 'lucide-vue-next'
import MatchedTrend from './MatchedTrend.vue'
import ProvinceMap from './ProvinceMap.vue'
import { t, zh } from './i18n'
import { names, number, download, rank } from './analysis'
import {
  assess,
  cycles,
  coverage,
  isSimulation,
  availableYears,
  baseLink,
  bucket,
  benchmarks,
  series,
  release,
  regions,
  roster,
  indicators,
  origin,
  academy,
} from './allocations'
import { links } from './opportunity'
const region = defineModel('region', { required: true })
const props = defineProps({ settings: { type: Object, required: true } })
const emit = defineEmits(['inspect', 'other'])
const s = props.settings
const label = (k) => (zh.value ? k : names[k])
const report = computed(() => s.kind === 'reported')
const group = computed(() => s.kind === 'first')
const result = computed(() => assess(s))
const chosen = computed(() => result.value.byKey[region.value])
const prior = computed(() => result.value.prior?.byKey[region.value])
const years = computed(() => availableYears(s.kind))
const activeSchool = computed(() => roster[s.school])
const schools = computed(() => bucket(s.tier))
const metric = computed(() =>
  report.value
    ? t('Reported admissions', '汇编录取人数')
    : group.value
      ? t('First-batch plans', '一本计划数')
      : t('Planned places', '招生计划数'),
)
const cohorts = computed(() =>
  s.benchmark === 'seniors'
    ? t(
        'Previous year’s final-year high school students',
        '上年普通高中高三在校生',
      )
    : t('Same-year high school graduates', '当年普通高中毕业生'),
)
const name = computed(
  () =>
    activeSchool.value?.name ||
    {
      985: t('Project 985', '985 高校'),
      211: t('Project 211 incl. 985', '211 高校（含 985）'),
      only211: t('211 excl. 985', '211 高校（非 985）'),
    }[s.tier],
)
const source = computed(() => release(s.year, region.value, s.kind))
const sourceNames = computed(() => ({
  fj: t('Fujian exam authority', '福建省教育考试院'),
  sn: t(
    'Shaanxi exam authority · first batch',
    '陕西招生考试信息网 · 本科一批',
  ),
  sd: t('Shandong plan compilation', '山东计划汇编'),
  compass: 'Gaokao Compass',
  'filing-广东': t('Guangdong filing table', '广东投档表'),
  'filing-山东': t('Shandong filing table', '山东投档表'),
  'filing-河南': t('Henan filing table', '河南投档表'),
}))
const noData = computed(() => ({
  'no-counts': t('The table has no usable seat counts.', '源表没有可用人数。'),
  'no-first': t(
    'No separate first-batch series for this year.',
    '该年没有可单列的一本数据。',
  ),
  'year-conflict': t(
    'Conflicting year or school labels. Excluded.',
    '来源年份或校名有冲突，已剔除。',
  ),
  overlap: t(
    'Programme descriptions appear to overlap. Excluded.',
    '同专业存在重叠记录，已剔除。',
  ),
  partial: t('Insufficient reporting coverage.', '源表覆盖不足，已剔除。'),
  'no-batch': t('Missing admission batch labels.', '缺少批次信息，已剔除。'),
  absent: t('No source table for this province and year.', '该省该年未收录。'),
  ok: s.compare
    ? t(
        'Missing in one year or no common schools.',
        '两年中有缺测或无共同院校。',
      )
    : t('No count for this selection.', '所选院校或类别缺少数据。'),
}))
const toPct = (x) => (x == null ? '—' : (100 * x).toFixed(2) + '%')
const fmt = (v, n = 2) => (v == null ? '—' : v.toFixed(n))
const ratio = (v) => (v == null ? '—' : fmt(v) + '×')
const delta = (x) =>
  x == null ? '—' : (Math.round(x) > 0 ? '+' : '') + number(Math.round(x) || 0)
const coverageOpen = ref(false)
const matrix = computed(() =>
  regions.map((key) => ({
    key,
    cells: cycles.map((year) => {
      const table = release(year, key, s.kind)
      const n = result.value.chosen.filter(
        (school) => table.counts?.[school.id] != null,
      ).length
      return {
        year,
        n,
        detail: n
          ? label(key) +
            ' · ' +
            year +
            ' · ' +
            n +
            ' / ' +
            result.value.chosen.length
          : noData.value[table.status],
      }
    }),
  })),
)
const hasSimulation = computed(() =>
  [s.year, s.compare].some((y) => isSimulation('陕西', y, s.kind)),
)
function missing(k) {
  if (s.excludeSimulation && k === '陕西' && hasSimulation.value)
    return t('Simulation excluded.', '已排除模拟计划。')
  return noData.value[release(s.year, k, s.kind).status]
}
function jump(key, y) {
  s.excludeSimulation = false
  region.value = key
  s.common = false
  s.compare = ''
  changeYear(y)
  document.querySelector('.history').scrollIntoView({ block: 'start' })
}
const history = computed(() => series(s, region.value))
const peak = computed(() =>
  Math.max(1, ...history.value.map((d) => d.rate || 0)),
)
const stops = [0.5, 0.75, 0.95, 1.05, 1.25, 1.5]
const palette = [
  '#a64b2a',
  '#e29460',
  '#f2cf9d',
  '#dbdfe4',
  '#a7bed7',
  '#456d98',
  '#1b344e',
]
const cells = computed(() =>
  regions.map((key) => {
    const r = result.value.byKey[key]
    const c = stops.filter((x) => r?.ratio >= x).length
    return {
      key,
      missing: r?.ratio == null,
      fill: r?.ratio == null ? 'var(--soft)' : palette[c],
      ink:
        r?.ratio == null
          ? 'var(--muted)'
          : c == 0 || c == 6
            ? 'white'
            : '#101c29',
      title:
        label(key) +
        ' · ' +
        (r
          ? ratio(r.ratio) + ' · ' + number(r.count)
          : t('Unavailable', '缺少数据')),
    }
  }),
)
const sort = ref('ratio'),
  reverse = ref(false),
  scroll = ref(null)
function by(key) {
  reverse.value = sort.value === key ? !reverse.value : false
  sort.value = key
  if (scroll.value) scroll.value.scrollTop = 0
}
const order = computed(() =>
  rank(
    result.value.rows,
    (r) => (reverse.value ? 1 : -1) * (r[sort.value] || 0),
  ),
)
const columns = computed(() => ({
  ratio: t('Representation', '代表比'),
  count: metric.value,
  observed: t('Schools', '有数院校'),
  base: t('Reference', '参照人数'),
  rate: t('Per 10,000', '每万人'),
  expected: t('Proportional', '等比例名额'),
  gap: t('Gap', '名额差'),
  contribution: t('D (pp)', 'D 贡献（百分点）'),
}))
function reconcile() {
  if (
    s.compare &&
    !benchmarks(s.year).some((b) => benchmarks(s.compare).includes(b))
  )
    s.compare = ''
  for (const year of [s.year, s.compare].filter(Boolean))
    if (!benchmarks(year).includes(s.benchmark))
      s.benchmark = benchmarks(year)[0]
}
function changeYear(y) {
  if (!years.value.includes(y)) return
  s.year = y
  if (y === s.compare) s.compare = ''
  reconcile()
  if (scroll.value) scroll.value.scrollTop = 0
}
function changeKind() {
  if (!years.value.includes(s.year)) changeYear('2022')
  if (!years.value.includes(s.compare)) s.compare = ''
}
function changeTier(v) {
  s.school = null
  s.tier = v
}
function save() {
  const x = result.value
  download(
    indicators([{ ...x, rows: order.value }]),
    'gaokao-' + s.year + '-' + s.kind + '-' + name.value,
  )
}
</script>
<template>
  <div class="access history">
    <section class="panel">
      <div class="row controls">
        <h2>{{ t('Access by candidate province', '生源省份的入学机会') }}</h2>
        <div class="tier-controls">
          <button
            v-for="[k, text] in [
              ['985', '985'],
              ['211', t('211 incl. 985', '211 含 985')],
              ['only211', t('211 excl. 985', '211 非 985')],
            ]"
            :key="k"
            :aria-pressed="s.tier === k"
            @click="changeTier(k)"
          >
            {{ text }}
          </button>
        </div>
      </div>
      <div class="filter-row">
        <div class="pickers main-settings">
          <label
            >{{ t('Series', '指标口径')
            }}<select v-model="s.kind" @change="changeKind">
              <option value="plans">
                {{ t('Plans by province', '分省招生计划') }}
              </option>
              <option value="reported">
                {{ t('Reported admissions', '汇编录取人数') }}
              </option>
              <option value="first">
                {{ t('First-batch plans', '本科一批计划') }}
              </option>
            </select></label
          >
          <label
            >{{ t('Year', '年份')
            }}<select :value="s.year" @change="changeYear($event.target.value)">
              <option v-for="y in years.slice().reverse()" :key="y">
                {{ y }}
              </option>
            </select></label
          >
        </div>
        <details class="more-settings">
          <summary>
            {{ t('More filters & year comparison', '更多筛选与跨年比较') }}
            <ChevronDown :size="16" />
          </summary>
          <div class="pickers extras">
            <label
              >{{ t('University', '院校')
              }}<select v-model="s.school">
                <option :value="null">
                  {{ t('All', '全部') }} {{ schools.length }}
                  {{ t('list entries', '所') }}
                </option>
                <option v-for="item in schools" :key="item.id" :value="item.id">
                  {{ item.name }}
                </option>
              </select></label
            >
            <label
              >{{ t('Reference population', '参照人群')
              }}<select v-model="s.benchmark">
                <option
                  value="seniors"
                  :disabled="
                    s.year < '2014' || (!!s.compare && s.compare < '2014')
                  "
                >
                  {{
                    t(
                      'Final-year students · from 2014',
                      '上年普高高三学生（2014 起）',
                    )
                  }}
                </option>
                <option
                  value="graduates"
                  :disabled="s.year === '2025' || s.compare === '2025'"
                >
                  {{
                    t(
                      'Graduates · same year through 2024',
                      '当年普高毕业生（至 2024）',
                    )
                  }}
                </option>
              </select></label
            >
            <label
              >{{ t('Compare with', '对照年份')
              }}<select v-model="s.compare" @change="reconcile">
                <option value="">{{ t('Single year', '仅本年') }}</option>
                <option
                  v-for="y in years.filter(
                    (v) =>
                      v !== s.year &&
                      benchmarks(v).some((b) => benchmarks(s.year).includes(b)),
                  )"
                  :value="y"
                  :key="y"
                >
                  {{ y }}
                </option>
              </select></label
            >
          </div>
          <label class="common"
            ><input
              type="checkbox"
              :checked="s.common || !!s.compare"
              :disabled="!!s.compare"
              @change="s.common = $event.target.checked"
            />{{
              t(
                'Only schools reported in every included province',
                '仅保留各参与省份均有数据的院校',
              )
            }}</label
          >
          <label
            v-if="hasSimulation || (!report && s.excludeSimulation)"
            class="common"
            ><input type="checkbox" v-model="s.excludeSimulation" />{{
              t('Exclude simulated plans from comparisons', '排除模拟计划')
            }}</label
          >
        </details>
      </div>
      <div class="row meta">
        <span
          >{{ name }} · {{ cohorts }} · {{ result.rows.length }} / 31
          {{ t('provinces', '省区市') }} · {{ result.basket.length }} /
          {{ result.chosen.length }}
          {{ t('schools with counts', '所院校有数据')
          }}<template v-if="s.compare">
            · {{ s.year }} / {{ s.compare }}</template
          ><template v-else-if="s.common">
            · {{ t('Common sample', '共同样本') }}</template
          ></span
        >
      </div>
      <p class="note">
        {{
          s.compare
            ? t(
                'Both years use exactly the same provinces and universities. Programme coverage can still change.',
                '两年采用相同省份和相同院校，招生批次及专业范围仍可能变化。',
              )
            : t(
                'Grey means missing. Schools and batches covered vary by province.',
                '灰色表示缺测，各省收录的学校和批次可能不同。',
              )
        }}
      </p>
      <p
        class="warning"
        v-if="!report && [s.year, s.compare].some((y) => y && y <= '2018')"
      >
        {{
          t(
            'Early results cover a few provinces. Henan and Guangdong report first-batch plans. Shandong reports the first batch in 2016 and the merged regular batch in 2018. Years through 2013 use same-year graduates.',
            '早年仅覆盖少数省份。河南、广东为本科一批，山东 2016 年为本科一批、2018 年为合并后的普通批。2013 年及以前仅使用同年毕业生作参照。',
          )
        }}
      </p>
      <p class="warning" v-if="report">
        {{
          t(
            'Counts are drawn from the admission archive. The original provinces may use different stages of admission. Published university reports are under Universities.',
            '来自二手汇编的录取人数字段，省际录取环节口径可能不同。院校自行公布的计划与录取见院校查询。',
          )
        }}
      </p>
      <p class="warning" v-if="report && [s.year, s.compare].includes('2022')">
        {{
          t(
            'Four 2022 records are withheld because repeated programme rows change the total. Both values are in the school and programme checks CSV.',
            '2022 年有四条记录因专业重复行影响汇总而暂缓纳入。两个数值均见院校与专业人数核对 CSV。',
          )
        }}
      </p>
      <p class="warning" v-else-if="group">
        {{
          t(
            'Only explicit first-batch labels within the selected university group. Merged batches are excluded.',
            '只计算所选院校类别中明确标注本科一批的计划，已合并批次的省份不纳入。',
          )
        }}
      </p>
      <p
        class="warning"
        v-if="!report && (hasSimulation || result.byKey.陕西?.source === 'sn')"
      >
        {{
          t(
            'Shaanxi uses first-batch simulations in 2018–23.',
            '陕西 2018–2023 年仅含一本模拟计划。',
          )
        }}
      </p>
      <p class="warning" v-if="s.year === '2018' || s.compare === '2018'">
        {{
          t(
            'Limited 2018 sample. Many files repeat abbreviated programme labels and were excluded.',
            '2018 年覆盖有限，已剔除大量专业简写与全称重叠的省份。',
          )
        }}
      </p>
      <p class="note" v-if="activeSchool?.root === '中央音乐学院'">
        {{
          t(
            'No provincial quotas were verified for the Central Conservatory of Music. See its nationwide selection rules.',
            '中央音乐学院缺乏可核验的分省计划，参见全国统一招生规则。',
          )
        }}
        <a :href="academy" target="_blank" rel="noreferrer"
          >{{ t('Official prospectus', '学校简章') }} ↗</a
        >
      </p>
      <div class="measures counts">
        <div>
          <span>{{ metric }} · {{ s.year }}</span
          ><strong>{{ result.rows.length ? number(result.seats) : '—' }}</strong
          ><small v-if="result.prior"
            >{{ s.compare }} ·
            {{
              result.prior.rows.length ? number(result.prior.seats) : '—'
            }}</small
          ><small v-else
            >{{ t('Per 10,000', '每万人') }} · {{ fmt(result.mean) }}</small
          >
        </div>
        <div>
          <span>{{ t('Weighted Gini', '加权基尼系数') }}</span
          ><strong>{{ fmt(result.gini, 3) }}</strong
          ><small>{{
            result.prior
              ? s.compare + ' · ' + fmt(result.prior.gini, 3)
              : t('0 means equal places per person', '0 表示各省人均名额相同')
          }}</small>
        </div>
        <div>
          <span>{{ t('Dissimilarity D', '差异指数 D') }}</span
          ><strong>{{ toPct(result.d) }}</strong
          ><small>{{
            result.prior
              ? s.compare + ' · ' + toPct(result.prior.d)
              : result.d != null
                ? t('Equivalent places to shift', '等比例分配需调整约') +
                  ' ' +
                  number(Math.round(result.d * result.seats)) +
                  t('', ' 人')
                : '—'
          }}</small>
        </div>
      </div>
      <p class="warning" v-if="result.rows.length < 2">
        {{
          t(
            'Fewer than two provinces have comparable counts. Inequality measures are unavailable.',
            '可比省份不足两个，无法计算省际差异指标。',
          )
        }}
      </p>
      <div class="map-grid">
        <div>
          <div class="key">
            <span>{{ t('Below 1×', '低于 1 倍') }}</span>
            <div class="scale">
              <i v-for="(c, i) in palette" :key="c" :style="{ background: c }"
                ><small v-if="i < 6">{{ stops[i] }}</small></i
              >
            </div>
            <span>{{ t('Above 1×', '高于 1 倍') }}</span>
          </div>
          <ProvinceMap
            :region="region"
            :cells="cells"
            :caption="
              t(
                'Places relative to population shares',
                '相对参照人群的名额份额',
              )
            "
            @select="region = $event"
          />
        </div>
        <aside class="region-card counts">
          <div class="row">
            <b class="kicker">{{ t('Candidate province', '生源省份') }}</b>
            <select
              v-model="region"
              :aria-label="t('Candidate province', '生源省份')"
            >
              <option v-for="k in regions" :key="k" :value="k">
                {{ label(k) }}
              </option>
            </select>
          </div>
          <template v-if="chosen">
            <strong
              class="value"
              :class="chosen.ratio < 1 ? 'negative' : 'positive'"
              >{{ ratio(chosen.ratio) }}</strong
            >
            <p>
              {{
                t(
                  'Representation · 1× means proportional',
                  '代表比 · 1 倍表示份额相等',
                )
              }}
            </p>
            <p v-if="prior">
              {{ s.compare }} · {{ ratio(prior.ratio) }} ·
              {{ number(prior.count) }} {{ t('places', '人') }}
            </p>
            <div class="bars" v-if="chosen.ratio != null">
              <div
                v-for="(value, k) in {
                  share: chosen.share,
                  weight: chosen.weight,
                }"
                :key="k"
              >
                <div class="row">
                  <span>{{
                    k === 'share'
                      ? t('Share of places', '名额份额')
                      : t('Share of population', '参照人群份额')
                  }}</span
                  ><b>{{ toPct(value) }}</b>
                </div>
                <div class="track">
                  <i
                    :class="k"
                    :style="{
                      width: toPct(
                        value / Math.max(chosen.share, chosen.weight),
                      ),
                    }"
                  />
                </div>
              </div>
            </div>
            <dl>
              <div
                v-for="(val, key) in {
                  count: number(chosen.count),
                  observed: chosen.observed + ' / ' + result.chosen.length,
                  base: number(chosen.base),
                  rate: fmt(chosen.rate),
                  expected:
                    chosen.expected == null
                      ? '—'
                      : number(Math.round(chosen.expected)),
                  gap: delta(chosen.gap),
                  contribution: fmt(
                    chosen.contribution == null
                      ? null
                      : chosen.contribution * 100,
                    3,
                  ),
                }"
                :key="key"
              >
                <dt>{{ columns[key] }}</dt>
                <dd>{{ val }}</dd>
              </div>
            </dl>
            <p v-if="chosen.incomplete" class="warning">
              {{
                t(
                  'Contains incomplete programme counts.',
                  '部分专业人数缺失，仅展示已知小计。',
                )
              }}
            </p>
          </template>
          <p v-else class="empty-msg">
            {{ missing(region) }}
            {{
              t(
                'Select another year below or another province on the map.',
                '请切换下方年份或在地图中选择其他省份。',
              )
            }}
          </p>
          <button class="btn inspect" @click="emit('inspect')">
            {{ t('Explore university records', '查看院校历年明细') }}
            <ArrowRight :size="15" />
          </button>
          <div class="local-source">
            <a
              v-for="(u, i) in source.urls"
              :key="u"
              :href="u"
              target="_blank"
              rel="noreferrer"
              >{{ sourceNames[source.source] }}
              {{
                source.urls.length > 1
                  ? source.source.startsWith('filing-')
                    ? i + 1
                    : ['文史', '理工'][i]
                  : ''
              }}
              ↗</a
            >
          </div>
        </aside>
      </div>
      <details>
        <summary>
          {{ t('Compare trends over time', '比较历年变化')
          }}<ChevronDown :size="16" />
        </summary>
        <section class="timeline">
          <div class="row">
            <h3>
              {{ label(region) }} · {{ t('Places per 10,000', '每万人名额') }}
            </h3>
            <span class="scope">{{ name }} · {{ cohorts }}</span>
          </div>
          <div class="annual">
            <button
              v-for="v in history"
              :key="v.year"
              :disabled="!years.includes(v.year)"
              :aria-pressed="s.year === v.year"
              @click="changeYear(v.year)"
              :title="
                v.count
                  ? number(v.count) + ' · ' + v.n + t(' schools', ' 所院校')
                  : t('Unavailable', '缺测')
              "
            >
              <div class="bar-area">
                <span
                  v-if="v.rate"
                  :style="{ height: (v.rate / peak) * 100 + '%' }"
                  ><b>{{ fmt(v.rate, v.rate < 10 ? 2 : 1) }}</b></span
                ><b v-else>—</b>
              </div>
              <strong>{{ v.year }}</strong
              ><small>{{ v.n ? v.n + t(' schools', ' 校') : '—' }}</small>
            </button>
          </div>
          <p class="note">
            {{
              t(
                'Each bar uses the available schools and reference data for that year. For a comparison using the same schools, choose a second year above. Missing years are blank.',
                '各年柱形按已收录院校计算，缺少参照人数或院校数据时留空。选择上方对照年份可限定相同的可比院校。',
              )
            }}
          </p>
        </section>
        <MatchedTrend
          :settings="s"
          :title="[name, metric, cohorts].join(' · ')"
        />
      </details>
      <details @toggle="coverageOpen = $event.target.open" class="matrix">
        <summary>
          {{
            t('Reporting schools by year and province', '逐省逐年院校覆盖表')
          }}
          <ChevronDown :size="16" />
        </summary>
        <template v-if="coverageOpen">
          <div class="row controls">
            <p>
              {{ name }} · {{ metric }} ·
              {{
                t(
                  'Raw coverage before matching. Choose a number to open that year and province.',
                  '匹配前有数据的院校数。点击数字转到相应省份和年份。',
                )
              }}
            </p>
            <button
              class="btn"
              @click="download(coverage(), 'gaokao-coverage')"
            >
              <Download :size="14" /> CSV
            </button>
          </div>
          <div class="scroll">
            <table>
              <thead>
                <tr>
                  <th>{{ t('Province', '省份') }}</th>
                  <th v-for="year in cycles" :key="year">{{ year }}</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="row in matrix" :key="row.key">
                  <td>{{ label(row.key) }}</td>
                  <td
                    v-for="cell in row.cells"
                    :key="cell.year"
                    :title="cell.detail"
                    :class="{
                      here: region === row.key && cell.year === s.year,
                    }"
                  >
                    <button
                      v-if="cell.n"
                      :style="{
                        background:
                          'color-mix(in srgb, var(--green) ' +
                          Math.round((24 * cell.n) / result.chosen.length) +
                          '%, var(--paper))',
                      }"
                      @click="jump(row.key, cell.year)"
                      :aria-label="cell.detail"
                    >
                      {{ cell.n }}
                    </button>
                    <span v-else>—</span>
                  </td>
                </tr>
              </tbody>
            </table>
          </div></template
        >
      </details>
      <details>
        <summary>
          {{
            t('Coverage, calculations and sources', '覆盖范围、计算口径与来源')
          }}<ChevronDown :size="16" />
        </summary>
        <p>
          {{
            t(
              'The reference approximates cohort size. Representation is the share of reported places divided by the population share among included provinces. D is half the sum of absolute share gaps. Gini is half the population-weighted mean of pairwise representation gaps. These describe provincial differences and cannot establish individual admission probabilities or discrimination.',
              '参照人群近似衡量考生规模。代表比为所选省份中名额份额除以参照人群份额，差异指数为各省两项份额差绝对值之和的一半，加权基尼为各省代表比两两差绝对值的加权均值的一半。汇总值无法推断个人录取概率或歧视。',
            )
          }}
        </p>
        <p>
          {{
            t(
              'Historical Ministry lists count 39 Project 985 schools within 112 Project 211 entries. Separate campuses and renamed institutions are grouped under the original entry. Programme totals exclude identified vocational, arts and sports batches. Missing schools carry no imputed counts. Select an individual institution to see its own coverage.',
              '按教育部历史名单，112 所 211 院校含 39 所 985。校区和更名院校按原名单归并，剔除已标注的专科、艺术和体育批次。不填补缺失人数。选择单校可查看该校覆盖。',
            )
          }}
        </p>
        <p>
          {{
            t(
              'The archive combines provincial filing releases and secondary tables with separate Shandong plans, the Fujian 2021–24 authority books and Shaanxi first-batch plans. The latter are preliminary for 2018–23. The coverage CSV lists the source and exclusions by province.',
              '包含各省投档表和二手汇编，另补入山东分省计划、福建 2021–2024 年考试院计划册和陕西本科一批计划。陕西 2018–2023 年仅有模拟计划。覆盖表逐省列出来源与排除原因。',
            )
          }}
        </p>
        <div class="links">
          <a :href="origin" target="_blank" rel="noreferrer"
            >Gaokao Compass ↗</a
          >
          <a
            :href="baseLink(s.year, s.benchmark)"
            target="_blank"
            rel="noreferrer"
            >{{ cohorts }} ↗</a
          >
          <a
            v-for="k in ['985', '211']"
            :key="k"
            :href="links[k]"
            target="_blank"
            rel="noreferrer"
            >{{ t('Ministry', '教育部') }} · {{ k }} ↗</a
          >
        </div>
      </details>
      <button class="btn" style="margin-top: 14px" @click="emit('other')">
        {{ t('Other studies · 2023–24', '其他专题研究 · 2023–2024') }} →
      </button>
    </section>
    <section class="panel full province-table">
      <div class="row controls">
        <h2>{{ t('Province rankings', '省际排名') }}</h2>
        <button class="btn" :disabled="!result.rows.length" @click="save">
          <Download :size="15" />CSV
        </button>
      </div>
      <p>
        {{ s.year }} · {{ name }} · {{ cohorts }} ·
        {{ number(result.population) }} {{ t('in reference group', '人') }}
        {{
          s.compare
            ? t('· matched against', '· 同口径对比') + ' ' + s.compare
            : ''
        }}
      </p>
      <div class="scroll" ref="scroll">
        <table>
          <thead>
            <tr>
              <th>#</th>
              <th>{{ t('Province', '省份') }}</th>
              <th
                v-for="(v, k) in columns"
                :key="k"
                :aria-sort="
                  sort === k ? (reverse ? 'ascending' : 'descending') : 'none'
                "
              >
                <button @click="by(k)">
                  {{ v }}{{ sort === k ? (reverse ? ' ↑' : ' ↓') : ' ↕' }}
                </button>
              </th>
              <th v-if="result.prior">{{ s.compare }} · {{ columns.ratio }}</th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="r in order"
              :key="r.key"
              :class="{ active: r.key === region }"
              @click="region = r.key"
            >
              <td>{{ r.rank }}</td>
              <td>
                <button @click="region = r.key">{{ label(r.key) }}</button>
              </td>
              <td
                :class="
                  r.ratio == null ? '' : r.ratio < 1 ? 'negative' : 'positive'
                "
              >
                <b>{{ ratio(r.ratio) }}</b>
              </td>
              <td>{{ number(r.count) }}</td>
              <td>{{ r.observed }}</td>
              <td>{{ number(r.base) }}</td>
              <td>{{ fmt(r.rate) }}</td>
              <td>
                {{ r.expected == null ? '—' : number(Math.round(r.expected)) }}
              </td>
              <td>{{ delta(r.gap) }}</td>
              <td>
                {{
                  r.contribution == null ? '—' : fmt(100 * r.contribution, 3)
                }}
              </td>
              <td v-if="result.prior">
                {{ ratio(result.prior.byKey[r.key].ratio) }}
              </td>
            </tr>
            <tr
              v-for="k in regions.filter((k) => !result.byKey[k])"
              :key="k"
              @click="region = k"
              class="scope"
            >
              <td>—</td>
              <td>
                <button @click="region = k">{{ label(k) }}</button>
              </td>
              <td class="reason" :colspan="result.prior ? 9 : 8">
                {{ missing(k) }}
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>
  </div>
</template>
<style scoped>
.tier-controls,
.common,
.pickers,
.key,
.scale,
.annual,
.bars .row,
dl div {
  display: flex;
  align-items: center;
}
.tier-controls {
  background: var(--soft);
  border-radius: 9px;
  padding: 4px;
}
.tier-controls button {
  flex: 1;
  color: var(--muted);
  padding: 8px 16px;
  white-space: nowrap;
  border-radius: 6px;
  font-size: 14px;
  justify-content: center;
}
.tier-controls [aria-pressed='true'] {
  background: var(--green-bg);
  color: white;
}
.pickers {
  display: grid;
  grid-template-columns: 1fr 0.65fr 1.25fr 1.5fr 0.9fr;
  gap: 12px;
  margin: 18px 0 12px;
}
.pickers label {
  display: grid;
  gap: 5px;
  color: var(--muted);
  font-size: 13px;
  min-width: 0;
}
.pickers select {
  width: 100%;
  color: var(--text);
}
.meta {
  font-size: 14px;
  color: var(--green);
  gap: 10px;
}
.common {
  font-size: 13px;
  color: var(--muted);
  gap: 6px;
}
.common input {
  accent-color: var(--green);
}
.note,
.warning {
  font-size: 13px;
}
.warning {
  color: var(--orange);
  margin-top: 6px;
}
.measures {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  border-block: 1px solid var(--line);
  margin: 16px 0;
  padding: 15px 0;
}
.measures div {
  display: grid;
  padding-inline: 22px;
  border-left: 1px solid var(--line);
}
.measures div:first-child {
  padding-left: 0;
  border: 0;
}
.measures strong {
  font: 600 34px/1.4 var(--serif);
}
.measures span,
.measures small {
  font-size: 13px;
  color: var(--muted);
}
.map-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.55fr) minmax(310px, 1fr);
  gap: 22px;
  align-items: center;
}
.region-card {
  background: var(--soft);
  border-radius: 14px;
  padding: 18px 22px;
  font-size: 14px;
}
.empty-msg {
  margin: 35px 0;
}
.value {
  font: 600 44px/1.25 var(--serif);
  display: block;
  margin-top: 6px;
}
.bars {
  margin: 12px 0;
  font-size: 13px;
}
.track {
  height: 7px;
  margin: 3px 0 10px;
  background: var(--line);
  border-radius: 7px;
  overflow: hidden;
}
.track i {
  background: var(--green);
  display: block;
  height: 100%;
}
.track .weight {
  background: var(--blue);
}
dl div {
  justify-content: space-between;
  border-top: 1px solid var(--line);
  padding: 5px 0;
}
dd {
  margin: 0;
  font-weight: 600;
}
dt {
  color: var(--muted);
}
.key {
  gap: 12px;
  justify-content: center;
  font-size: 12px;
  color: var(--muted);
  padding-bottom: 18px;
}
.scale {
  width: 60%;
  border-radius: 5px;
}
.scale i {
  flex: 1;
  height: 9px;
  position: relative;
}
.scale small {
  font-style: normal;
  position: absolute;
  top: 12px;
  right: 0;
  transform: translateX(50%);
  font-size: 11px;
}
.local-source {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  font-size: 12px;
  margin-top: 10px;
}
.timeline {
  border-top: 1px solid var(--line);
  margin: 12px 0 18px;
  padding-top: 16px;
}
.timeline h3 {
  margin: 0;
}
.annual {
  align-items: stretch;
  margin-top: 12px;
  gap: 6px;
}
.annual button {
  display: grid;
  gap: 4px;
  flex: 1;
  justify-items: center;
  padding: 28px 0 6px;
  font-size: 13px;
  color: var(--muted);
  border-radius: 8px;
}
.annual button:hover,
.annual [aria-pressed='true'] {
  background: var(--soft);
  color: var(--green);
}
.annual [aria-pressed='true'] span {
  background: var(--green);
}
.annual [aria-pressed='true'] b {
  color: var(--green);
}
.bar-area {
  display: flex;
  justify-content: center;
  align-items: end;
  height: 80px;
  width: 100%;
  border-bottom: 1px solid var(--line);
}
.bar-area span {
  width: min(38px, 65%);
  background: color-mix(in srgb, var(--green) 42%, var(--paper));
  border-radius: 4px 4px 0 0;
  position: relative;
  min-height: 1px;
}
.bar-area b {
  position: absolute;
  bottom: 100%;
  left: 50%;
  transform: translateX(-50%);
  font-weight: 550;
}
.bar-area > b {
  position: static;
  transform: none;
}
.province-table {
  margin-top: 20px;
}
.reason {
  text-align: left;
}
th button {
  margin-left: auto;
  font-size: 13px;
}
th[aria-sort]:not([aria-sort='none']) {
  color: var(--green);
}
details p {
  margin-bottom: 8px;
}
@media (max-width: 1000px) {
  .pickers {
    grid-template-columns: 1fr 1fr 1fr;
  }
  .map-grid {
    gap: 14px;
  }
  .tier-controls button {
    padding: 7px 10px;
  }
}
@media (max-width: 800px) {
  .map-grid {
    grid-template-columns: minmax(0, 1fr);
  }
  .measures div {
    padding-inline: 10px;
  }
  .measures strong {
    font-size: 26px;
  }
  .annual {
    gap: 2px;
  }
  .annual button {
    font-size: 12px;
  }
  .annual small {
    display: none;
  }
}
@media (max-width: 610px) {
  .pickers {
    grid-template-columns: minmax(0, 1.25fr) minmax(0, 1fr);
    gap: 9px;
  }
  .pickers label:nth-child(3) {
    grid-column: 1/-1;
  }
  .tier-controls {
    width: 100%;
  }
  .tier-controls button {
    font-size: 12px;
    padding: 7px 5px;
  }
  .region-card {
    padding: 15px;
  }
  .measures {
    grid-template-columns: 1fr 1fr;
    row-gap: 10px;
  }
  .measures div:first-child {
    grid-column: 1/-1;
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 6px;
    border-bottom: 1px solid var(--line);
    padding: 0 0 8px;
  }
  .measures div:nth-child(2) {
    border: 0;
    padding-left: 0;
  }
  .measures div:last-child {
    padding-right: 0;
  }
  .measures small,
  .measures span {
    font-size: 12px;
  }
  .annual {
    overflow-x: auto;
  }
  .annual button {
    min-width: 49px;
  }
  .key {
    gap: 6px;
    font-size: 11px;
  }
  .scale small {
    font-size: 10px;
  }
  .meta {
    font-size: 13px;
  }
}
.matrix td,
.matrix th {
  padding: 5px;
  text-align: center;
}
.matrix td:first-child,
.matrix th:first-child {
  position: sticky;
  left: 0;
  text-align: left;
  background: var(--paper);
  z-index: 1;
}
.matrix th:first-child {
  z-index: 3;
}
.matrix button:not(.btn) {
  padding: 7px 5px;
  border-radius: 5px;
  width: 100%;
  justify-content: center;
}
.matrix td.here button,
.matrix td button:hover {
  outline: 2px solid var(--green);
}
.matrix td span {
  color: var(--muted);
}
.history {
  scroll-margin-top: 85px;
}
@media (max-width: 610px) {
  .annual {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 8px;
    overflow: visible;
  }
  .bar-area {
    height: 48px;
  }
  .annual button {
    min-width: 0;
  }
  .annual small {
    display: block;
  }
  .annual button {
    padding-top: 23px;
  }
}
.pickers.main-settings {
  grid-template-columns: minmax(130px, 240px) minmax(95px, 130px);
}
.pickers.extras {
  grid-template-columns: repeat(auto-fit, minmax(min(220px, 100%), 1fr));
}
.filter-row {
  display: flex;
  flex-wrap: wrap;
  column-gap: 20px;
  align-items: baseline;
  margin: 14px 0;
}
.filter-row .main-settings {
  margin: 0;
  max-width: 100%;
}
.more-settings[open] {
  width: 100%;
  margin-top: 10px;
}
.more-settings {
  padding: 0;
  margin: 0;
}
.more-settings summary {
  border: 0;
  padding: 8px 0;
}
.more-settings .common {
  display: flex;
  margin-bottom: 8px;
}
@media (min-width: 740px) {
  .more-settings:not([open]) {
    align-self: flex-end;
  }
  .history .panel > .note + .warning {
    margin-top: 2px;
  }
}

.more-settings summary {
  font-size: 14px;
  color: var(--green);
  justify-content: flex-start;
  gap: 8px;
}
</style>

<style scoped>
@media (min-width: 611px) and (max-width: 1010px) {
  .annual {
    display: grid;
    grid-template-columns: repeat(8, 1fr);
  }
}
@media (max-width: 610px) {
  .annual {
    grid-template-columns: repeat(4, 1fr);
  }
}
</style>
