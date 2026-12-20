<script setup>
import { ref, computed } from 'vue'
import { Search, Download } from 'lucide-vue-next'
import { t, zh } from './i18n'
import { names, number, download } from './analysis'
import {
  cycles,
  bucket,
  release,
  schoolRecords,
  schoolStats,
  schoolIndices,
  availableYears,
  academy,
} from './allocations'
const props = defineProps({ settings: Object, region: String })
const emit = defineEmits(['openSchool'])
const s = props.settings
const q = ref('')
const view = ref('count')
const across = computed(() => view.value !== 'count')
const years = cycles.slice().reverse()
const table = computed(() =>
  Object.fromEntries(years.map((y) => [y, release(y, props.region, s.kind)])),
)
const data = computed(() =>
  bucket(s.tier).map((item) => {
    const cells = Object.fromEntries(
      years.map((year) => {
        if (across.value) {
          const r = schoolStats(s.kind, year, item, s.excludeSimulation)
          return [year, { ...r, incomplete: r.partial.length > 0 }]
        }
        const row = table.value[year]
        return [
          year,
          {
            count: row.counts?.[item.id],
            incomplete: row.incomplete?.includes(item.id),
          },
        ]
      }),
    )
    return { ...item, cells }
  }),
)
const shown = computed(() =>
  data.value
    .filter(
      (item) =>
        !q.value || item.root.includes(q.value) || item.name.includes(q.value),
    )
    .map((item) => ({
      ...item,
      n: item.cells[s.year][view.value],
      years: years.filter((y) => item.cells[y][view.value] != null).length,
    }))
    .sort((a, b) => (b.n ?? -1) - (a.n ?? -1)),
)
function format(cell) {
  if (view.value === 'count') return number(cell.count)
  return view.value === 'gini'
    ? cell.gini.toFixed(3)
    : (100 * cell.d).toFixed(2) + '%'
}
function choose(y, item) {
  if (!availableYears(s.kind).includes(y)) return
  s.school = item.id
  s.year = y
  s.compare = ''
  s.common = false
  if (!across.value) s.excludeSimulation = false
  if (across.value || y === '2025') s.benchmark = 'seniors'
  if (y < '2014') s.benchmark = 'graduates'
  emit('openSchool')
}
function setSeries() {
  s.compare = ''
  if (!availableYears(s.kind).includes(s.year)) s.year = '2022'
}
function changeYear(y) {
  s.year = y
  s.compare = ''
  if (y === '2025') s.benchmark = 'seniors'
  if (y < '2014') s.benchmark = 'graduates'
}
function exportTable() {
  if (across.value)
    return download(
      schoolIndices(shown.value, [s.kind], s.excludeSimulation),
      'universities-' + s.tier + '-' + s.kind + '-inequality',
    )
  download(
    schoolRecords([props.region], shown.value),
    props.region + '-' + s.tier + '-2010-2025',
  )
}
</script>
<template>
  <div class="school-grid">
    <div class="row controls">
      <select
        :value="s.tier"
        @change="
          ($event) => {
            s.tier = $event.target.value
            s.school = null
          }
        "
        :aria-label="t('Tier', '类别')"
      >
        <option value="985">{{ t('All 985', '全部 985') }} · 39</option>
        <option value="211">
          {{ t('211 incl. 985', '211 含 985') }} · 112
        </option>
        <option value="only211">
          {{ t('211 excl. 985', '211 非 985') }} · 73
        </option>
      </select>
      <select
        v-model="s.kind"
        @change="setSeries"
        :aria-label="t('Measure', '口径')"
      >
        <option value="plans">{{ t('Plans', '招生计划') }}</option>
        <option value="reported">
          {{ t('Reported admissions', '汇编录取人数') }}
        </option>
        <option value="first">
          {{ t('First-batch plans', '本科一批计划') }}
        </option>
      </select>
      <select
        v-model="view"
        class="value-mode"
        :aria-label="t('Table values', '表格数值')"
      >
        <option value="count">
          {{ t('Counts in selected province', '所选省份人数') }}
        </option>
        <option value="gini">
          {{ t('Weighted Gini across provinces', '省际加权基尼系数') }}
        </option>
        <option value="d">
          {{ t('Dissimilarity across provinces', '省际差异指数 D') }}
        </option>
      </select>
      <label class="search"
        ><Search :size="15" /><input
          type="search"
          v-model.trim="q"
          :placeholder="t('University name in Chinese', '搜索校名或曾用名')"
          :aria-label="t('University', '院校')"
      /></label>
      <button class="btn" @click="exportTable" :disabled="!shown.length">
        <Download :size="15" />{{
          across ? t('Indices', '指标') : t('All series', '全部口径')
        }}
        CSV
      </button>
    </div>
    <p>
      <b
        >{{
          across
            ? t('Across reporting provinces', '有数据的省份之间')
            : zh
              ? region
              : names[region]
        }}
        · {{ shown.length }} {{ t('schools', '所院校') }}</b
      >
      ·
      {{
        t(
          'Select a year heading to sort. Choose a number to open the school’s map. A dash means no usable figure.',
          '点击年份排序，点击数字打开该校分省地图。破折号表示没有可用数字。',
        )
      }}
    </p>
    <template v-if="across">
      <p class="note">
        {{
          t(
            'Small numbers give the province count for each result. Through 2013 the reference is same-year graduates, then the previous final-year cohort. Coverage varies, so use the fixed sample on the map page to compare years.',
            '小字为参与计算的省份数。2013 年及以前用同年毕业生，此后用上年普高高三在校生作参照。不同院校和年份的省份范围不同，请在地图页用固定样本比较历年变化。',
          )
        }}
      </p>
      <label class="sim" v-if="s.kind !== 'reported'"
        ><input type="checkbox" v-model="s.excludeSimulation" />{{
          t(
            'Exclude Shaanxi simulation plans for 2018–23',
            '排除陕西 2018–2023 年模拟计划',
          )
        }}</label
      >
    </template>
    <div class="scroll">
      <table>
        <thead>
          <tr>
            <th>{{ t('Ministry list', '教育部名单') }}</th>
            <th>{{ t('Years', '年数') }}</th>
            <th v-for="y in years" :key="y" :class="{ mark: s.year === y }">
              <button
                @click="changeYear(y)"
                :disabled="!availableYears(s.kind).includes(y)"
              >
                {{ y }}{{ s.year === y ? ' ↓' : '' }}
              </button>
            </th>
          </tr>
        </thead>
        <tbody>
          <tr
            v-for="item in shown"
            :key="item.id"
            :class="{ active: item.id === s.school }"
          >
            <td>
              <button @click="choose(s.year, item)" :title="item.root">
                {{ item.name }}
                <span>{{ item.tier === '985' ? '985' : '211' }}</span>
              </button>
            </td>
            <td>{{ item.years }}</td>
            <td v-for="y in years" :key="y" :class="{ mark: s.year === y }">
              <button
                v-if="item.cells[y][view] != null"
                @click="choose(y, item)"
              >
                {{ format(item.cells[y])
                }}{{ item.cells[y].incomplete ? '*' : '' }}
                <small v-if="across"
                  >{{ item.cells[y].n }} {{ t('prov.', '省') }}</small
                ></button
              ><span v-else>—</span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <p v-if="!shown.length">
      {{
        t(
          'No matching schools in the selected group.',
          '该类别下没有匹配院校。',
        )
      }}
    </p>
    <p class="note">
      {{
        t(
          'An asterisk marks partial counts. Categories follow historical Ministry entries. Campuses are grouped with the parent school. Plan and reported admission series may cover different routes. Do not subtract them.',
          '星号表示部分专业缺失。按教育部历史名单归并校区，计划与汇编录取可能覆盖不同渠道，不能直接相减。',
        )
      }}
    </p>
    <p class="note" v-if="region === '陕西'">
      {{
        t(
          'Shaanxi plans in 2018–24 cover the first batch only, including simulation plans in 2018–23.',
          '陕西 2018–2024 年限本科一批，2018–2023 年为模拟计划数。',
        )
      }}
    </p>
    <p v-if="s.tier !== '985'" class="note">
      <a :href="academy" target="_blank" rel="noreferrer"
        >{{
          t(
            'Central Conservatory of Music · national admissions rules',
            '中央音乐学院 · 全国统一招生规则',
          )
        }}
        ↗</a
      >
    </p>
  </div>
</template>
<style scoped>
.sim {
  display: block;
  font-size: 13px;
  margin-bottom: 12px;
}
.sim input {
  width: auto;
  margin-right: 6px;
}
td button:has(small) {
  display: grid;
  text-align: right;
  gap: 3px;
}
td small {
  font-size: 11px;
  color: var(--muted);
}

th:first-child,
td:first-child {
  position: sticky;
  left: 0;
  z-index: 1;
  background: var(--paper);
  border-right: 1px solid var(--line);
}
th:first-child {
  z-index: 3;
  background: var(--soft);
}
th {
  z-index: 2;
}
th button,
td:not(:first-child) button {
  margin-left: auto;
}
td button:hover,
.mark button {
  color: var(--green);
  text-decoration: underline;
}
.mark {
  background: var(--soft);
}
td span {
  color: var(--muted);
  font-size: 12px;
}
td:nth-child(2),
th:nth-child(2) {
  text-align: right;
}
@media (max-width: 600px) {
  td,
  th {
    padding: 10px 8px;
    font-size: 12px;
  }
  td:first-child button {
    white-space: normal;
    min-width: 94px;
    max-width: 110px;
    text-align: left;
    display: block;
  }
}
</style>
