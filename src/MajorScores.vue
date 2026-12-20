<script setup>
import { ref, computed, watch } from 'vue'
import { Download } from 'lucide-vue-next'
import { t } from './i18n'
import { number, download } from './analysis.js'
import {
  offerList,
  majorRows,
  majorSchools,
  majorYears,
  majorCsv,
} from './majorScores.js'
const query = ref(''),
  school = ref(''),
  year = ref(''),
  decisions = ref(false),
  sort = ref('n'),
  minimum = ref(5),
  active = ref(null),
  page = ref(0)
const pageSize = 20
const sum = (rows) => rows.reduce((a, r) => a + r.n, 0)
const count = sum(majorRows)
const reports = new Set(majorRows.map((x) => x.url)).size
const outcomes = majorRows.filter((x) => x.decisions).length
const filtered = computed(() =>
  majorRows
    .filter(
      (r) =>
        (!year.value || year.value === r.year) &&
        (!school.value || school.value === r.school) &&
        (!decisions.value || r.decisions) &&
        r.n >= minimum.value &&
        [r.unit, r.code, r.major, r.school, r.title]
          .join(' ')
          .toLowerCase()
          .includes(query.value.toLowerCase().trim()),
    )
    .sort(
      (a, b) =>
        (b[sort.value] ?? -Infinity) - (a[sort.value] ?? -Infinity) ||
        b.year - a.year ||
        b.n - a.n,
    ),
)
const pages = computed(() => Math.ceil(filtered.value.length / pageSize))
const visible = computed(() =>
  filtered.value.slice(page.value * pageSize, (page.value + 1) * pageSize),
)
const selected = computed(() => active.value ?? visible.value[0])
const detail = ref()
watch(filtered, () => {
  page.value = 0
  active.value = null
})
watch(page, () => (active.value = null))
function choose(r) {
  active.value = r
  detail.value.scrollIntoView({ block: 'nearest' })
}
function clear() {
  year.value = ''
  school.value = ''
  query.value = ''
  minimum.value = 5
  decisions.value = false
  sort.value = 'n'
}
const f = (x) => (x == null ? '—' : x.toFixed(3))
</script>
<template>
  <section class="panel full scoreStudy">
    <div class="line">
      <h2>
        {{ t('Written and retest scores by programme', '初试与复试 · 分专业') }}
      </h2>
      <button
        class="btn"
        :disabled="!filtered.length"
        @click="download(majorCsv(filtered), 'graduate-major-scores')"
      >
        <Download :size="15" />{{ t('Filtered CSV', '筛选结果 CSV') }}
      </button>
    </div>
    <p class="intro">
      {{
        t(
          majorSchools.length +
            ' universities · ' +
            reports +
            ' disclosures · ' +
            number(majorRows.length) +
            ' programme groups · ' +
            number(count) +
            ' pairs',
          majorSchools.length +
            ' 所院校 · ' +
            reports +
            ' 份公示 · ' +
            number(majorRows.length) +
            ' 个专业组 · ' +
            number(count) +
            ' 对成绩',
        )
      }}
    </p>
    <div class="filters">
      <label
        >{{ t('School', '院校')
        }}<select v-model="school">
          <option value="">{{ t('All universities', '全部院校') }}</option>
          <option v-for="s in majorSchools" :key="s">{{ s }}</option>
        </select></label
      >
      <label
        >{{ t('Year', '年份')
        }}<select v-model="year">
          <option value="">{{ t('All years', '全部年份') }}</option>
          <option v-for="y in majorYears" :key="y" :value="y">{{ y }}</option>
        </select></label
      >
      <label
        >{{ t('Search', '检索')
        }}<input
          v-model="query"
          type="search"
          :placeholder="t('Major, code or department', '专业名称、代码或院系')"
      /></label>
      <label
        >{{ t('Min. pairs', '最少配对数')
        }}<select v-model="minimum">
          <option v-for="n in [5, 10, 20, 50, 100]" :key="n" :value="n">
            {{ n }}
          </option>
        </select></label
      >
      <label
        >{{ t('Order by', '排序')
        }}<select v-model="sort">
          <option value="n">{{ t('Pairs', '配对数') }}</option>
          <option value="year">{{ t('Latest', '最新年份') }}</option>
          <option value="shift">{{ t('Rank change', '位次变化') }}</option>
          <option value="rho">{{ t('Rank correlation', '秩相关') }}</option>
          <option value="decisions">
            {{ t('Known decisions', '明确结果数') }}
          </option>
        </select></label
      >
    </div>
    <div class="line filterLine">
      <label
        ><input type="checkbox" v-model="decisions" />
        {{ t('Admission comparisons only', '仅看可比较录取结果的专业组') }} ({{
          outcomes
        }})</label
      ><button @click="clear">{{ t('Reset', '重置筛选') }}</button>
    </div>
    <template v-if="selected">
      <div class="detail" ref="detail">
        <div class="line">
          <h3>
            {{ selected.school }} · {{ selected.year }} · {{ selected.major }}
            <small>{{ selected.code }}</small>
          </h3>
          <span>{{ selected.unit }}</span>
        </div>
        <div class="figures">
          <span
            >{{ t('Paired scores', '配对成绩')
            }}<b>{{ number(selected.n) }}</b></span
          >
          <span
            >{{ t('Written mean', '初试均分')
            }}<b>{{ selected.written.toFixed(2) }}</b></span
          >
          <span
            >{{ t('Retest mean', '复试均分')
            }}<b>{{ selected.retest.toFixed(2) }}</b></span
          >
          <span
            >{{ t('Rank correlation', '秩相关') }} ρ<b>{{
              f(selected.rho)
            }}</b></span
          >
          <span
            >{{ t('Mean absolute rank change', '平均绝对位次变化')
            }}<b
              >{{ selected.shift.toFixed(1) }} {{ t('pp', '百分点') }}</b
            ></span
          >
        </div>
        <p v-if="selected.decisions">
          {{ t('Recorded positive decisions', '明确录取或拟录取') }}
          {{ number(selected.yes) }} / {{ number(selected.decisions) }} ·
          {{
            t(
              'Correlation with decision on the same pairs',
              '同一批考生的成绩与录取结果相关系数',
            )
          }}
          · {{ t('Written', '初试') }} {{ f(selected.rWritten) }} ·
          {{ t('Retest', '复试') }} {{ f(selected.rRetest) }}
        </p>
        <p v-else>
          {{
            offerList(selected)
              ? t(
                  'Proposed admission list. The score comparison describes listed candidates only.',
                  '拟录取名单，仅描述公示名单内的成绩。',
                )
              : t(
                  'No comparison of admission outcomes is available for this group.',
                  '该组没有足够的明确录取与未录取结果可供比较。',
                )
          }}
        </p>
        <p>
          {{ t('Original score fields', '原表字段') }} ·
          {{ selected.firstLabel }} / {{ selected.secondLabel }} ·
          {{
            t(
              'Scales differ. Compare ranks within a group.',
              '各表分制不同，请在组内比较位次。',
            )
          }}
        </p>
        <a :href="selected.url" target="_blank" rel="noreferrer"
          >{{ t('Source', '来源') }} · {{ selected.title }} ↗</a
        >
      </div>
      <div class="line sample">
        <span aria-live="polite"
          >{{ number(filtered.length) }} {{ t('groups', '组') }} ·
          {{ number(sum(filtered)) }} {{ t('paired records', '对成绩') }}</span
        >
        <span>{{
          t(
            'Select a programme to inspect the report.',
            '点击专业查看原表及统计。',
          )
        }}</span>
      </div>
      <div class="scroll">
        <table>
          <thead>
            <tr>
              <th>{{ t('School / year', '院校 / 年份') }}</th>
              <th>{{ t('Programme / unit', '专业 / 院系') }}</th>
              <th>{{ t('Pairs', '配对数') }}</th>
              <th>ρ</th>
              <th>{{ t('Rank change (pp)', '位次变化（百分点）') }}</th>
              <th>{{ t('Source', '来源') }}</th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="r in visible"
              :key="r.url + r.unit + r.code + r.major"
              :class="{ selected: selected === r }"
            >
              <td>
                {{ r.school }}
                <small
                  >{{ r.year }} ·
                  {{
                    r.decisions
                      ? t('Decisions', '可比结果')
                      : offerList(r)
                        ? t('Offer list', '拟录取表')
                        : t('Scores only', '仅成绩')
                  }}</small
                >
              </td>
              <td>
                <button :aria-pressed="selected === r" @click="choose(r)">
                  {{ r.major }} <small>{{ r.code }} {{ r.unit }}</small>
                </button>
              </td>
              <td>{{ number(r.n) }}</td>
              <td>{{ f(r.rho) }}</td>
              <td>
                <div class="movement">
                  <span><i :style="{ width: r.shift + '%' }"></i></span
                  >{{ r.shift.toFixed(1) }}
                </div>
              </td>
              <td>
                <a
                  :title="r.title"
                  :href="r.url"
                  target="_blank"
                  rel="noreferrer"
                  >{{ t('Report', '公示') }} ↗</a
                >
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      <div class="paging">
        <button :disabled="!page" @click="page--">
          ← {{ t('Previous', '上页') }}</button
        ><span>{{ page + 1 }} / {{ pages }}</span
        ><button :disabled="page + 1 >= pages" @click="page++">
          {{ t('Next', '下页') }} →
        </button>
      </div>
    </template>
    <p v-else class="detail">
      {{
        t(
          'No group matches these filters. Try another year or reset.',
          '没有符合条件的专业组，可更换年份或重置筛选。',
        )
      }}
    </p>
    <details>
      <summary>
        {{
          t(
            'How to read score and outcome comparisons',
            '如何解读初复试与录取结果',
          )
        }}
      </summary>
      <p>
        {{
          t(
            'A group is one report, department where identified and programme. Different rounds may include the same people. Rows need two positive scores, a named programme and at least five pairs per group. Unreadable or split lines are omitted.',
            '每组对应一份公示、一个专业及可识别的院系。不同轮次可能出现同一考生。仅纳入专业可辨、两项成绩均为正且组内至少有五对成绩的记录，无法确认的跨行记录不计。',
          )
        }}
      </p>
      <p>
        {{
          t(
            'Spearman’s ρ compares the two sets of ranks. We average tied ranks, map the lowest and highest positions to 0 and 100, and average the absolute differences. The bar spans 0–100 percentage points. Small groups are sensitive to individual observations.',
            'ρ 为初复试分数的斯皮尔曼秩相关。并列者取平均名次，按组内最低至最高名次换算至 0–100，再取变化幅度的绝对值均值。条形长度对应 0–100 个百分点。小样本结果波动较大。',
          )
        }}
      </p>
      <p>
        {{
          t(
            'For each outcome comparison, at least five explicit positive and five explicit negative decisions are required. Both correlations use exactly those candidates. Missing and waitlisted results are excluded. These associations cannot establish bias.',
            '仅当明确录取或拟录取与明确未录取各至少五人时，才展示两项成绩与录取标记的点二列相关。两项使用同一组考生，排除空白和候补。这些相关性不能证明存在偏见。',
          )
        }}
      </p>
    </details>
    <a class="related" href="#/graduate?view=programmes"
      >{{ t('Applications and intake by programme', '分专业报考与录取') }} →</a
    >
  </section>
