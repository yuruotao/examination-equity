<script setup>
import { computed, ref, watch } from 'vue'
import { Download, Search } from 'lucide-vue-next'
import { t, zh } from './i18n'
import { names, number, download } from './analysis'
import { distribution, total } from './opportunity'
import {
  cycles,
  regions,
  roster,
  benchmarks,
  referenceCount,
} from './allocations'
import {
  reports,
  pairs,
  reportStats,
  extraRows,
  directoryNames,
  directorySize,
  directoryCsv,
  reportPairs,
  reportCsv,
} from './reports'
import ProvinceMap from './ProvinceMap.vue'

const props = defineProps({ tab: String })
const province = ref('浙江'),
  year = ref('2026'),
  query = ref(''),
  filter = ref('all')
const tables = computed(() =>
  reports.filter((r) => r.region === province.value),
)
const table = computed(
  () => tables.value.find((r) => r.year === year.value) || tables.value.at(-1),
)
const choices = [...new Set(reports.map((r) => r.region))]
function pickProvince() {
  if (!tables.value.some((r) => r.year === year.value))
    year.value = tables.value.at(-1).year
  filter.value = 'all'
  query.value = ''
}
const filtered = computed(() =>
  table.value.rows.filter(
    (r) =>
      (!query.value || r[3].includes(query.value) || r[2] === query.value) &&
      (filter.value === 'all' ||
        (r[6] != null &&
          (filter.value === '211' || roster[r[6]].tier === filter.value))),
  ),
)
const sections = computed(() =>
  tables.value
    .filter((r) => r.scope === 'section')
    .map((r) => {
      const totalPlan = total(r.rows.map((a) => a[4]))
      const tagged = r.rows.filter((a) => a[6] != null)
      const group =
        filter.value === 'only211'
          ? 'only211'
          : filter.value === '211'
            ? '211'
            : '985'
      const count = total(
        tagged
          .filter((a) => group === '211' || roster[a[6]].tier === group)
          .map((a) => a[4]),
      )
      return { year: r.year, share: count / totalPlan, group }
    }),
)
const regionName = (k) => (zh.value ? k : names[k])
const scopes = computed(() => ({
  groups: t(
    'Regular undergraduate batch · subject groups',
    '本科普通类 · 院校专业组',
  ),
  section: t('Ordinary track · first section', '普通类第一段'),
  rankOnly: t('Regular round · ranks only', '普通类常规批 · 仅位次'),
  first: t('First batch', '本科一批'),
  regular: t('Regular undergraduate batch', '本科普通批'),
  selected: t('Selected universities only', '仅部分高校'),
  priority: t('Priority threshold only', '仅优先投档线以上'),
  intake: t(
    'Academic year 2018–19 · published column totals',
    '2018–2019 学年 · 分省表列合计',
  ),
  listed: t('Published provincial rows', '所列各省录取渠道'),
  main: t(
    'First or merged undergraduate batch outside Henan',
    '河南省外本科一批及本科批',
  ),
  simulation: t('Simulated first batch', '模拟一本'),
  compass: 'Gaokao Compass',
}))
const display = (v) => (v == null ? '—' : number(v))
const pairId = ref(0)
const pair = computed(() => pairs[pairId.value])
const paired = computed(() => reportStats(pair.value))
const percentage = (n) => (n == null ? '—' : (n * 100).toFixed(2) + '%')
const title = (r) =>
  r.name + ' · ' + (r.scope === 'intake' ? '2018–19' : r.year)
const search = ref(''),
  label = ref('江苏大学'),
  metric = ref('plans'),
  focus = ref('山东'),
  hide = ref(false)
