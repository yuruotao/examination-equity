<script setup>
import { computed, ref, watch } from 'vue'
import { Download, ArrowLeft } from 'lucide-vue-next'
import review from 'virtual:exam-review'
import { t, zh } from './i18n'
import { number, download, names } from './analysis'
import { directoryStats } from './catalogue'
const year = ref('2024'),
  mode = ref(2),
  fixed = ref(false),
  field = ref(''),
  tier = ref(''),
  region = ref(''),
  query = ref(''),
  id = ref(''),
  limit = ref(31),
  byRegion = ref(true)
const params = computed(() => ({
  year: year.value,
  mode: mode.value,
  fixed: fixed.value,
  field: field.value,
  tier: tier.value,
  region: region.value,
}))
const result = computed(() => directoryStats(review.years, params.value))
const stats = computed(() =>
  byRegion.value ? result.value.regions : result.value.schools,
)
const labels = computed(() => [
  null,
  t('Full-time', '全日制'),
  t('Part-time', '非全日制'),
  t('Both modes', '两种均开设'),
])
const fields = computed(() =>
  Object.entries(review.fields)
    .filter(([k]) => /^\d\d$/.test(k))
    .sort(),
)
const pct = (v) => (v == null ? '—' : (100 * v).toFixed(2) + '%')
const rows = computed(() =>
  stats.value.ranked.filter(
    (r) => byRegion.value || (r.id + r.name).includes(query.value.trim()),
  ),
)
const selected = computed(() => rows.value.find((r) => r.id === id.value))
const provinceName = (p) => (zh.value ? p : names[p])
const programmes = computed(() => selected.value?.rows || [])
watch(
  [year, mode, fixed, field, tier, region, query, byRegion],
  () => {
    id.value = ''
    limit.value = 31
  },
  { flush: 'sync' },
)
function choose(s) {
  if (byRegion.value) {
    byRegion.value = false
    region.value = s.id
    query.value = ''
  } else id.value = s.id
}
function clearSearch() {
  region.value = ''
  query.value = ''
}
function reset() {
  byRegion.value = true
  region.value = ''
  query.value = ''
}
function save() {
  const common = [
    year.value,
    field.value || 'all',
    tier.value || 'all',
    fixed.value,
    mode.value,
  ]
  download(
    [
      [
        'year',
        'field',
        'tier',
        'fixed_institutions',
        'mode',
        'level',
        'province',
        'school_code',
        'school',
        'rank',
        'codes',
        'matching_codes',
        'share',
        'weighted_gini',
        'D',
      ],
      ...rows.value.map((s) => [
        ...common,
        byRegion.value ? 'province' : 'institution',
        s.p || s.id,
        byRegion.value ? '' : s.id,
        byRegion.value ? '' : s.name,
        s.rank,
        s.base,
        s.count,
        s.share,
        stats.value.gini,
        stats.value.d,
      ]),
    ],
    'catalogue-' + year.value,
  )
}
const which = ref('')
watch(id, () => (which.value = ''), { flush: 'sync' })
const visible = computed(() =>
  programmes.value.filter((r) => (r[0] + r[1]).includes(which.value.trim())),
)
</script>
<template>
  <section id="catalogue" class="panel full research">
    <div class="row controls">
      <h2>
        {{ t('Master’s programmes by study mode', '硕士统考专业与学习方式') }}
      </h2>
      <button class="btn" @click="save" v-if="!selected">
        <Download :size="15" />CSV
      </button>
    </div>
    <p>
      {{
        t(
          'Private review · Count each programme code once per institution. An offer of part-time study can matter to people who cannot leave work. This measures the range of choices in the catalogue, without estimating admission chances.',
          '本地核查 · 每个招生单位的同一专业代码只计一次。对无法脱产的考生，非全日制提供了另一种选择。这里比较目录中的选择范围，不能推算录取概率。',
        )
      }}
    </p>
    <div class="fields">
      <label
        >{{ t('Year', '年度')
        }}<select v-model="year">
          <option>2024</option>
          <option>2023</option>
        </select></label
      >
      <label
        >{{ t('Institutions', '院校范围')
        }}<select v-model="tier">
          <option value="">
            {{ t('All recruiting units', '全部招生单位') }}
          </option>
          <option value="985">985</option>
          <option value="211">{{ t('211 incl. 985', '211 含 985') }}</option>
          <option value="only211">
            {{ t('211 excl. 985', '211 不含 985') }}
          </option>
        </select></label
      >
      <label
        >{{ t('Field', '学科门类')
        }}<select v-model="field">
          <option value="">{{ t('All fields', '全部门类') }}</option>
          <option v-for="[k, n] in fields" :key="k" :value="k">
            {{ k }} · {{ n }}
          </option>
        </select></label
      >
      <label
        >{{ t('Mode offered', '开设方式')
        }}<select v-model="mode">
          <option v-for="k in [2, 1, 3]" :value="k" :key="k">
            {{ labels[k] }}
          </option>
        </select></label
      >
      <label
        >{{ t('Sample', '样本')
        }}<select v-model="fixed">
          <option :value="false">{{ t('Each year', '当年收录') }}</option>
          <option :value="true">
            {{ t('Matched institutions', '两年同校') }}
          </option>
        </select></label
      >
    </div>
    <div v-if="!selected">
      <div class="fields">
        <label
          >{{ t('Compare', '比较层级')
          }}<select v-model="byRegion" @change="clearSearch">
            <option :value="true">{{ t('Provinces', '省际') }}</option>
            <option :value="false">{{ t('Institutions', '招生单位') }}</option>
          </select></label
        >
        <template v-if="!byRegion">
          <label
            >{{ t('Location', '所在地')
            }}<select v-model="region">
              <option value="">{{ t('All regions', '全国') }}</option>
              <option v-for="(n, k) in names" :key="k" :value="k">
                {{ provinceName(k) }}
              </option>
            </select></label
          >
          <label class="grow"
            >{{ t('Search ranking', '查找院校')
            }}<input
              class="search"
              type="search"
              v-model="query"
              :placeholder="t('Chinese name or code', '校名或代码')"
          /></label>
        </template>
      </div>
      <div class="measures" v-if="stats.total">
        <div>
          <small>{{ t('Recruiting units', '招生单位') }}</small
          ><b>{{ result.schools.matched }}</b
          ><small>{{
            tier
              ? result.roots + t(' roster names', ' 所名单高校')
              : t('Includes institutes', '含科研机构')
          }}</small>
        </div>
        <div>
          <small>{{ labels[mode] }}</small
          ><b>{{ pct(stats.count / stats.total) }}</b
          ><small
            >{{ number(stats.count) }} / {{ number(stats.total) }}
            {{ t('codes', '个专业') }}</small
          >
        </div>
        <div>
          <small>{{ t('Weighted Gini', '加权基尼') }}</small
          ><b>{{ stats.gini?.toFixed(3) ?? '—' }}</b
          ><small
            >{{ stats.matched }}
            {{
              byRegion ? t('regions', '个地区') : t('units', '个单位')
            }}</small
          >
        </div>
        <div>
          <small>{{ t('Dissimilarity D', '差异指数 D') }}</small
          ><b>{{ pct(stats.d) }}</b
          ><small>{{
            byRegion
              ? t('Across regions', '省际差异')
              : t('Across institutions', '单位间差异')
          }}</small>
        </div>
      </div>
      <p>
        {{
          byRegion
            ? t(
                'Choose a region to see its institutions, or switch to Institutions for a nationwide search.',
                '点击地名查看当地招生单位，或切换至招生单位进行全国检索。',
              )
            : t(
                'Choose an institution for its programme list and preliminary plans. Search filters the ranking only.',
                '点击招生单位查看专业和拟招生计划。搜索只筛选排名表。',
              )
        }}
      </p>
      <div class="scroll" v-if="rows.length">
        <table>
          <thead>
            <tr>
              <th>#</th>
              <th>
                {{
                  byRegion
                    ? t('Location', '所在地')
                    : t('Institution', '招生单位')
                }}
              </th>
              <th v-if="byRegion">{{ t('Units', '单位') }}</th>
              <th>{{ t('Codes', '专业数') }}</th>
              <th>{{ labels[mode] }}</th>
              <th>{{ t('Share', '占比') }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="r in rows.slice(0, limit)" :key="r.id">
              <td>{{ r.rank }}</td>
              <td>
                <button @click="choose(r)">
                  {{ byRegion ? provinceName(r.id) : r.name }} ›
                </button>
              </td>
              <td v-if="byRegion">{{ r.n }}</td>
              <td>{{ number(r.base) }}</td>
              <td>{{ number(r.count) }}</td>
              <td>{{ pct(r.share) }}</td>
            </tr>
          </tbody>
        </table>
      </div>
      <p v-else>
        {{ t('No entries match these filters.', '没有匹配的招生单位。') }}
      </p>
      <button class="btn" v-if="rows.length > limit" @click="limit += 80">
        {{ t('Show more', '加载更多') }}
      </button>
    </div>
    <div v-else class="unit">
      <div class="row controls">
        <button class="btn" @click="id = ''">
          <ArrowLeft :size="16" />{{ t('Ranking', '返回排名') }}
        </button>
        <h3>{{ selected.name }} · {{ id }}</h3>
        <button class="btn" @click="reset">
          {{ t('All regions', '返回省际') }}
        </button>
      </div>
      <p>
        {{ labels[mode] }} · {{ selected.count }} / {{ selected.base }} ·
        {{ pct(selected.share) }}
      </p>
      <p class="notice">
        {{
          year === '2023'
            ? t(
                'The 2023 plan column explicitly excludes recommendations.',
                '2023 年拟招生数列明确不含推免。',
              )
            : t(
                'The 2024 plan column does not specify treatment of recommendations.',
                '2024 年拟招生数列未注明是否包含推免。',
              )
        }}
        {{
          t(
            'Expand a number for the underlying units. Blank plans remain unknown. A name match in the recommendations list gives no seat count.',
            '展开可查看院系、方向及计划。缺失计划为未知。推免目录按名称匹配，不能据此确定推免名额。',
          )
        }}
      </p>
      <input
        class="search"
        type="search"
        v-model="which"
        :aria-label="t('Find programme', '检索专业')"
        :placeholder="t('Programme or code', '专业或代码')"
      />
      <div class="scroll">
        <table>
          <thead>
            <tr>
              <th>{{ t('Programme', '专业') }}</th>
              <th>{{ t('Mode', '方式') }}</th>
              <th>{{ t('Recommendation match', '推免同名') }}</th>
              <th>{{ t('Plan entries', '计划条目') }}</th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="[code, title, , mask, link, plans] in visible"
              :key="code"
            >
              <td>{{ code }} · {{ title }}</td>
              <td>{{ labels[mask] }}</td>
              <td>{{ link ? t('Yes', '匹配') : '—' }}</td>
              <td>
                <details v-if="plans.length">
                  <summary>{{ plans.length }} {{ t('entries', '条') }}</summary>
                  <p
                    v-for="([dept, m, direction, n, source], i) in plans"
                    :key="i"
                  >
                    {{ dept }} · {{ labels[m] }} {{ direction }} ·
                    <b>{{
                      n ??
                      t('Withheld · source mismatch', '来源不一致，暂不显示')
                    }}</b>
                    <a
                      v-if="source"
                      :href="source"
                      target="_blank"
                      rel="noreferrer"
                      >{{ t('Check PKU plan', '对照北大原表') }} ↗</a
                    >
                  </p>
                </details>
                <span v-else>—</span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      <p v-if="!visible.length">
        {{ t('No matching programme.', '没有匹配专业。') }}
      </p>
    </div>
    <details>
      <summary>{{ t('Definitions and coverage', '定义及覆盖范围') }}</summary>
      <p>
        {{
          t(
            'The 2023–24 exam and recommendation directories come from a purchased archive. Location is the registered unit’s province. A teaching campus may be elsewhere. The matched sample requires the same institution code, name and province. Fields use the first two programme-code digits. Campus codes stay separate within the historical 985/211 categories. Zero matches remain in the comparison. D compares the distribution of programmes offering the selected mode with that of all listed programmes. Gini weights each share by its programme count.',
            '来源为购入的 2023、2024 年统考和推免目录。按招生单位登记省份统计，授课校区可能位于外省。同校样本要求单位代码、名称和省份两年一致。学科按专业代码前两位划分，985 / 211 采用历史名单，单独招生代码分别统计。符合条件数为零仍纳入。差异指数比较所选方式与全部目录专业的分布，加权基尼按专业数加权。',
          )
        }}
      </p>
      <p>
        {{
          t(
            'Only master’s exam entries are counted. Programme and direction plans are deduplicated within department and mode. Department-wide, discipline-wide and negative figures are excluded. Recommendations require an unambiguous name match. Unmatched names give no evidence about eligibility.',
            '仅计硕士统考。专业或方向计划按院系和学习方式去重，排除院系或一级学科总额及负数。仅标出单位、专业名称唯一匹配的硕士推免项目。未匹配不代表不招推免。',
          )
        }}
      </p>
    </details>
  </section>
</template>
<style scoped>
.unit details {
  margin: 0;
}
.unit td {
  text-align: left;
  vertical-align: top;
}
.unit td p {
  white-space: normal;
  min-width: 185px;
  font-size: 13px;
}
#catalogue input {
  color: var(--text);
  max-width: 100%;
  background: var(--paper);
  font: inherit;
}
</style>
