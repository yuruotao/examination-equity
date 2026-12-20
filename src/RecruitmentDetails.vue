<script setup>
import { computed, ref, watch } from 'vue'
import { Download } from 'lucide-vue-next'
import { t } from './i18n'
import { number, download } from './analysis'
import {
  agencyStats,
  local,
  sexEligibility,
  eligibilityCsv,
  siteCsv,
} from './expanded'
const props = defineProps({
  region: String,
  year: String,
  field: Number,
  label: String,
})
const report = computed(() => local[props.region][props.year])
const access = computed(() => sexEligibility(report.value.eligibility || []))
const gapText = (g) =>
  g == null ? '—' : (g > 0 ? '+' : '') + g.toFixed(2) + t(' pp', ' 个百分点')
const pct = (n, d) => (d ? ((100 * n) / d).toFixed(1) + '%' : '—')
const byArea = ref(false),
  search = ref('')
watch(
  () => props.region,
  () => {
    byArea.value = false
    search.value = ''
  },
)
const series = computed(() =>
  byArea.value && report.value.cities
    ? report.value.eligibility
        .map((row) => ({ key: row[0], ...sexEligibility([row]) }))
        .sort((a, b) => b.gap - a.gap)
    : Object.entries(local[props.region])
        .filter(([, v]) => v.eligibility)
        .map(([key, v]) => ({ key, ...sexEligibility(v.eligibility) }))
        .reverse(),
)
const siteStats = computed(() =>
  agencyStats(report.value.sites || [], props.field),
)
const siteRows = computed(() =>
  (report.value.sites || [])
    .filter((r) => r[0].includes(search.value.trim()))
    .sort((a, b) => b[2] - a[2]),
)
</script>
<template>
  <details v-if="report.eligibility" class="eligibility">
    <summary>
      {{ t('Eligibility by sex', '职位性别限制') }} · {{ year }} ·
      {{ gapText(access.gap) }}
    </summary>
    <div class="row controls">
      <h3>
        {{ t('Planned places by published restriction', '计划人数与性别要求') }}
      </h3>
      <button
        class="btn"
        @click="download(eligibilityCsv([region]), region + '-eligibility')"
      >
        <Download :size="15" /> {{ t('All years', '历年') }} CSV
      </button>
    </div>
    <div class="split" aria-hidden="true">
      <i
        v-for="key in ['open', 'male', 'female']"
        :key="key"
        :style="{ width: pct(access[key], access.total) }"
      ></i>
    </div>
    <div class="legend-sex">
      <span
        >{{ t('Unrestricted', '不限') }} <b>{{ number(access.open) }}</b></span
      ><span
        >{{ t('Men only', '限男') }} <b>{{ number(access.male) }}</b></span
      ><span
        >{{ t('Women only', '限女') }} <b>{{ number(access.female) }}</b></span
      >
    </div>
    <p>
      {{ t('Men meet the sex requirement for', '男性符合性别要求的名额占') }}
      <b>{{ pct(access.men, access.total) }}</b
      >{{ t(' of places and women for ', '，女性占 ')
      }}<b>{{ pct(access.women, access.total) }}</b
      >{{
        t(
          '. Both groups can apply for unrestricted places. The gap is the men’s share minus the women’s share. Other requirements still apply. These figures describe initial vacancies only.',
          '。不限性别的名额同时计入两组，差值为男性占比减女性占比。仍须满足其他资格要求，数据只反映初始计划。',
        )
      }}
    </p>
    <div v-if="report.cities" class="row controls">
      <button
        class="btn"
        :class="{ primary: !byArea }"
        :aria-pressed="!byArea"
        @click="byArea = false"
      >
        {{ t('By year', '分年份') }}
      </button>
      <button
        class="btn"
        :class="{ primary: byArea }"
        :aria-pressed="byArea"
        @click="byArea = true"
      >
        {{ t('By local group', '分地区') }}
      </button>
    </div>
    <div class="scroll">
      <table>
        <thead>
          <tr>
            <th>{{ byArea ? t('Group', '分组') : t('Year', '年份') }}</th>
            <th>{{ t('Planned', '计划') }}</th>
            <th>{{ t('Unrestricted', '不限') }}</th>
            <th>{{ t('Men only', '限男') }}</th>
            <th>{{ t('Women only', '限女') }}</th>
            <th>{{ t('Gap in pp', '差值（百分点）') }}</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="r in series" :key="r.key">
            <td>
              {{ r.key === '其他' ? t('Other lists', '其他职位表') : r.key }}
            </td>
            <td>{{ number(r.total) }}</td>
            <td>{{ number(r.open) }}</td>
            <td>{{ number(r.male) }}</td>
            <td>{{ number(r.female) }}</td>
            <td>{{ r.gap.toFixed(2) }}</td>
          </tr>
        </tbody>
      </table>
    </div>
  </details>
  <details class="workplace" v-if="report.sites">
    <summary>
      {{ t('Reported workplaces', '职位表工作地点') }} ·
      {{ report.sites.length }}
    </summary>
    <p>
      {{
        t(
          'Workplace labels follow the original file and can represent different geographic levels. The indices use all labels even when the list is filtered.',
          '按原表工作地点名称汇总，可能混合市、县等不同层级。搜索只筛选列表，指标仍按全部地点计算。',
        )
      }}
    </p>
    <p>
      {{ label }} · {{ t('Weighted Gini', '加权基尼') }}
      <b>{{ siteStats.gini?.toFixed(3) ?? '—' }}</b> ·
      {{ t('Dissimilarity', '差异指数') }}
      <b>{{ siteStats.d == null ? '—' : pct(siteStats.d, 1) }}</b>
    </p>
    <div class="row controls">
      <input
        v-model="search"
        type="search"
        :placeholder="t('Search reported workplaces', '检索工作地点')"
        :aria-label="t('Workplace', '工作地点')"
      /><button
        class="btn"
        @click="
          download(siteCsv([region], year), region + '-' + year + '-workplaces')
        "
      >
        <Download :size="15" /> CSV
      </button>
    </div>
    <div class="scroll">
      <table>
        <thead>
          <tr>
            <th>{{ t('Reported workplace', '表内工作地点') }}</th>
            <th>{{ t('Planned', '计划') }}</th>
            <th>{{ label }}</th>
            <th>{{ t('Share', '占比') }}</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="r in siteRows" :key="r[0]">
            <td>{{ r[0] }}</td>
            <td>{{ number(r[2]) }}</td>
            <td>{{ number(r[field]) }}</td>
            <td>{{ pct(r[field], r[3]) }}</td>
          </tr>
        </tbody>
      </table>
      <p v-if="!siteRows.length">
        {{ t('No matching workplace', '没有匹配的工作地点') }}
      </p>
    </div>
  </details>
</template>
<style scoped>
.split {
  display: flex;
  height: 12px;
  border-radius: 6px;
  overflow: hidden;
  gap: 2px;
  margin: 12px 0;
}
.split i:first-child,
.legend-sex span:first-child::before {
  background: var(--green);
}
.split i:nth-child(2),
.legend-sex span:nth-child(2)::before {
  background: var(--blue);
}
.split i:nth-child(3),
.legend-sex span:nth-child(3)::before {
  background: var(--orange);
}
.legend-sex {
  display: flex;
  gap: 8px 20px;
  flex-wrap: wrap;
  font-size: 14px;
  margin-bottom: 12px;
}
.legend-sex span::before {
  content: '';
  display: inline-block;
  height: 9px;
  width: 9px;
  margin-right: 6px;
  border-radius: 50%;
}
.workplace .scroll {
  max-height: 420px;
}
.workplace input {
  max-width: 100%;
}
</style>