</template>
<style scoped>
.scoreStudy {
  font-variant-numeric: tabular-nums;
}
.line,
.paging,
.filterLine label,
.movement {
  display: flex;
  align-items: center;
  gap: 10px;
}
.line {
  justify-content: space-between;
  flex-wrap: wrap;
}
.intro {
  margin-top: 5px;
}
.filters,
.figures {
  display: grid;
  grid-template-columns: 1.3fr 0.8fr 1.6fr 0.75fr 1fr;
  gap: 14px;
}
.filters {
  margin-top: 20px;
}
.filters label,
.figures span,
.sample,
small {
  font-size: 13px;
  color: var(--muted);
  min-width: 0;
}
.filters select,
.filters input {
  display: block;
  width: 100%;
  height: 41px;
  margin-top: 5px;
  padding: 6px 9px;
  color: var(--text);
  background: var(--paper);
  border: 1px solid var(--line);
}
.filterLine,
.sample {
  margin: 14px 0;
  font-size: 14px;
}
.filterLine button,
a,
.paging button {
  color: var(--green);
  font-weight: 600;
}
.detail {
  padding: 18px 20px;
  background: var(--soft);
  border-left: 3px solid var(--green);
  font-size: 14px;
  overflow-wrap: anywhere;
}
.detail h3 {
  margin: 0;
  font-size: 18px;
}
.detail a {
  display: inline-block;
  margin-top: 7px;
}
.figures {
  grid-template-columns: repeat(4, 1fr) 1.35fr;
  margin: 15px 0;
  padding: 12px 0;
  border-block: 1px solid var(--line);
}
.figures b {
  display: block;
  color: var(--text);
  font-size: 22px;
  font-weight: 550;
}
table {
  width: 100%;
  min-width: 780px;
}
td,
th {
  text-align: right;
  white-space: nowrap;
}
td:nth-child(-n + 2),
th:nth-child(-n + 2) {
  text-align: left;
  white-space: normal;
}
td button {
  display: block;
  text-align: left;
  font-weight: 600;
  color: var(--green);
  white-space: normal;
}
td small {
  display: block;
  font-weight: 400;
}
.selected {
  background: var(--soft);
}
.movement {
  justify-content: flex-end;
}
.movement span {
  width: 95px;
  background: var(--line);
  height: 7px;
}
.movement i {
  height: 100%;
  display: block;
  background: var(--green);
}
.paging {
  justify-content: center;
  padding: 14px;
  font-size: 14px;
}
button:disabled {
  opacity: 0.46;
  cursor: default;
}
summary {
  cursor: pointer;
  font-size: 14px;
  font-weight: 600;
  color: var(--green);
}
details p {
  margin-top: 6px;
}
@media (max-width: 860px) {
  .filters,
  .figures {
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 10px;
  }
  .filters label:nth-child(3) {
    grid-column: span 2;
  }
  .figures b {
    font-size: 18px;
  }
  .detail {
    padding: 13px;
  }
  .scoreStudy h2 {
    font-size: 20px;
  }
}
</style>
