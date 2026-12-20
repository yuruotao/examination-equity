<script setup>
import { ref, computed } from 'vue'
import { Download } from 'lucide-vue-next'
import {
  fieldNames,
  fields,
  disciplineStats,
  disciplineCsv,
} from './disciplines'
import { t, zh } from './i18n'
import { rank, number, signed, download } from './analysis'
const years = Object.keys(fields)
const year = ref(years.at(-1)),
  kind = ref('masters'),
  sector = ref('all')
const sectors = computed(() => ({
  all: t('All institutions', '所有培养机构'),
  universities: t('Universities', '高校'),
  institutes: t('Research institutes', '科研机构'),
}))
const series = computed(() =>
  years.map((y) => disciplineStats(y, kind.value, sector.value)),
)
const result = computed(() => series.value.find((d) => d.year === year.value))
const rows = computed(() => rank(result.value.rows, (r) => -r.ratio))
const percent = (x) => (x * 100).toFixed(2) + '%'
const previous = computed(() =>
  kind.value === 'masters'
    ? t('Bachelor’s completions', '本科毕业')
    : t('Master’s completions', '硕士毕业'),
)
const metric = ref('d')
const peak = computed(() =>
  Math.max(...series.value.map((s) => Math.abs(s[metric.value]))),
)
</script>
<template>
  <section id="fields" class="panel full research">
    <div class="row controls">
      <h2>
        {{ t('Graduate training by discipline', '分学科培养规模与代表性') }}
      </h2>
      <button
        class="btn"
        @click="download(disciplineCsv(), 'graduate-disciplines')"
      >
        <Download :size="15" />2013–2022 CSV
      </button>
    </div>
    <p>
      {{
        t(
          'National discipline tables compare entrants with same-year completions at the preceding level across all institutions. Select a sector to change the entrant counts only.',
          '全国分学科表以全体院校同年上一阶段毕业人数为参照。切换培养机构只改变招生人数的口径。',
        )
      }}
    </p>
    <div class="fields">
      <label
        >{{ t('Degree', '学位层次')
        }}<select v-model="kind">
          <option value="masters">
            {{ t('Master’s entrants', '硕士招生') }}
          </option>
          <option value="doctoral">
            {{ t('Doctoral entrants', '博士招生') }}
          </option>
        </select></label
      >
      <label
        >{{ t('Sector', '培养机构')
        }}<select v-model="sector">
          <option v-for="(name, k) in sectors" :value="k" :key="k">
            {{ name }}
          </option>
        </select></label
      >
      <label
        >{{ t('Year', '年份')
        }}<select v-model="year">
          <option v-for="y in years" :key="y">{{ y }}</option>
        </select></label
      >
    </div>
    <div class="measures">
      <div>
        <small>{{ t('Matched entrants', '可比学科招生') }}</small
        ><b>{{ number(result.seats) }}</b>
      </div>
      <div>
        <small>{{ t('Weighted Gini', '加权基尼') }}</small
        ><b>{{ result.gini.toFixed(3) }}</b>
      </div>
      <div>
        <small>{{ t('Dissimilarity D', '差异指数 D') }}</small
        ><b>{{ percent(result.d) }}</b>
      </div>
      <div>
        <small>{{ t('Female share gap', '女性占比差') }}</small
        ><b>{{ signed(result.delta, 2) }} {{ t('pp', '个百分点') }}</b>
      </div>
    </div>
    <p>
      {{ t('Female share of all entrants', '全部招生中的女性占比') }}
      <b>{{ percent(result.women) }}</b> · {{ previous }}
      {{ t('female share', '女性占比') }}
      <b>{{ percent(result.previous) }}</b> ·
      {{ t('Professional degree share of entrants', '专业学位招生占比') }}
      <b>{{ percent(result.professional) }}</b>
    </p>
    <div class="by-year">
      <select v-model="metric" :aria-label="t('Annual series', '年度序列')">
        <option value="d">{{ t('Dissimilarity', '差异指数') }}</option>
        <option value="gini">{{ t('Weighted Gini', '加权基尼') }}</option>
        <option value="women">{{ t('Female share', '招生女性占比') }}</option>
        <option value="professional">
          {{ t('Professional degree share', '专业学位招生占比') }}
        </option>
      </select>
      <div>
        <button
          v-for="s in series"
          :key="s.year"
          :aria-pressed="s.year === year"
          @click="year = s.year"
        >
          <span>{{
            metric === 'gini' ? s.gini.toFixed(3) : percent(s[metric])
          }}</span
          ><i :style="{ height: (55 * s[metric]) / peak + 'px' }"></i
          >{{ s.year }}
        </button>
      </div>
    </div>
    <div class="scroll">
      <table>
        <thead>
          <tr>
            <th>#</th>
            <th>{{ t('Field', '学科') }}</th>
            <th>{{ t('Entrants', '招生') }}</th>
            <th>{{ previous }}</th>
            <th>{{ t('Per 100', '每百人') }}</th>
            <th>{{ t('Index', '指数') }}</th>
            <th>{{ t('Contribution to D', '差异贡献') }}</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="r in rows" :key="r.key">
            <td>{{ r.rank }}</td>
            <td>{{ zh ? r.key : fieldNames[r.key] }}</td>
            <td>{{ number(r.count) }}</td>
            <td>{{ number(r.base) }}</td>
            <td>{{ (r.rate / 100).toFixed(2) }}</td>
            <td>{{ r.ratio.toFixed(2) }}×</td>
            <td>{{ percent(r.contribution) }}</td>
          </tr>
        </tbody>
      </table>
    </div>
    <p class="definition">
      {{ rows.length }} {{ t('matched disciplines', '个可比学科') }} ·
      {{ number(result.omitted) }}
      {{
        t(
          'entrants outside the comparison. The gender gap uses all fields, measured in percentage points. Students may switch disciplines, and these cohorts are not linked.',
          '名招生未纳入学科比较。女性占比差按全部学科计算，单位为百分点。学生可跨学科报考，各阶段数据未按个人关联。',
        )
      }}
    </p>
    <div class="links">
      <a
        v-for="(u, i) in fields[year].urls"
        :key="u"
        :href="u"
        target="_blank"
        rel="noreferrer"
        >{{ [...Object.values(sectors), t('Undergraduate', '本科')][i] }} ↗</a
      >
    </div>
  </section>
</template>
