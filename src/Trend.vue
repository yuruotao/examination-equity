<script setup>
import { computed, ref, watch } from 'vue'
import { data, exams, number, signed } from './analysis'
import { labels, t, zh, measure } from './i18n'
const props = defineProps({ exam: String })
const mode = ref('count'),
  hide = ref([]),
  active = ref(null)
const choices = computed(() => (props.exam ? [props.exam] : exams))
const visible = computed(() =>
  choices.value.filter((k) => !hide.value.includes(k)),
)
function toggle(k) {
  hide.value = hide.value.includes(k)
    ? hide.value.filter((x) => x !== k)
    : visible.value.length > 1
      ? [...hide.value, k]
      : hide.value
}
const years = computed(() =>
  [...new Set(visible.value.flatMap((k) => Object.keys(data[k])))]
    .sort()
    .filter((y) => props.exam || +y >= 2020)
    .slice(mode.value === 'annual' ? 1 : 0),
)
function val(k, y) {
  const d = data[k]
  if (!d[y] || (mode.value === 'annual' && !d[y - 1])) return null
  return mode.value === 'count'
    ? d[y] / 1e6
    : 100 * (d[y] / d[mode.value === 'annual' ? y - 1 : 2020] - 1)
}
const bounds = computed(() => {
  const all = visible.value
    .flatMap((k) => years.value.map((y) => val(k, y)))
    .filter((n) => n != null)
  const spread = Math.max(...all, 0) - Math.min(...all, 0)
  const step =
    [0.25, 0.5, 1, 2, 3, 5, 10, 15, 20, 25, 30, 40, 50, 100, 200].find(
      (n) => n * 5 >= spread,
    ) || 500
  const min = Math.floor(Math.min(...all, 0) / step) * step
  const max = Math.ceil(Math.max(...all, 0) / step) * step
  return {
    min,
    max,
    ticks: Array.from(
      { length: 1 + (max - min) / step },
      (_, i) => min + i * step,
    ),
  }
})
const x = (i) => (100 * i) / (years.value.length - 1)
const py = (n) =>
  (100 * (bounds.value.max - n)) / (bounds.value.max - bounds.value.min)
const points = (k) =>
  years.value
    .map((y, i) => (val(k, y) == null ? null : [x(i) * 6, py(val(k, y)) * 2]))
    .filter(Boolean)
function line(k) {
  const p = points(k)
  return 'M' + p.join('L')
}
function onMove(e) {
  const rect = e.currentTarget.getBoundingClientRect()
  active.value = Math.min(
    years.value.length - 1,
    Math.max(
      0,
      Math.round(
        ((e.clientX - rect.left) / rect.width) * (years.value.length - 1),
      ),
    ),
  )
}
const show = (n) =>
  mode.value === 'count'
    ? zh.value
      ? Math.round(n * 100) + '万'
      : n + 'M'
    : n + '%'
watch([mode, visible], () => (active.value = null))
</script>
<template>
  <section class="panel trend" :class="{ long: years.length > 12 }">
    <div class="row">
      <h2>{{ t('Participation trends', '考试规模趋势') }}</h2>
      <select v-model="mode" :aria-label="t('Chart measure', '趋势指标')">
        <option value="count">{{ t('Totals', '人数') }}</option>
        <option value="change">{{ t('Since 2020', '较 2020 年') }}</option>
        <option value="annual">{{ t('Annual change', '同比变化') }}</option>
      </select>
    </div>
    <div class="legend">
      <button
        v-for="k in choices"
        :key="k"
        :class="[k, { off: hide.includes(k) }]"
        :aria-pressed="!hide.includes(k)"
        :disabled="choices.length === 1"
        @click="toggle(k)"
      >
        <i></i>{{ labels[k] }}
      </button>
    </div>
    <div
      class="plot"
      @pointermove="onMove"
      @pointerleave="active = null"
      @click="onMove"
    >
      <div
        class="gridline"
        v-for="n in bounds.ticks"
        :key="n"
        :style="{ top: py(n) + '%' }"
      >
        <span>{{ show(n) }}</span>
      </div>
      <svg viewBox="0 0 600 200" preserveAspectRatio="none" aria-hidden="true">
        <g v-for="k in visible" :class="k" :key="k">
          <defs>
            <linearGradient :id="'wash' + k" x2="0" y2="1">
              <stop stop-color="var(--color)" stop-opacity=".105" />
              <stop offset="1" stop-color="var(--color)" stop-opacity=".005" />
            </linearGradient>
          </defs>
          <path
            v-if="mode === 'count'"
            :d="line(k) + 'V200H0Z'"
            :fill="'url(#wash' + k + ')'"
          />
          <path
            :d="line(k)"
            stroke="var(--color)"
            fill="none"
            stroke-width="2.6"
            stroke-linejoin="round"
            vector-effect="non-scaling-stroke"
          />
        </g>
      </svg>
      <div
        v-for="(year, i) in years"
        :key="year"
        class="year"
        :class="{
          hover: active === i,
          mutedTick:
            years.length > 12 &&
            i !== 0 &&
            i !== years.length - 1 &&
            (+year % 5 !== 0 || years.length - i < 4),
        }"
        :style="{ left: x(i) + '%' }"
      >
        <button
          @focus="active = i"
          @blur="active = null"
          :aria-label="
            year +
            ' ' +
            visible
              .map(
                (k) =>
                  labels[k] +
                  ' ' +
                  (data[k][year] ? number(data[k][year]) : '—'),
              )
              .join(' ')
          "
        >
          {{ year }}
        </button>
        <template v-for="k in visible" :key="k"
          ><i
            v-if="data[k][year]"
            :class="k"
            :style="{ top: py(val(k, year)) + '%' }"
          ></i
        ></template>
      </div>
      <div
        v-if="active != null && years[active]"
        class="tooltip"
        :style="
          active >= years.length / 2
            ? { right: Math.min(34, 100 - x(active)) + '%' }
            : { left: Math.min(30, x(active)) + '%' }
        "
      >
        <strong>{{ years[active] }}</strong>
        <div v-for="k in visible" :key="k" :class="k">
          <i></i>{{ labels[k] }}
          <b>{{
            !data[k][years[active]]
              ? '—'
              : mode === 'count'
                ? number(data[k][years[active]])
                : signed(val(k, years[active])) + '%'
          }}</b>
        </div>
      </div>
    </div>
    <p class="caption">
      {{
        exam
          ? measure(exam) +
            t(' by exam cycle.', '，按考试年度统计。') +
            (exam === 'college'
              ? t(
                  ' Hover or tap to inspect each year. Provincial score coverage varies.',
                  ' 移动指针或点按可查询逐年人数。各年分档表覆盖地区不同。',
                )
              : t(
                  ' Before 2020 these series include historical compilations. See Sources for each year.',
                  ' 2020 年以前含历史汇编，逐年出处见数据来源。',
                ))
          : t(
              'College and graduate figures count registrations. Civil service figures count written exam attendees.',
              '高考与考研为报名人数，国考为公共科目笔试实考人数。',
            )
      }}
    </p>
  </section>
</template>
