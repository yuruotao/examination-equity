<script setup>
import { ref, computed, onActivated } from 'vue'
import { filingYears, filingRows, filings, release } from './plans'
import CutoffSearch from './CutoffSearch.vue'
import { lazy } from './lazy'
const SourceExplorer = lazy(() => import('./SourceExplorer.vue'))
import SchoolHistory from './SchoolHistory.vue'
defineProps({ settings: Object })
defineEmits(['openSchool'])
import { Download, Search } from 'lucide-vue-next'
import { t, zh } from './i18n'
import { number, download, names } from './analysis'
import {
  equity,
  schools,
  plans,
  paired,
  scopes,
  links,
  datasets,
  total,
} from './opportunity'

const region = defineModel('region', { required: true })
const name = (key) => (zh.value ? key : names[key])
const schoolPlans = schools.map((school) =>
  equity('plans', 'graduates', school),
)
const provinceRows = computed(() =>
  schoolPlans
    .map(({ school, rows, seats }) => ({
      school,
      seats,
      ...rows.find((r) => r.key === region.value),
    }))
    .sort((a, b) => b.count - a.count),
)
const pairId = ref(''),
  across = ref(false)
onActivated(() => {
  if (lookup.value === 'actual') {
    across.value = false
    pairId.value = ''
  }
})
const matched = computed(() =>
  paired.filter(
    (r) =>
      (!pairId.value || r.id === pairId.value) &&
      (across.value || r.key === region.value),
  ),
)
const tier = ref(''),
  track = ref(''),
  q = ref('')