const options = computed(() =>
  directoryNames.filter((n) => n.includes(search.value)),
)
watch(options, (v) => {
  if (!v.includes(label.value)) label.value = v[0] || ''
})
const cells = computed(() =>
  label.value
    ? extraRows(label.value).filter(
        (r) =>
          r.metric === metric.value &&
          !(hide.value && r.source === 'simulation'),
      )
    : [],
)
const yearly = computed(() =>
  cycles
    .slice()
    .reverse()
    .map((y) => {
      const rows = cells.value.filter((r) => r.year === y)
      const benchmark = benchmarks(y)[0]
      const records = rows.map((r) => ({
        ...r,
        base: referenceCount(y, r.key, benchmark),
      }))
      const stats = records.length > 1 ? distribution(records) : null
      return {
        year: y,
        benchmark,
        records,
        stats,
        count: records.length ? total(records.map((v) => v.count)) : null,
      }
    })
    .filter((v) => v.count),
)
const selected = ref('2022')
const current = computed(
  () => yearly.value.find((v) => v.year === selected.value) || yearly.value[0],
)
const map = computed(() =>
  regions.map((key) => {
    const row = current.value?.stats?.rows.find((r) => r.key === key)
    const ratio = row?.ratio
    const value = current.value?.records.find((r) => r.key === key)
    return {
      key,
      missing: !row,
      title:
        regionName(key) +
        ' · ' +
        display(value?.count) +
        (row ? ' · ' + ratio.toFixed(2) + '×' : ''),
      fill: !row
        ? 'var(--soft)'
        : ratio < 0.5
          ? '#a64b2a'
          : ratio < 0.95
            ? '#f2cf9d'
            : ratio <= 1.05
              ? '#dbdfe4'
              : ratio < 1.5
                ? '#a7bed7'
                : '#1b344e',
      ink: !row
        ? 'var(--muted)'
        : ratio < 0.5 || ratio >= 1.5
          ? 'white'
          : '#101c29',
    }
  }),
)
const record = computed(() =>
  current.value?.records.find((r) => r.key === focus.value),
)
function chooseYear(value) {
  year.value = value
  query.value = ''
}
</script>
<template>
  <div class="evidence" v-if="tab === 'releases'">
    <div class="row controls">
      <select
        v-model="province"
        @change="pickProvince"
        :aria-label="t('Province', '省份')"
      >
        <option v-for="k in choices" :key="k" :value="k">
          {{ regionName(k) }}
        </option>
      </select>
      <select
        v-model="year"
        :aria-label="t('Year', '年份')"
        @change="query = ''"
      >
        <option v-for="r in tables.slice().reverse()" :key="r.year">
          {{ r.year }}
        </option>
      </select>
      <select v-model="filter" :aria-label="t('Group', '组别')">
        <option value="all">{{ t('All entries', '所有院校') }}</option>
        <option value="985">985</option>
        <option value="211">{{ t('211 incl. 985', '211 含 985') }}</option>
        <option value="only211">{{ t('211 excl. 985', '211 非 985') }}</option>
      </select>
      <label class="search"
        ><Search :size="15" /><input
          v-model.trim="query"
          type="search"
          :placeholder="t('Name or school code', '校名或院校代码')"
      /></label>
      <button
        class="btn"
        :disabled="!filtered.length"
        @click="
          download(
            reportCsv([{ ...table, rows: filtered }]),
            province + '-' + year + '-filings',
          )
        "
      >
        <Download :size="15" /> CSV
      </button>
    </div>
    <p class="stats">
      <b>{{ scopes[table.scope] }}</b> · {{ number(filtered.length) }}
      {{ t('entries', '条记录') }}
      <template v-if="table.scope !== 'rankOnly'">
        · {{ t('Observed plans', '已收录计划') }}
        {{ number(total(filtered.map((r) => r[4]))) }}</template
      >
      <template v-if="table.rows[0].length > 7">
        · {{ number(total(filtered.map((r) => r[7]))) }}
        {{
          table.scope === 'groups'
            ? t('subject groups', '个专业组')
            : t('programme rows', '条专业记录')
        }}</template
      >
    </p>
    <p>
      {{
        t(
          'A filing is an application forwarded for review. Later offers may differ. Blanks mean unavailable. School and programme codes can change between years.',
          '投档指档案提交院校审核，最终录取人数可能不同。缺失留空，院校及专业代码可能随年份变化。',
        )
      }}
    </p>
    <p
      v-if="table.scope === 'selected' || table.scope === 'priority'"
      class="warning"
    >
      {{
        t(
          'Partial list. Excluded from comparisons.',
          '非完整批次，未计入省际比较。',
        )
      }}
    </p>
    <p v-if="table.scope === 'groups'">
      {{
        t(
          'Grouped by school code and track. A dash indicates an unavailable or bounded value. Counts include special categories listed in the same release.',
          '按院校代码和科类汇总，含同表所列专项。仅给出上下界或无数据的分数和位次显示为破折号。',
        )
      }}
    </p>
    <p v-else-if="table.scope === 'section'">
      {{
        t(
          'First-section programme plans and ranges of published cutoffs. The section changed in 2021 and can include short-cycle programmes. These totals stay outside the province inequality series.',
          '按学校汇总第一段专业计划及公布的分数线范围。2021 年起分段规则调整，可含专科专业，不纳入省际不平等序列。',
        )
      }}
    </p>
    <p v-else-if="table.scope === 'rankOnly'">
      {{
        t(
          'The 2026 release gives minimum ranks by programme. The range spans the published ranks for that institution. Quotas are unavailable.',
          '2026 年表只公布各专业最低位次。表中为每所院校各专业最低位次的范围，未公布计划数。',
        )
      }}
    </p>
    <p v-else-if="province === '山东' && year >= '2020'">
      {{
        t(
          'First-choice regular plans summed from programme rows. Since 2021 these workbooks publish filing plans and rank only.',
          '按普通类常规批第 1 次志愿专业投档计划汇总。自 2021 年起表内只有计划和最低位次，未提供投出人数。',
        )
      }}
    </p>
    <div v-if="sections.length" class="research">
      <div class="by-year">
        <h3>
          {{
            sections[0].group === 'only211'
              ? t('211 excluding 985', '211 不含 985')
              : sections[0].group
          }}
          · {{ t('Share of all listed plans', '占该段全部已列计划比例') }}
        </h3>
        <div>
          <button
            v-for="s in sections"
            :key="s.year"
            :aria-pressed="s.year === year"
            @click="chooseYear(s.year)"
          >
            <span>{{ (100 * s.share).toFixed(1) }}%</span
            ><i :style="{ height: s.share * 130 + 'px' }"></i>{{ s.year }}
          </button>
        </div>
        <p class="definition">
          {{
            t(
              'Based on matched university codes. The chart uses the entire section regardless of search. The first-section definition changed in 2021.',
              '按已识别的高校代码计算，搜索不会改变全表分母。2021 年一段范围调整，跨年比较应区分口径。',
            )
          }}
        </p>
      </div>
    </div>
    <div class="scroll">
      <table>
        <thead>
          <tr>
            <th>{{ t('Code', '代码') }}</th>
            <th>{{ t('University', '院校') }}</th>
            <th v-if="table.scope !== 'rankOnly'">{{ t('Plan', '计划数') }}</th>
            <template v-if="table.rows[0].length > 7"
              ><template v-if="table.scope === 'groups'"
                ><th>{{ t('Track', '科类') }}</th>
                <th>{{ t('Forwarded', '投档数') }}</th></template
              >
              <th>
                {{
                  table.scope === 'groups'
                    ? t('Groups', '专业组数')
                    : t('Programmes', '专业数')
                }}
              </th>
              <th v-if="table.scope !== 'rankOnly'">
                {{ t('Cutoffs', '分数线') }}
              </th>
              <th>{{ t('Published ranks', '已公布位次') }}</th></template
            >
            <template v-else
              ><th>{{ t('Track', '科类') }}</th>
              <th>{{ t('Forwarded', '投出数') }}</th></template
            >
            <th>{{ t('Source', '来源') }}</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(r, i) in filtered" :key="i">
            <td>{{ r[2] }}</td>
            <td>{{ r[3] }}</td>
            <td v-if="table.scope !== 'rankOnly'">{{ display(r[4]) }}</td>
            <template v-if="r.length > 7"
              ><template v-if="table.scope === 'groups'"
                ><td>{{ r[1] }}</td>
                <td>{{ display(r[5]) }}</td></template
              >
              <td>{{ r[7] }}</td>
              <td v-if="table.scope !== 'rankOnly'">
                {{
                  r[8] == null ? '—' : r[8] === r[9] ? r[8] : r[8] + '–' + r[9]
                }}
              </td>
              <td>
                {{ r[10] ? number(r[10]) + '–' + number(r[11]) : '—' }}
              </td></template
            >
            <template v-else
              ><td>{{ r[1] }}</td>
              <td>{{ display(r[5]) }}</td></template
            >
            <td>
              <a :href="table.urls[r[0]]" target="_blank" rel="noreferrer"
                >{{ t('Table', '原表') }} ↗</a
              >
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
  <div v-else-if="tab === 'reports'" class="evidence">
    <div class="row controls">
      <select v-model="pairId" :aria-label="t('University report', '院校报告')">
        <option v-for="(r, i) in pairs" :key="i" :value="i">
          {{ title(r) }}
        </option>
      </select>
      <a :href="pair.url" target="_blank" rel="noreferrer"
        >{{ t('University publication', '院校原文') }} ↗</a
      >
      <button class="btn" @click="download(reportPairs([pair]), title(pair))">
        <Download :size="15" /> CSV
      </button>
    </div>
    <p>
      {{ scopes[pair.scope] }} · {{ paired.records.length }}
      {{ t('provinces', '省区市') }}
    </p>
    <p v-if="pair.scope === 'intake'" class="warning">
      {{
        t(
          'Table 1.2 sums to 6,256 planned places. The text cites 6,674 approved places. The two columns have different scope. No shortfall is inferred.',
          '表 1.2 分省计划合计 6,256，报告正文核准计划 6,674。统计范围不同，不能据此推断超录。',
        )
      }}
    </p>
    <div class="scroll">
      <table class="summary-table">
        <thead>
          <tr>
            <th>{{ t('Measure', '口径') }}</th>
            <th>{{ t('Count', '人数') }}</th>
            <th>{{ t('Weighted Gini', '加权基尼系数') }}</th>
            <th>{{ t('Dissimilarity D', '差异指数 D') }}</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(v, i) in [paired.plans, paired.admits]" :key="i">
            <td>
              {{ i ? t('Admitted', '录取') : t('Reported plan', '表列计划') }}
            </td>
            <td>{{ number(v.seats) }}</td>
            <td>{{ v.gini.toFixed(3) }}</td>
            <td>{{ percentage(v.d) }}</td>
          </tr>
        </tbody>
      </table>
    </div>
    <p>
      {{
        t(
          'Relative to high school graduates in the same year in the listed provinces. Admissions can differ from enrolments. These reports stay separate from compiled totals.',
          '以各表所列省份同年普通高中毕业生为参照。录取人数与实际报到人数可能有差异。各份报告独立核算，未叠加到汇编总数。',
        )
      }}
    </p>
    <div class="scroll">
      <table>
        <thead>
          <tr>
            <th>{{ t('Province', '生源省份') }}</th>
            <th>{{ t('Plan', '表列计划') }}</th>
            <th>{{ t('Admitted', '录取人数') }}</th>
            <th>{{ t('Graduates', '高中毕业生') }}</th>
            <th>{{ t('Admitted per 10,000', '每万人录取数') }}</th>
            <th>{{ t('Representation', '代表比') }}</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(r, i) in paired.records" :key="r.key">
            <td>{{ regionName(r.key) }}</td>
            <td>{{ number(r.plan) }}</td>
            <td>{{ number(r.admitted) }}</td>
            <td>{{ number(r.base) }}</td>
            <td>{{ paired.admits.rows[i].rate.toFixed(2) }}</td>
            <td>{{ paired.admits.rows[i].ratio.toFixed(2) }}×</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
  <div class="evidence directory" v-else>
    <div class="row controls">
      <label class="search"
        ><Search :size="15" /><input
          v-model.trim="search"
          type="search"
          :placeholder="t('University name in Chinese', '搜索院校或校区')"
      /></label>
      <select v-model="label" :aria-label="t('Source label', '源表名称')">
        <option v-for="v in options.slice(0, 150)" :key="v">{{ v }}</option>
        <option v-if="label && !options.slice(0, 150).includes(label)">
          {{ label }}
        </option>
      </select>
      <select v-model="metric" :aria-label="t('Measure', '口径')">
        <option value="plans">{{ t('Plans', '招生计划') }}</option>
        <option value="reported">
          {{ t('Reported admissions', '汇编录取人数') }}
        </option>
      </select>
      <button
        class="btn"
        @click="download(directoryCsv([label]), label + '-records')"
        :disabled="!label"
      >
        <Download :size="15" />{{ t('Both series', '全部口径') }} CSV
      </button>
    </div>
    <p>
      <b
        >{{ number(options.length) }} / {{ number(directoryNames.length) }}
        {{ t('source labels', '个院校名称') }}</b
      >
      · {{ number(directorySize) }}
      {{
        t(
          'observations. Type to narrow the first 150 results. Campus and programme labels may refer to the same institution.',
          '个观测值。下拉框显示前 150 项，请输入关键词筛选。不同校区或专业名称可能指向同一所高校。',
        )
      }}
    </p>
    <label v-if="metric === 'plans'"
      ><input type="checkbox" v-model="hide" />{{
        t('Exclude preliminary Shaanxi plans', '排除陕西模拟计划')
      }}</label
    >
    <template v-if="current">
      <p class="stats">
        {{ label }} · {{ current.year }} · {{ current.records.length }}
        {{ t('reporting provinces', '个省区市有数据') }} ·
        {{ t('Weighted Gini', '加权基尼系数') }}
        {{ current.stats?.gini.toFixed(3) ?? '—' }} · D
        {{ percentage(current.stats?.d) }}
      </p>
      <p>
        {{
          t(
            'Colour shows the ratio of place share to reference population share. Orange is below 0.95×, green above 1.05×. Fewer than two provinces suppress comparison. Coverage changes across years.',
            '颜色表示名额份额与参照人群份额的比值。橙色低于 0.95 倍，绿色高于 1.05 倍。少于两省不计算差异，各年样本不同。',
          )
        }}
      </p>
      <div class="split">
        <div>
          <ProvinceMap
            :cells="map"
            :region="focus"
            :caption="label"
            @select="focus = $event"
          />
          <p class="stats">
            {{ regionName(focus) }} · {{ display(record?.count) }}
            {{ record?.partial ? t('partial', '部分专业缺失') : '' }}
            <template v-if="record">
              · {{ scopes[record.source] }}
              <a
                v-for="(url, i) in record.urls"
                :key="url"
                :href="url"
                target="_blank"
                rel="noreferrer"
                >{{ t('Source', '来源') }} {{ i + 1 }} ↗
              </a></template
            >
          </p>
        </div>
        <div>
          <p>
            {{
              t(
                'Choose a year to update the map. Select a province for its full history.',
                '点击年份更新地图，选择省份查看历年数据。',
              )
            }}
          </p>
          <div class="scroll">
            <table>
              <thead>
                <tr>
                  <th>{{ t('Year', '年份') }}</th>
                  <th>{{ regionName(focus) }}</th>
                  <th>{{ t('Provinces', '省份数') }}</th>
                  <th>{{ t('Total', '合计') }}</th>
                  <th>Gini</th>
                  <th>D</th>
                </tr>
              </thead>
              <tbody>
                <tr
                  v-for="r in yearly"
                  :key="r.year"
                  @click="selected = r.year"
                  :class="{ current: r.year === current.year }"
                >
                  <td>
                    <button>{{ r.year }}</button>
                  </td>
                  <td>
                    {{ display(r.records.find((v) => v.key === focus)?.count) }}
                  </td>
                  <td>{{ r.records.length }}</td>
                  <td>{{ number(r.count) }}</td>
                  <td>{{ r.stats?.gini.toFixed(3) ?? '—' }}</td>
                  <td>{{ percentage(r.stats?.d) }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
      <p>
        {{
          t(
            'The benchmark through 2013 is same-year graduates. From 2014 it is the previous final-year cohort. Only positive counts enter. A missing row can reflect an unavailable source or no allocation.',
            '2013 年及以前参照当年普高毕业生，此后参照上年高三学生。仅计入已知正数。空白可能表示未收录或未安排计划。',
          )
        }}
      </p>
    </template>
    <p v-else>
      {{
        t(
          'No data for this selection. Try another label or measure.',
          '该选项暂无数据，请切换校名或口径。',
        )
      }}
    </p>
  </div>
</template>
<style scoped>
.evidence {
  padding-top: 6px;
  min-width: 0;
}
.evidence p {
  margin: 12px 0;
}
.evidence p,
.evidence label {
  font-size: 13px;
  color: var(--muted);
  line-height: 1.7;
}
.stats,
.stats b,
.evidence p b {
  color: var(--green) !important;
}
.stats {
  font-weight: 600;
  font-size: 15px !important;
}
.controls {
  margin-bottom: 16px;
  flex-wrap: wrap;
  gap: 12px;
}
.controls select {
  max-width: 100%;
  width: auto;
}
.directory .controls select {
  max-width: min(300px, 100%);
}
input[type='checkbox'] {
  width: auto;
  margin-right: 8px;
  vertical-align: middle;
}
.split {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
  gap: 24px;
  align-items: start;
}
.split > div {
  min-width: 0;
}
.split tbody tr {
  cursor: pointer;
}
.split tr:hover,
.split tr.current,
.summary-table td {
  background: var(--soft);
  color: var(--green);
}
.scroll {
  overflow: auto;
  max-height: 480px;
}
.warning {
  color: var(--orange, #ba602f) !important;
}
@media (max-width: 940px) {
  .split {
    grid-template-columns: 100%;
  }
}
</style>
