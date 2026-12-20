<script setup>
import { ref, computed, watch } from 'vue'
import { Download, ChevronDown } from 'lucide-vue-next'
import {
  interval,
  availableYears,
  benchmarks,
  indicators,
  isSimulation,
} from './allocations'
import { number, names, download } from './analysis'
import { t, zh } from './i18n'
const props = defineProps({ settings: Object, title: String })
const s = props.settings
const expanded = ref(false)
const years = computed(() =>
  availableYears(s.kind).filter((y) => benchmarks(y).includes(s.benchmark)),
)
const start = ref('2022')
const end = ref(years.value.at(-1))
watch(years, (ys) => {
  if (!ys.includes(end.value)) end.value = ys.at(-1)
  if (!ys.includes(start.value) || start.value >= end.value) {
    start.value = ys.find((y) => y >= '2022' && y < end.value) || ys[0]
  }
})
const runs = computed(() => interval(s, start.value, end.value))
const sample = computed(() => runs.value[0])
const hasPreliminary = computed(() =>
  runs.value.some((r) => isSimulation('陕西', r.year, r.kind)),
)
function save() {
  download(
    indicators(runs.value),
    'gaokao-matched-' +
      s.kind +
      '-' +
      s.tier +
      '-' +
      start.value +
      '-' +
      end.value,
  )
}
</script>
<template>
  <details class="matched-trend" @toggle="expanded = $event.target.open">
    <summary>
      {{
        t(
          'Inequality over time · same provinces and schools',
          '历年不平等程度 · 固定省份与院校',
        )
      }}<ChevronDown :size="16" />
    </summary>
    <template v-if="expanded">
      <p>{{ title }}</p>
      <div class="range">
        <label
          >{{ t('From', '起始年')
          }}<select v-model="start">
            <option v-for="y in years" :disabled="y >= end" :key="y">
              {{ y }}
            </option>
          </select></label
        >
        <label
          >{{ t('Through', '结束年')
          }}<select v-model="end">
            <option v-for="y in years" :disabled="y <= start" :key="y">
              {{ y }}
            </option>
          </select></label
        >
        <button class="btn" :disabled="sample.rows.length < 2" @click="save">
          <Download :size="15" /> CSV
        </button>
      </div>
      <label class="omit" v-if="hasPreliminary"
        ><input type="checkbox" v-model="s.excludeSimulation" />{{
          t(
            'Exclude Shaanxi’s simulated first-batch plans in 2018–23 across all comparisons',
            '所有对比均排除陕西 2018–2023 年本科一批模拟计划',
          )
        }}</label
      >
      <p>
        <b
          >{{ sample.rows.length }} {{ t('provinces', '省区市') }} ·
          {{ sample.basket.length }} {{ t('schools', '所院校') }}</b
        >
        {{
          sample.rows
            .map((r) => (zh ? r.key : names[r.key]))
            .join(zh ? '、' : ', ')
        }}
      </p>
      <template v-if="sample.rows.length >= 2">
        <p>
          {{
            t(
              'This range has its own sample. Every included province has counts for these schools in every year. Batch and programme definitions may still change.',
              '此处单独选取样本，只保留区间内每年、每个入选省份均有数据的院校。批次与专业范围仍可能变化。',
            )
          }}
        </p>
        <div class="scroll">
          <table>
            <thead>
              <tr>
                <th>{{ t('Year', '年份') }}</th>
                <th>{{ t('Count', '人数') }}</th>
                <th>{{ t('Per 10,000', '每万人') }}</th>
                <th>{{ t('Weighted Gini', '加权基尼系数') }}</th>
                <th>{{ t('Dissimilarity D', '差异指数 D') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="r in runs" :key="r.year">
                <th scope="row">{{ r.year }}</th>
                <td>{{ number(r.seats) }}</td>
                <td>{{ ((10000 * r.seats) / r.population).toFixed(2) }}</td>
                <td>{{ r.gini.toFixed(3) }}</td>
                <td>{{ (r.d * 100).toFixed(2) }}%</td>
              </tr>
            </tbody>
          </table>
        </div>
        <details class="included">
          <summary>
            {{ t('Included universities', '纳入的院校')
            }}<ChevronDown :size="14" />
          </summary>
          <p>{{ sample.basket.map((item) => item.name).join('、') }}</p>
        </details>
      </template>
      <p v-else class="warning">
        {{
          t(
            'Too few observations for a comparison. Try a shorter period or another group. At least two provinces must report a common set of schools every year.',
            '无法计算。至少两个省份须每年均有共同院校数据，请缩短区间或切换院校类别。',
          )
        }}
      </p>
    </template>
  </details>
</template>
<style scoped>
p {
  font-size: 13px;
  line-height: 1.65;
  color: var(--muted);
  margin: 6px 0 12px;
}
p b {
  color: var(--green);
  margin-right: 8px;
}
.range,
.omit,
.range label {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
  font-size: 13px;
}
.range {
  gap: 16px;
  margin: 10px 0;
}
.range select {
  width: auto;
}
.omit {
  display: block;
}
.omit input {
  width: auto;
  vertical-align: middle;
  margin-right: 6px;
}
.included summary {
  font-size: 13px;
}
.warning {
  color: var(--orange, var(--muted));
}
th[scope='row'] {
  text-align: left;
  font-variant-numeric: tabular-nums;
}
</style>
