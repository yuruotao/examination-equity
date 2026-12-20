<script setup>
import { computed, ref } from 'vue'
import { Download, ArrowRight, ChevronDown, ArrowUpDown } from 'lucide-vue-next'
import { zh, t } from './i18n'
import { number, rank, download, names, sources } from './analysis'
import { equity, schools, links, exportMetrics } from './opportunity'
import ProvinceMap from './ProvinceMap.vue'

const region = defineModel('region', { required: true })
defineEmits(['schools'])
const mode = ref('plans'),
  school = ref(''),
  tier = ref('p985'),
  reference = ref('candidates')
const planned = computed(() => mode.value === 'plans')
const group = computed(() => (planned.value ? 'plans' : tier.value))
const base = computed(() => (planned.value ? 'graduates' : reference.value))
const result = computed(() =>
  equity(group.value, base.value, planned.value ? school.value : ''),
)
const selected = computed(() =>
  result.value.rows.find((r) => r.key === region.value),
)
const label = (k) => (zh.value ? k : names[k])
const pct = (v, d = 2) => (100 * v).toFixed(d) + '%'
const whole = (n) =>
  Math.round(Math.abs(n)) === 0
    ? '0'
    : (n >= 0 ? '+' : '−') + number(Math.round(Math.abs(n)))
const tags = computed(() => ({
  graduates: t('Regular high school graduates', '普通高中毕业生'),
  candidates: t('Candidates in study', '文献考生人数'),
  undergrad: t('Undergraduate admits in study', '文献本科录取人数'),
}))
const countLabel = computed(() =>
  planned.value
    ? t('Planned seats', '计划名额')
    : t('Est. admissions', '录取估计'),
)
const categories = computed(() => ({
  p985: '985',
  all211: t('211 incl. 985', '211（含 985）'),
  only211: t('211 excl. 985 · derived', '211（不含 985）· 推算'),
  undergrad: t('All undergraduate', '本科合计'),
}))
const tierComparison = computed(() =>
  Object.keys(categories.value)
    .filter((key) => !(key === 'undergrad' && base.value === 'undergrad'))
    .map((key) => {
      const series = equity(key, base.value)
      return {
        key,
        d: series.d,
        gini: series.gini,
        province: series.rows.find((r) => r.key === region.value),
      }
    }),
)
function chooseMode(k) {
  mode.value = k
  resetScroll()
}
function chooseTier(e) {
  resetScroll()
  if (e.target.value === 'undergrad' && reference.value === 'undergrad')
    reference.value = 'candidates'
  tier.value = e.target.value
}
const palette = [
  '#a94b26',
  '#de9359',
  '#f2cf9d',
  '#dce0e5',
  '#a7bed7',
  '#456d98',
  '#1b344e',
]
const thresholds = [0.5, 0.75, 0.95, 1.05, 1.25, 1.5]
const cells = computed(() =>
  result.value.rows.map((r) => {
    const b = thresholds.filter((x) => r.ratio >= x).length
    return {
      key: r.key,
      fill: palette[b],
      ink: [0, 6].includes(b) ? '#fff' : '#101c29',
      title:
        label(r.key) + ' · ' + r.ratio.toFixed(2) + '× · ' + number(r.count),
    }
  }),
)
const sort = ref('ratio'),
  asc = ref(false)
