<script setup>
import { ref, computed, watch } from 'vue'
import { Download, ArrowLeft } from 'lucide-vue-next'
import { planned, pkuCsv, planYears, directoryUrl } from './pku.js'
import { number, download } from './analysis.js'
import { t } from './i18n.js'
const year = ref('2024'),
  mode = ref('all'),
  fixed = ref(false),
  department = ref('')
const departments = computed(() => planned(year.value, mode.value, fixed.value))
const selection = computed(() =>
  departments.value.rows.find((s) => s.id === department.value),
)
const stats = computed(() =>
  selection.value
    ? planned(year.value, mode.value, fixed.value, department.value)
    : departments.value,
)
const pct = (v) => (v == null ? '—' : (100 * v).toFixed(2) + '%')
watch([year, mode, fixed], () => (department.value = ''))
const trend = computed(() =>
  planYears.map((y) => [y, planned(y, mode.value, fixed.value)]),
)
</script>
<template>
  <section class="panel full research" id="pku">
    <div class="row controls">
      <h2>
        {{
          t(
            'Planned recommendation places at Peking University',
            '北京大学校本部拟接收推免名额',
          )
        }}
      </h2>
      <button
        class="btn"
        @click="download(pkuCsv([year]), 'pku-plans-' + year)"
      >
        <Download :size="15" />{{ t('Source rows', '原表数据') }} CSV
      </button>
    </div>
    <p>
      {{
        t(
          'The university lists places it expects to fill by recommendation. Each row compares this part of the plan with all planned places. The final split depends on actual recommendations and later changes.',
          '学校在招生目录中列出拟接收的推免名额。将其与同一范围的招生计划对比。实际统考名额还取决于最终接收推免人数及后续调整。',
        )
      }}
    </p>
    <div class="fields">
      <label
        >{{ t('Year', '年份')
        }}<select v-model="year">
          <option v-for="y in planYears" :key="y">{{ y }}</option>
        </select></label
      >
      <label
        >{{ t('Study mode', '学习方式')
        }}<select v-model="mode">
          <option value="all">{{ t('Both modes', '全部') }}</option>
          <option value="full">{{ t('Full-time', '全日制') }}</option>
          <option value="part">{{ t('Part-time', '非全日制') }}</option>
        </select></label
      >
      <label
        >{{ t('Departments', '院系范围')
        }}<select v-model="fixed">
          <option :value="false">
            {{ t('Listed for that year', '当年已收录') }}
          </option>
          <option :value="true">
            {{ t('Same code and name in all years', '历年代码和名称均一致') }}
          </option>
        </select></label
      >
    </div>
    <div v-if="selection" class="row controls">
      <button class="btn" @click="department = ''">
        <ArrowLeft :size="16" />{{ t('Departments', '返回院系') }}
      </button>
      <h3>{{ selection.name }}</h3>
    </div>
    <div class="measures" v-if="stats.total">
      <div>
        <small>{{ t('Planned places', '计划人数') }}</small
        ><b>{{ number(stats.total) }}</b
        ><small
          >{{ stats.matched }}
          {{
            selection ? t('programmes', '个专业') : t('departments', '个院系')
          }}</small
        >
      </div>
      <div>
        <small>{{ t('By recommendation', '拟推免占比') }}</small
        ><b>{{ pct(stats.count / stats.total) }}</b
        ><small>{{ number(stats.count) }} / {{ number(stats.total) }}</small>
      </div>
      <div>
        <small>{{ t('Weighted Gini', '加权基尼') }}</small
        ><b>{{ stats.gini?.toFixed(3) ?? '—' }}</b
        ><small>{{ t('Weighted by places', '按计划人数加权') }}</small>
      </div>
      <div>
        <small>{{ t('Dissimilarity D', '差异指数 D') }}</small
        ><b>{{ pct(stats.d) }}</b
        ><small>{{
          selection
            ? t('Across programmes', '专业之间')
            : t('Across departments', '院系之间')
        }}</small>
      </div>
    </div>
    <p v-else>
      {{ t('No positive plans for this selection.', '所选范围暂无正数计划。') }}
    </p>
    <p v-if="year === '2024' && !fixed" class="notice">
      {{
        t(
          'One 2024 link was unavailable. The College of Future Technology is excluded.',
          '2024 年未来技术学院的目录链接失效，未纳入该年统计。',
        )
      }}
    </p>
    <p v-if="!selection">
      {{
        t(
          'Select a department to compare its programmes.',
          '点击院系可比较各专业。',
        )
      }}
      <a :href="directoryUrl(year)" target="_blank" rel="noreferrer"
        >{{ t('University directory', '北大原始目录') }} ↗</a
      >
    </p>
    <div class="scroll" v-if="stats.total">
      <table>
        <thead>
          <tr>
            <th>#</th>
            <th>
              {{ selection ? t('Code', '专业代码') : t('Department', '院系') }}
            </th>
            <th>{{ t('Plan', '招生计划') }}</th>
            <th>{{ t('Recommended', '拟推免') }}</th>
            <th>{{ t('Share', '占比') }}</th>
            <th>{{ t('Source', '原表') }}</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="r in stats.rows" :key="r.id">
            <td>{{ r.rank }}</td>
            <td>
              <span v-if="selection">{{ r.name }}</span
              ><button v-else @click="department = r.id">{{ r.name }} ›</button>
            </td>
            <td>{{ number(r.base) }}</td>
            <td>{{ number(r.count) }}</td>
            <td>{{ pct(r.share) }}</td>
            <td>
              <a :href="r.url" target="_blank" rel="noreferrer">PDF ↗</a>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <details v-if="!selection">
      <summary>
        {{ t('Compare years for this selection', '按所选范围比较历年计划') }}
      </summary>
      <div class="scroll">
        <table>
          <thead>
            <tr>
              <th>{{ t('Year', '年份') }}</th>
              <th>{{ t('Depts.', '院系') }}</th>
              <th>{{ t('Plan', '计划') }}</th>
              <th>{{ t('Share', '拟推免占比') }}</th>
              <th>Gini</th>
              <th>D</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="[y, s] in trend" :key="y">
              <td>
                <button @click="year = y">{{ y }}</button>
              </td>
              <td>{{ s.matched }}</td>
              <td>{{ number(s.total) }}</td>
              <td>{{ s.total ? pct(s.count / s.total) : '—' }}</td>
              <td>{{ s.gini?.toFixed(3) ?? '—' }}</td>
              <td>{{ pct(s.d) }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </details>
    <p class="definition">
      {{
        t(
          'Only listed departments of the main university with positive plans for the selected mode enter. D compares the distribution of recommendation places with that of all places. Department rosters and programme codes change over time. Published department totals were checked when present. Later years use the sum of individual programme plans.',
          '仅含校本部已收录且所选方式计划大于零的院系。差异指数比较拟推免和总计划的分布。历年院系范围和专业代码可能调整。原表有院系合计的已核对，无合计的按专业计划汇总。',
        )
      }}
    </p>
  </section>
</template>