const batchYear = ref('2024')
const simulation = computed(() => batchYear.value !== '2024')
const filedName = computed(() =>
  simulation.value
    ? t('Simulated filings', '模拟投档数')
    : t('Files forwarded', '投档数'),
)
const planName = computed(() =>
  simulation.value
    ? t('Simulated plan', '模拟计划数')
    : t('Planned places', '计划数'),
)
const batchLinks = computed(() => {
  const urls = release(batchYear.value, '陕西', 'plans').urls
  return { ...links, sn1: urls[0], sn2: urls[1] }
})
const records = computed(() =>
  filings(batchYear.value)
    .filter(
      (r) =>
        (!tier.value ||
          r.tier === tier.value ||
          (tier.value === 'all211' && r.tier === '985') ||
          (tier.value === 'all211' && r.tier === '211')) &&
        (!track.value || r.track === track.value) &&
        (!q.value || r.school.includes(q.value) || r.code.includes(q.value)),
    )
    .sort((a, b) => b.plan - a.plan),
)
const sum = (key) => number(total(records.value.map((r) => r[key])))
const delta = (n) => (n > 0 ? '+' : '') + number(n)
const lookup = defineModel('lookup', { required: true })
function downloadPlans() {
  const [header, ...all] = datasets['plans-2023']()
  download(
    [header, ...all.filter((r) => r[0] === region.value)],
    'gaokao-2023-' + region.value,
  )
}
</script>
<template>
  <div class="access explorer">
    <section class="panel">
      <div class="row controls">
        <h2>{{ t('University records', '院校招生明细') }}</h2>
        <label
          v-if="['series', 'sample', 'actual'].includes(lookup)"
          class="row"
          >{{ t('Candidate province', '生源省份') }}
          <select
            v-model="region"
            @change="across = false"
            :aria-label="t('Candidate province', '生源省份')"
          >
            <option v-for="(_, k) in names" :value="k" :key="k">
              {{ name(k) }}
            </option>
          </select></label
        >
      </div>
      <div class="dataset-choice">
        <label
          >{{ t('Look up', '查询内容') }}
          <select v-model="lookup">
            <optgroup :label="t('School search', '院校查询')">
              <option value="cutoffs">
                {{ t('Cutoff scores and ranks', '最低分与位次') }}
              </option>
              <option value="series">
                {{
                  t('985 / 211 plans and admissions', '985 / 211 计划与录取')
                }}
              </option>
              <option value="directory">
                {{ t('Other universities', '其他院校') }}
              </option>
            </optgroup>
            <optgroup :label="t('Published tables', '公开报表')">
              <option value="releases">
                {{ t('Provincial filings', '省级投档表') }}
              </option>
              <option value="reports">
                {{ t('University reports', '院校公开报告') }}
              </option>
            </optgroup>
            <optgroup :label="t('Case studies', '专题样本')">
              <option value="sample">
                {{ t('2023 · 985 plans', '2023 · 985 计划') }}
              </option>
              <option value="actual">
                {{ t('2024 · Plan vs. admitted', '2024 · 计划与录取') }}
              </option>
              <option value="batch">
                {{ t('Shaanxi first batch', '陕西一本') }}
              </option>
            </optgroup>
          </select></label
        >
      </div>
      <CutoffSearch v-if="lookup === 'cutoffs'" v-model:region="region" />
      <SourceExplorer
        v-else-if="['directory', 'reports', 'releases'].includes(lookup)"
        :key="lookup"
        :tab="lookup"
      />
      <SchoolHistory
        v-else-if="lookup === 'series'"
        :region="region"
        :settings="settings"
        @openSchool="$emit('openSchool')"
      />
      <template v-else-if="lookup === 'sample'">
        <div class="row controls">
          <b
            >{{ name(region) }} · {{ number(total(plans[region])) }}
            {{
              t(
                'planned seats across 32 universities',
                '个计划名额 · 32 所高校',
              )
            }}</b
          >
          <button class="btn" @click="downloadPlans">
            <Download :size="15" />CSV
          </button>
        </div>
        <p>
          {{
            t(
              'The ratio compares this province’s share of each university’s plan with its share of 2023 regular high school graduates. The map lets you compare one university across all provinces.',
              '逐校比较该省计划名额占比与该省 2023 年普通高中毕业生占比。可在省际公平地图中选择一所学校查看各省分配。',
            )
          }}
        </p>
        <p v-if="region === '吉林'" class="negative">
          {{
            t(
              'The source summary lists 5,504 seats. The school rows sum to 5,004.',
              '来源汇总列出 5,504 人，院校明细合计为 5,004 人。',
            )
          }}
        </p>
        <div class="scroll">
          <table>
            <thead>
              <tr>
                <th>{{ t('University', '院校') }}</th>
                <th>{{ t('Category', '类别') }}</th>
                <th>{{ t('Local plan', '该省计划') }}</th>
                <th>{{ t('All provinces', '31 省合计') }}</th>
                <th>{{ t('Local share', '该省份额') }}</th>
                <th>{{ t('Proportional', '按比例应占') }}</th>
                <th>{{ t('Representation', '代表比') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="r in provinceRows" :key="r.school">
                <td>{{ r.school }}</td>
                <td>985</td>
                <td>
                  <b>{{ number(r.count) }}</b>
                </td>
                <td>{{ number(r.seats) }}</td>
                <td>{{ (r.share * 100).toFixed(2) }}%</td>
                <td>{{ r.expected.toFixed(1) }}</td>
                <td :class="r.ratio >= 1 ? 'positive' : 'negative'">
                  {{ r.ratio.toFixed(2) }}×
                </td>
              </tr>
            </tbody>
          </table>
        </div>
        <p class="note">
          {{
            t(
              'Partial coverage. The two Harbin Institute of Technology columns are combined.',
              '仅覆盖部分高校。哈尔滨工业大学与深圳校区合并统计。',
            )
          }}
          <a :href="links.plans" target="_blank" rel="noreferrer"
            >{{ t('Source tables', '来源表格') }} ↗</a
          >
        </p>
      </template>
      <template v-else-if="lookup === 'actual'">
        <div class="row controls">
          <select v-model="pairId" :aria-label="t('Institution', '院校')">
            <option value="">
              {{ t('All four reports', '全部四份院校报告') }}
            </option>
            <option v-for="([s], id) in scopes" :key="id" :value="id">
              {{ s }}
            </option>
          </select>
          <label class="row"
            ><input type="checkbox" v-model="across" />{{
              t('Show all provinces', '显示所有省份')
            }}</label
          >
          <button
            class="btn"
            :disabled="!matched.length"
            @click="
              download(
                datasets['intakes-2024'](matched),
                'gaokao-institution-2024',
              )
            "
          >
            <Download :size="15" />CSV
          </button>
        </div>
        <p>
          {{
            t(
              'Compare the plan and admitted count within each report. These four reports cover different programmes. Unlisted provinces have unknown counts. Select a university name for its source.',
              '各行均在同一院校、同一口径内对照计划数与录取数。四份报告所含项目不同，未列省份人数未知。点击校名查阅来源。',
            )
          }}
        </p>
        <div class="scroll">
          <table>
            <thead>
              <tr>
                <th>{{ t('Candidate province', '生源省份') }}</th>
                <th>{{ t('Institution · source', '院校 · 来源') }}</th>
                <th>{{ t('Coverage', '范围') }}</th>
                <th>{{ t('Plan', '计划数') }}</th>
                <th>{{ t('Admitted', '录取数') }}</th>
                <th>{{ t('Admitted − plan', '录取 − 计划') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="r in matched" :key="r.id + r.key">
                <td>{{ name(r.key) }}</td>
                <td>
                  <a :href="links[r.id]" target="_blank" rel="noreferrer"
                    >{{ r.school }} ↗</a
                  >
                </td>
                <td class="scope">{{ t(scopes[r.id][1], scopes[r.id][2]) }}</td>
                <td>{{ number(r.plan) }}</td>
                <td>
                  <b>{{ number(r.actual) }}</b>
                </td>
                <td>{{ delta(r.change) }}</td>
              </tr>
            </tbody>
          </table>
        </div>
        <p v-if="!matched.length">
          {{
            t(
              'No matching report for this province. Select all provinces to see available records.',
              '该省暂无对应报告。勾选显示所有省份可查看已收录地区。',
            )
          }}
        </p>
        <p class="note">
          {{ matched.length }} / {{ paired.length }}
          {{
            t(
              'reported province–institution pairs. A difference is a change from the plan. It cannot tell us why the count changed.',
              '条院校与省份记录。差额描述计划与录取之间的人数变化，无法据此判断原因。',
            )
          }}
        </p>
      </template>
      <template v-else>
        <div class="row controls">
          <select v-model="batchYear" :aria-label="t('Year', '年份')">
            <option v-for="year in filingYears.slice().reverse()" :key="year">
              {{ year }}
            </option>
          </select>
          <label class="search"
            ><Search :size="15" /><input
              type="search"
              :placeholder="t('University or code', '院校名称或代码')"
              v-model.trim="q"
              :aria-label="t('University or code', '院校名称或代码')"
          /></label>
          <select v-model="tier" :aria-label="t('Category', '类别')">
            <option value="">
              {{ t('All first-batch entries', '全部一本院校') }}
            </option>
            <option value="985">985</option>
            <option value="all211">
              {{ t('211 incl. 985', '211（含 985）') }}
            </option>
            <option value="211">
              {{ t('211 excl. 985', '211（不含 985）') }}
            </option>
            <option value="other">{{ t('Other entries', '其他院校') }}</option>
          </select>
          <select v-model="track" :aria-label="t('Track', '科类')">
            <option value="">{{ t('Both tracks', '全部科类') }}</option>
            <option value="文史">{{ t('Humanities', '文史') }}</option>
            <option value="理工">{{ t('Science', '理工') }}</option>
          </select>
          <button
            class="btn"
            :disabled="!records.length"
            @click="
              download(
                filingRows([batchYear], records),
                'gaokao-shaanxi-' + batchYear,
              )
            "
          >
            <Download :size="15" />CSV
          </button>
        </div>
        <p>
          {{
            t(
              'Shaanxi’s 2018–23 tables label both columns as simulations. The 2024 columns are plans and filings. A forwarded application can still be rejected.',
              '陕西 2018–2023 年本科一批表中两列为模拟计划和模拟投档，2024 年为计划和投档。投档后仍可能退档，投档数不能当作录取数。',
            )
          }}
        </p>
        <b
          >{{ number(records.length) }} {{ t('entries', '条记录') }} ·
          {{ planName }} {{ sum('plan') }} · {{ filedName }}
          {{ sum('filed') }}</b
        >
        <div class="scroll">
          <table>
            <thead>
              <tr>
                <th>{{ t('Code', '代号') }}</th>
                <th>{{ t('Institution', '院校') }}</th>
                <th>{{ t('Track', '科类') }}</th>
                <th>{{ t('Category', '院校类别') }}</th>
                <th>{{ planName }}</th>
                <th>{{ filedName }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(r, i) in records" :key="i">
                <td>{{ r.code }}</td>
                <td>{{ r.school }}</td>
                <td>{{ r.track }}</td>
                <td>
                  {{
                    r.tier === 'other'
                      ? t('Other', '其他')
                      : r.tier === '211'
                        ? t('211 excl. 985', '211（非 985）')
                        : '985'
                  }}
                </td>
                <td>{{ number(r.plan) }}</td>
                <td>{{ number(r.filed) }}</td>
              </tr>
            </tbody>
          </table>
        </div>
        <p v-if="!records.length">
          {{ t('No matching records.', '没有符合筛选条件的记录。') }}
        </p>
        <p class="note">
          {{
            t(
              'The categories use historical Ministry lists with campus and name matches.',
              '院校类别按教育部历史名单匹配，含校区与更名处理。',
            )
          }}
          <a
            v-for="(v, k) in {
              sn1: '陕西 · 文史',
              sn2: '陕西 · 理工',
              985: '教育部 · 985',
              211: '教育部 · 211',
            }"
            :key="k"
            :href="batchLinks[k]"
            target="_blank"
            rel="noreferrer"
            >{{ v }} ↗</a
          >
        </p>
      </template>
    </section>
  </div>
</template>
<style scoped>
.explorer p {
  margin: 12px 0;
}
.explorer td:nth-child(2) {
  text-align: left;
}
.explorer label {
  font-size: 14px;
}
.explorer a {
  margin-right: 10px;
}
button:disabled {
  opacity: 0.5;
  cursor: default;
}
</style>