const order = computed(() =>
  rank(result.value.rows, (r) => (asc.value ? 1 : -1) * r[sort.value]),
)
const rowsEl = ref(null)
function resetScroll() {
  if (rowsEl.value) rowsEl.value.scrollTop = 0
}
function sortBy(key) {
  if (key === sort.value) asc.value = !asc.value
  else {
    sort.value = key
    asc.value = false
  }
  resetScroll()
}
function save() {
  download(
    exportMetrics([{ ...result.value, rows: order.value }]),
    'gaokao-' +
      result.value.year +
      '-' +
      (result.value.school || group.value) +
      '-' +
      base.value,
  )
}
const headings = computed(() => ({
  ratio: t('Representation', '代表比'),
  count: countLabel.value,
  base: t('Population', '参照人数'),
  rate: t('Per 10,000', '每万人名额'),
  expected: t('Proportional', '按比例应占'),
  gap: t('Difference', '名额差'),
  contribution: t('Contribution to D (pp)', '对 D 贡献（百分点）'),
}))
</script>
<template>
  <div class="access">
    <section class="panel equity">
      <div class="row controls">
        <h2>{{ t('Access by candidate province', '生源省份的入学机会') }}</h2>
        <div class="switcher">
          <button
            v-for="(v, k) in {
              plans: t('2023 plans', '2023 招生计划'),
              study: t('2024 estimates', '2024 录取估计'),
            }"
            :key="k"
            :aria-pressed="mode === k"
            @click="chooseMode(k)"
          >
            {{ v }}
          </button>
        </div>
      </div>
      <div class="filters">
        <label v-if="planned"
          >{{ t('Project 985 sample', '985 高校样本') }}
          <select v-model="school" @change="resetScroll">
            <option value="">
              {{ t('All 32 universities', '全部 32 所高校') }}
            </option>
            <option v-for="s in schools" :key="s">{{ s }}</option>
          </select></label
        >
        <label v-else
          >{{ t('Admissions group', '录取类别')
          }}<select :value="tier" @change="chooseTier">
            <option v-for="(val, k) in categories" :value="k" :key="k">
              {{ val }}
            </option>
          </select></label
        >
        <label
          >{{ t('Reference population', '参照人群') }}
          <select v-if="!planned" v-model="reference" @change="resetScroll">
            <option
              v-for="(val, k) in tags"
              :value="k"
              :key="k"
              :disabled="k === 'undergrad' && tier === 'undergrad'"
            >
              {{ val }}
            </option>
          </select>
          <span v-else>{{ tags.graduates }}</span>
        </label>
      </div>
      <p v-if="planned" class="context">
        {{
          t(
            '32 of 39 universities. Seats are assigned to candidate provinces. Graduates approximate cohort size and differ from actual applicants.',
            '按生源省份统计，覆盖 39 所 985 高校中的 32 所。以普通高中毕业人数近似衡量同届规模，与实际报考人数有差异。',
          )
        }}
      </p>
      <p v-else class="context warning">
        {{
          t(
            'Research estimates only. The study counts 12,667,000 candidates across 31 provinces, versus 13,420,000 official registrations. Definitions may vary. All comparisons use the selected reference, without scaling to national registrations.',
            '文献估计。31 省考生合计 1,266.7 万，与官方报名数 1,342 万相差 75.3 万，各地口径可能不同。按所选人群计算，未按官方总数补齐。',
          )
        }}
        {{
          tier === 'only211'
            ? t(
                'Subtraction assumes 211 includes 985.',
                '推算假设 211 包含 985。',
              )
            : ''
        }}
      </p>
      <div class="metrics counts">
        <div>
          <p>{{ countLabel }} · {{ t('31 provinces', '31 省区市') }}</p>
          <strong>{{ number(result.seats) }}</strong><small
            >{{ t('Per 10,000', '每万人名额') }} ·
            {{ result.mean.toFixed(2) }}</small
          >
        </div>
        <div>
          <p>{{ t('Weighted Gini', '加权基尼系数') }}</p>
          <strong>{{ result.gini.toFixed(3) }}</strong><small>{{
            t('0 means equal places per person', '0 表示各省人均名额相同')
          }}</small>
        </div>
        <div>
          <p>{{ t('Dissimilarity index D', '差异指数 D') }}</p>
          <strong>{{ pct(result.d) }}</strong><small
            >{{
              t(
                'Proportional allocation would shift about',
                '按比例分配需调整约',
              )
            }}
            {{ number(Math.round(result.d * result.seats))
            }}{{ t(' places', ' 个名额') }}</small
          >
        </div>
      </div>
      <div class="geography">
        <div class="chart">
          <div class="key">
            <span>{{ t('Below 1×', '低于 1 倍') }}</span>
            <div>
              <div class="ramp">
                <i
                  v-for="color in palette"
                  :style="{ background: color }"
                  :key="color"
                ></i>
              </div>
              <div class="marks">
                <small v-for="x in thresholds" :key="x">{{ x }}</small>
              </div>
            </div>
            <span>{{ t('Above 1×', '高于 1 倍') }}</span>
          </div>
          <ProvinceMap
            :region="region"
            :cells="cells"
            :caption="
              t('Representation relative to population share', '各省代表比')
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
              <option v-for="(_, k) in names" :key="k" :value="k">
                {{ label(k) }}
              </option>
            </select>
          </div>
          <div
            class="value"
            :class="selected.ratio < 1 ? 'negative' : 'positive'"
          >
            {{ selected.ratio.toFixed(2) }}×
          </div>
          <p>
            {{
              t(
                'Representation · 1× means proportional',
                '代表比 · 1 倍表示份额相等',
              )
            }}
          </p>
          <div class="bars">
            <div
              v-for="(v, k) in {
                share: selected.share,
                weight: selected.weight,
              }"
              :key="k"
            >
              <div class="row">
                <span>{{
                  k === 'share'
                    ? t('Share of places', '名额份额')
                    : t('Share of reference population', '参照人群份额')
                }}</span><b>{{ pct(v) }}</b>
              </div>
              <div class="track">
                <div
                  :class="k"
                  :style="{
                    width: pct(v / Math.max(selected.share, selected.weight)),
                  }"
                ></div>
              </div>
            </div>
          </div>
          <dl>
            <div
              v-for="(val, key) in {
                count: number(selected.count),
                base: number(selected.base),
                rate: selected.rate.toFixed(2),
                expected: number(Math.round(selected.expected)),
                gap: whole(selected.gap),
                contribution: (selected.contribution * 100).toFixed(2),
              }"
              :key="key"
            >
              <dt>{{ headings[key] }}</dt>
              <dd>{{ val }}</dd>
            </div>
          </dl>
          <button
            class="btn"
            @click="$emit('schools', planned ? 'sample' : 'actual')"
          >
            {{
              planned
                ? t('See university plans', '查看该省院校计划')
                : t('See four separate reports', '另查四份院校报告')
            }}<ArrowRight :size="16" />
          </button>
        </aside>
      </div>
      <div class="tier-compare" v-if="!planned">
        <h3>
          {{ label(region) }} ·
          {{ t('2024 estimates by admission group', '2024 年各类录取估计') }}
        </h3>
        <p>
          {{ t('Reference group', '参照人群') }} · {{ tags[base] }} ·
          {{
            t(
              'Groups overlap. The 211-only row assumes that 211 includes 985.',
              '各类别有重叠，不能相加。非 985 的 211 人数假设 211 包含 985 后相减得到。',
            )
          }}
        </p>
        <div class="scroll">
          <table>
            <thead>
              <tr>
                <th>{{ t('Group', '类别') }}</th>
                <th>{{ countLabel }}</th>
                <th>{{ headings.expected }}</th>
                <th>{{ headings.ratio }}</th>
                <th>{{ headings.gap }}</th>
                <th>{{ t('31 provinces · Gini', '31 省 · 加权基尼') }}</th>
                <th>{{ t('31 provinces · D', '31 省 · 差异指数') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr
                v-for="r in tierComparison"
                :key="r.key"
                :class="{ active: r.key === tier }"
                @click="tier = r.key"
              >
                <td>
                  <button @click="tier = r.key">{{ categories[r.key] }}</button>
                </td>
                <td>{{ number(r.province.count) }}</td>
                <td>{{ number(Math.round(r.province.expected)) }}</td>
                <td>
                  <b>{{ r.province.ratio.toFixed(3) }}×</b>
                </td>
                <td>{{ whole(r.province.gap) }}</td>
                <td>{{ r.gini.toFixed(3) }}</td>
                <td>{{ pct(r.d) }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
      <p class="note">
        {{
          t(
            'This measures deviations from population shares. It cannot establish discrimination or individual admission chances.',
            '指标衡量相对人口比例的偏离，不能据此认定歧视或推断个人录取概率。',
          )
        }}
      </p>
      <p class="note warning" v-if="planned">
        {{
          t(
            'Jilin’s school rows total 5,004 versus 5,504 in the source summary. We use the school rows throughout.',
            '吉林各校合计 5,004 人，来源汇总为 5,504 人。本站统一按院校明细加总。',
          )
        }}
      </p>
      <details>
        <summary>
          {{ t('Assumptions, methods and sources', '口径、计算方法与来源')
          }}<ChevronDown :size="16" />
        </summary>
        <p>
          {{
            t(
              'Proportional places equal all covered places times the province’s population share. Representation is the observed count divided by that benchmark. D is half the sum of absolute differences between place shares and population shares. Each contribution is shown in percentage points.',
              '按比例应占名额为样本总名额乘以本省参照人群份额。代表比为观察人数除以该参照值。差异指数 D 为名额份额与人群份额之差绝对值之和的一半，分省贡献以百分点表示。',
            )
          }}
        </p>
        <p>
          {{
            t(
              'The weighted Gini is the average absolute gap in places per person across every pair of provinces, weighted by both population shares and divided by twice the overall mean. Both indices measure between-province differences only. Calculations use unrounded numbers.',
              '加权基尼为各省人均名额两两差值绝对值的加权平均，除以总体人均名额的两倍。权重为两省人口份额的乘积。两项指数只衡量省际差异，计算使用未舍入数值。',
            )
          }}
        </p>
        <p v-if="planned">
          {{
            t(
              'Secondary compilation. Includes some early, special and preparatory plans. Omits Strong Foundation, comprehensive evaluation, arts and sports. Harbin Institute of Technology includes its Shenzhen campus. The seven missing universities are listed below.',
              '二手汇编，部分含提前批、专项与预科，不含强基、综评、艺术和体育。哈工大含深圳校区。未覆盖的七所高校为',
            )
          }}
          北京大学、清华大学、复旦大学、上海交通大学、浙江大学、西安交通大学、国防科技大学。
        </p>
        <p v-else>
          {{
            t(
              'Huang Wenrui, Education Study, Table 1 (2026). The underlying local releases were not independently verified. The 211-only estimate subtracts 985 from the reported 211 total. Switching to all undergraduate admits compares the composition of admissions. These data cannot measure plan fulfilment for 2023.',
              '黄温瑞《教育研讨》2026 年表 1，未独立核实各省原始公告。非 985 的 211 录取估计按表中 211 减去 985 推算。以本科录取人数为参照可比较录取结构。不能由此推算 2023 计划完成率。',
            )
          }}
        </p>
        <div class="links">
          <a
            :href="planned ? links.plans : links.study"
            target="_blank"
            rel="noreferrer"
            >{{
              planned
                ? t('Plan compilation', '招生计划汇编')
                : t('Huang · Table 1', '黄温瑞 · 表 1')
            }}
            ↗</a
          >
          <a
            v-if="!planned"
            :href="sources.college[2024]"
            target="_blank"
            rel="noreferrer"
            >{{ t('Official registrations', '官方报名人数') }} ↗</a
          >
          <a
            v-if="base === 'graduates'"
            :href="sources.regional[result.year].hs"
            target="_blank"
            rel="noreferrer"
            >{{ t('Ministry · graduates', '教育部 · 高中毕业人数') }} ↗</a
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
    </section>
    <section class="panel full province-table">
      <div class="row controls">
        <h2>{{ t('Provincial comparison', '省际比较') }}</h2>
        <button class="btn" @click="save"><Download :size="15" />CSV</button>
      </div>
      <p>
        {{ result.year }} ·
        {{
          planned
            ? school || t('32 Project 985 universities', '32 所 985 高校')
            : categories[tier] + ' · ' + countLabel
        }}
        · {{ tags[base] }} {{ number(result.population) }} ·
        {{
          t(
            'Select a column to sort or a province to update the map.',
            '点击列名排序，选择省份联动地图。',
          )
        }}
      </p>
      <div class="scroll" ref="rowsEl">
        <table>
          <thead>
            <tr>
              <th>#</th>
              <th>{{ t('Province', '生源省份') }}</th>
              <th
                v-for="(v, k) in headings"
                :key="k"
                :aria-sort="
                  sort === k ? (asc ? 'ascending' : 'descending') : 'none'
                "
              >
                <button @click="sortBy(k)">
                  {{ v
                  }}<template v-if="sort === k">{{ asc ? '↑' : '↓' }}</template
                  ><ArrowUpDown v-else :size="12" />
                </button>
              </th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="r in order"
              :key="r.key"
              :class="{ active: region === r.key }"
              @click="region = r.key"
            >
              <td>{{ r.rank }}</td>
              <td>
                <button @click="region = r.key">{{ label(r.key) }}</button>
              </td>
              <td :class="r.ratio < 1 ? 'negative' : 'positive'">
                <b>{{ r.ratio.toFixed(3) }}×</b>
              </td>
              <td>{{ number(r.count) }}</td>
              <td>{{ number(r.base) }}</td>
              <td>{{ r.rate.toFixed(2) }}</td>
              <td>{{ number(Math.round(r.expected)) }}</td>
              <td>{{ whole(r.gap) }}</td>
              <td>{{ (100 * r.contribution).toFixed(3) }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>
  </div>
</template>
<style scoped>
.tier-compare th:nth-child(2) {
  text-align: right;
}
.tier-compare p {
  margin-top: 6px;
}
.switcher,
.filters,
.filters label,
.key,
.ramp,
.marks,
dl div {
  display: flex;
  align-items: center;
}
.switcher {
  border-radius: 10px;
  padding: 4px;
  background: var(--soft);
  font-size: 14px;
}
.switcher button {
  color: var(--muted);
  padding: 7px 16px;
  justify-content: center;
  flex: 1;
  white-space: nowrap;
}
.switcher [aria-pressed='true'] {
  background: var(--green-bg);
  color: white;
  border-radius: 7px;
}
.filters {
  gap: 12px 28px;
  flex-wrap: wrap;
  margin: 18px 0 8px;
}
.filters label {
  gap: 10px;
  color: var(--muted);
  font-size: 14px;
}
.filters span,
.filters select {
  color: var(--text);
}
.context {
  font-size: 13px;
}
.warning {
  color: var(--orange);
}
.metrics {
  display: grid;
  grid-template-columns: 1fr 1fr 1.15fr;
  margin: 18px 0 0;
  border-block: 1px solid var(--line);
  padding-block: 18px;
}
.metrics div {
  padding-inline: 24px;
  border-left: 1px solid var(--line);
}
.metrics div:first-child {
  border: 0;
  padding-left: 0;
}
.metrics strong {
  display: block;
  font: 600 33px/1.35 var(--serif);
}
.metrics small {
  font-size: 13px;
  color: var(--muted);
}
.geography {
  display: grid;
  grid-template-columns: minmax(0, 1.55fr) minmax(300px, 1fr);
  gap: 24px;
  align-items: center;
  margin-top: 22px;
}
.key {
  justify-content: center;
  gap: 12px;
  font-size: 12px;
  color: var(--muted);
}
.key > div {
  width: 61%;
}
.ramp {
  border-radius: 4px;
  overflow: hidden;
}
.ramp i {
  flex: 1;
  height: 9px;
}
.marks {
  margin: 3px 7.14% 0;
}
.marks small {
  font-size: 11px;
  flex: 1;
  text-align: center;
}
.region-card {
  background: var(--soft);
  border-radius: 14px;
  padding: 20px 23px;
  font-size: 14px;
}
.value {
  font: 600 46px/1.2 var(--serif);
  margin-top: 10px;
}
.bars {
  margin: 18px 0;
  font-size: 13px;
}
.track {
  background: var(--line);
  height: 8px;
  border-radius: 5px;
  overflow: hidden;
  margin: 4px 0 12px;
}
.track div {
  height: 100%;
  background: var(--green);
  border-radius: 5px;
}
.track .weight {
  background: var(--blue);
}
dl div {
  justify-content: space-between;
  border-top: 1px solid var(--line);
  padding: 6px 0;
  gap: 10px;
}
dd {
  margin: 0;
  font-weight: 650;
}
dt {
  color: var(--muted);
}
details {
  margin-top: 14px;
}
details p {
  margin-bottom: 10px;
}
.province-table {
  margin-top: 20px;
}
th button {
  margin-left: auto;
  gap: 5px;
  font-size: 13px;
}
th[aria-sort]:not([aria-sort='none']) {
  color: var(--green);
}
@media (max-width: 800px) {
  .geography {
    grid-template-columns: minmax(0, 1fr);
    gap: 8px;
  }
  .metrics div {
    padding-inline: 10px;
  }
  .metrics strong {
    font-size: 25px;
  }
}
@media (max-width: 610px) {
  .switcher {
    width: 100%;
  }
  .switcher button {
    font-size: 13px;
    padding: 7px;
  }
  .filters label {
    width: 100%;
    justify-content: space-between;
    font-size: 13px;
  }
  .filters select {
    max-width: 70%;
  }
  .metrics {
    grid-template-columns: 1fr 1fr;
    row-gap: 12px;
    padding-block: 12px;
  }
  .metrics div:first-child {
    grid-column: 1/-1;
    border-bottom: 1px solid var(--line);
    padding: 0 0 10px;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 6px;
  }
  .metrics div:nth-child(2) {
    padding-left: 0;
    border: none;
  }
  .metrics div:last-child {
    padding-right: 0;
  }
  .metrics p {
    font-size: 13px;
  }
  .metrics small {
    font-size: 12px;
  }
  .key {
    gap: 6px;
    font-size: 11px;
  }
  .marks small {
    font-size: 10px;
  }
  .region-card {
    padding: 16px;
  }
}
</style>
