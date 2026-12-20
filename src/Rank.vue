<script setup>
import { ref, computed, watch, toRef } from 'vue'
import { ArrowRight, ArrowUpDown, Download, Search, X } from 'lucide-vue-next'
import {
  data,
  years,
  genderYears,
  exams,
  names,
  analyze,
  signed,
  number,
  download,
} from './analysis'
import { zh, t, labels } from './i18n'
const props = defineProps({ exam: String, regional: Object })
const exam = ref(props.exam || 'college'),
  year = props.regional ? toRef(props.regional, 'year') : ref(years[0]),
  metric = props.regional ? toRef(props.regional, 'metric') : ref('capacity'),
  reverse = ref(false),
  query = ref(''),
  selected = props.regional ? toRef(props.regional, 'region') : ref('')
const civil = computed(() => exam.value === 'civil'),
  college = computed(() => exam.value === 'college'),
  gender = computed(() => metric.value === 'gender')
const available = computed(() => (gender.value ? genderYears : years))
watch(
  available,
  (ys) => {
    if (!ys.includes(year.value)) year.value = ys[0]
  },
  { flush: 'sync' },
)
const compact = computed(() => !props.exam)
const result = computed(() =>
  analyze(exam.value, year.value, metric.value, reverse.value),
)
const rows = computed(() => result.value.rows)
const display = computed(() =>
  compact.value
    ? rows.value.slice(0, 5)
    : rows.value.filter((r) =>
        (r.key + (names[r.key] || ''))
          .toLowerCase()
          .includes(query.value.toLowerCase().trim()),
      ),
)
const current = computed(
  () => rows.value.find((r) => r.key === selected.value) || rows.value[0],
)
const label = (key) => (zh.value || civil.value ? key : names[key])
const pp = computed(() => t(' pp', ' 个百分点'))
const unit = computed(() => (gender.value || civil.value ? '%' : '×'))
const value = (r) =>
  civil.value
    ? metric.value === 'pressure'
      ? r.pressure.toFixed(1) + '∶1'
      : r.rate.toFixed(1) + '%'
    : signed(r.gap, 2) + (gender.value ? pp.value : '×')
const defaultMetric = () => (civil.value ? 'reserved' : 'capacity')
const title = computed(() =>
  civil.value
    ? metric.value === 'pressure'
      ? t('Attendees per planned hire', '实考人数与计划招录人数之比')
      : t('Positions for recent graduates', '应届毕业生岗位占比')
    : gender.value
      ? t('Female share gap', '女生占比差距')
      : t('Gap from 1×', '与 1 倍之差'),
)
const intro = computed(() => {
  if (civil.value)
    return t(
      'National recruitment cycles ranked by the share of planned hires reserved for recent graduates. A larger share narrows access for other applicants.',
      '按应届生专门招录计划占比对国考年度排序。比例越高，其他考生可选择的岗位范围越小。',
    )
  if (gender.value)
    return college.value
      ? t(
          'Female share of regular undergraduate enrollment minus that of regular high schools.',
          '普通本科在校生女生占比减去普通高中在校生女生占比。',
        )
      : t(
          'Female share of postgraduate enrollment (including PhDs) minus that of regular undergraduates.',
          '在校研究生（含博士）女生占比减去普通本科在校生女生占比。',
        )
  return college.value
    ? t(
        'The region’s share of national undergraduate intake divided by its share of high school graduates. At 1× the shares match. Students can cross provincial borders.',
        '本地高校普通本科招生占全国的份额，除以本地普通高中毕业生占全国的份额。1 倍表示两者相等，跨省入学会影响比值。',
      )
    : t(
        'The region’s share of national master’s intake divided by its share of undergraduate graduates and completers. Institutions recruit across regions and graduation years. Intake includes recommendation-based admissions.',
        '本地硕士招生占全国的份额，除以普通本科毕（结）业生占全国的份额。硕士招生包含跨省、往届及推免生，也包括科研机构招生。',
      )
})
const summary = computed(() =>
  civil.value
    ? t(
        'Highest share reserved for recent graduates',
        '应届毕业生招录计划占比从高到低',
      )
    : t('Closest to proportional intake', '招生与毕业生份额最接近'),
)
const maxBar = computed(() =>
  Math.max(
    ...display.value.map((r) => (civil.value ? r.rate : Math.abs(r.gap))),
  ),
)
const details = computed(() =>
  civil.value
    ? Object.keys(data.plans).map((y) => rows.value.find((r) => r.key === y))
    : available.value
        .slice()
        .reverse()
        .map((y) => ({
          ...analyze(exam.value, y, metric.value).rows.find(
            (r) => r.key === current.value.key,
          ),
          year: y,
        })),
)
const link = computed(
  () =>
    '#/' +
    exam.value +
    '?year=' +
    year.value +
    (college.value ? '&layer=capacity' : ''),
)
function choose(k) {
  exam.value = k
  metric.value = defaultMetric()
  selected.value = ''
  reverse.value = false
}
function csv() {
  const titles = civil.value
    ? [
        'Rank',
        'Cycle',
        'Planned',
        'Recent graduate positions',
        'Attended',
        'Recent %',
        'Attended per hire',
      ]
    : [
        'Rank',
        'Region',
        '地区',
        'Year',
        'Measure',
        gender.value ? 'Female enrollment' : 'Entrants by school location',
        gender.value ? 'Total enrollment' : 'Preceding-stage graduates',
        gender.value ? 'Female share %' : 'Entrant share %',
        gender.value ? 'Prior female share %' : 'Graduate share %',
        ...(gender.value ? [] : ['Concentration multiple']),
        'Difference',
      ]
  download(
    [
      titles,
      ...display.value.map((r) =>
        civil.value
          ? [r.rank, r.key, r.total, r.recent, r.count, r.rate, r.pressure]
          : [
              r.rank,
              names[r.key],
              r.key,
              year.value,
              metric.value,
              r.count,
              r.denominator,
              gender.value ? r.rate : r.entrantShare,
              gender.value ? r.base : r.graduateShare,
              ...(gender.value ? [] : [r.rate]),
              r.gap,
            ],
      ),
    ],
    exam.value + '-' + metric.value + (civil.value ? '' : '-' + year.value),
  )
}
if (props.exam && !props.regional) {
  const params = new URLSearchParams(location.hash.split('?')[1] || '')
  if (years.includes(params.get('year'))) year.value = params.get('year')
  selected.value = params.get('region') || ''
  metric.value = defaultMetric()
}
watch(metric, () => (reverse.value = false))
</script>
<template>
  <section v-if="compact" class="panel ranking" :class="exam">
    <div class="row">
      <h2>{{ t('Indicator rankings', '指标排名') }}</h2>
      <select
        v-if="!civil"
        v-model="year"
        :aria-label="t('Ranking year', '排名年份')"
      >
        <option v-for="y in available" :key="y">{{ y }}</option></select
      ><span v-else class="small"
        >{{ Object.keys(data.plans)[0] }}–{{
          Object.keys(data.plans).at(-1)
        }}</span
      >
    </div>
    <div class="tabs">
      <button
        v-for="k in exams"
        :key="k"
        :class="{ chosen: k === exam }"
        @click="choose(k)"
        :aria-pressed="k === exam"
      >
        {{ labels[k] }}
      </button>
    </div>
    <div class="rankhead">
      <span>{{ summary }}</span><span>{{
        civil ? t('Share', '占比') : t('Gap from 1×', '与 1 倍之差')
      }}</span>
    </div>
    <a
      class="rankrow"
      v-for="r in display"
      :key="r.key"
      :href="link + '&region=' + encodeURIComponent(r.key)"
    >
      <span class="rank">{{ r.rank }}</span><strong>{{ label(r.key) }}</strong
      ><span class="bar"
        ><i
          :style="{
            width:
              Math.max(2, (100 * (civil ? r.rate : Math.abs(r.gap))) / maxBar) +
              '%',
          }"
        ></i></span
      ><b>{{ value(r) }}</b>
    </a>
    <a class="more" :href="link"
      >{{
        civil
          ? t('Compare recruitment cycles', '对比各年度招录')
          : t('View all 31 regions', '查看全部 31 个省区市')
      }}
      <ArrowRight :size="16"
    /></a>
  </section>
  <template v-else>
    <section class="panel focus" :class="exam">
      <div class="row">
        <h2>
          {{
            civil
              ? t('Recruitment plans', '招录计划')
              : t('Regional comparison', '地区对比')
          }}
        </h2>
        <select v-model="selected" :aria-label="t('Select row', '选择数据')">
          <option v-if="!regional" value="">
            {{ t('Top ranked', '排名第一') }}
          </option>
          <option v-for="r in rows" :key="r.key" :value="r.key">
            {{ label(r.key) }}
          </option>
        </select>
      </div>
      <strong class="heroValue"
        >{{ label(current.key) }}
        <span>{{
          civil ? current.rate.toFixed(1) + '%' : current.rate.toFixed(2) + unit
        }}</span></strong
      >
      <p>
        {{
          civil
            ? number(current.recent) +
              t(' of ', ' / ') +
              number(current.total) +
              t(
                ' planned hires were reserved for recent graduates.',
                ' 个计划面向应届毕业生。',
              )
            : intro
        }}
      </p>
      <p v-if="gender" class="caption">
        {{
          t(
            'Separate female undergraduate counts in this series start in 2021.',
            '本序列自 2021 年起可单列普通本科女生人数。',
          )
        }}
      </p>
      <div class="mini" v-for="r in details" :key="r.key + (r.year || '')">
        <span>{{ r.year || r.key }}</span>
        <div class="bar">
          <i
            :style="{
              width:
                (r.rate / Math.max(...details.map((d) => d.rate))) * 100 + '%',
            }"
          ></i>
        </div>
        <b>{{ r.rate.toFixed(2) + unit }}</b>
      </div>
    </section>
    <section class="panel full" :class="exam">
      <div class="row controls">
        <h2>
          {{
            civil
              ? t('Recruitment rankings', '招录年度排名')
              : t('Regional rankings', '地区排名')
          }}
        </h2>
        <select v-model="metric" :aria-label="t('Ranking measure', '排名指标')">
          <template v-if="civil"
            ><option value="reserved">
              {{ t('Recent graduate share', '应届生岗位占比') }}
            </option>
            <option value="pressure">
              {{ t('Competition', '竞争比') }}
            </option></template
          >
          <template v-else
            ><option value="capacity">
              {{ t('Intake concentration', '招生集中度') }}
            </option>
            <option value="gender">
              {{ t('Female share gap', '女生占比差距') }}
            </option></template
          >
        </select>
        <select v-if="!civil" v-model="year" :aria-label="t('Year', '年份')">
          <option v-for="y in available" :key="y">{{ y }}</option>
        </select>
        <button class="btn" @click="csv"><Download :size="15" />CSV</button>
      </div>
      <p>
        {{
          civil && metric === 'pressure'
            ? t(
                'Written exam attendance divided by total planned hires. Fewer attendees per hire rank first.',
                '公共科目笔试实考人数除以计划招录人数，默认按竞争比从小到大排列。',
              )
            : intro
        }}
        {{
          !civil
            ? t(
                'The smallest absolute gap ranks first by default. Students move across regions, so these comparisons cannot estimate admission chances or demonstrate discrimination.',
                '默认按差值的绝对值由小到大排列。学生跨省流动，这些差值无法估计录取概率，也不能证明存在歧视。',
              )
            : t(
                'Published counts are rounded. Eligibility rules vary by year and position.',
                '公开数据经过取整，资格条件因年份和岗位而异。',
              )
        }}
      </p>
      <div class="row">
        <label class="search" v-if="!civil"
          ><Search :size="16" /><input
            v-model="query"
            :placeholder="t('Search regions', '搜索地区')" /><button
            v-if="query"
            @click="query = ''"
            :aria-label="t('Clear', '清空')"
          >
            <X :size="16" /></button
        ></label>
        <button class="sort" @click="reverse = !reverse">
          <ArrowUpDown :size="15" />{{
            reverse
              ? t('Reverse ranking', '反向排名')
              : t('Default ranking', '默认排名')
          }}
        </button>
      </div>
      <div class="scroll">
        <table>
          <thead>
            <tr>
              <th>#</th>
              <th>{{ civil ? t('Cycle', '年度') : t('Region', '地区') }}</th>
              <template v-if="civil"
                ><th>{{ t('Planned hires', '招录计划') }}</th>
                <th>{{ t('Recent graduate places¹', '应届生计划¹') }}</th>
                <th>{{ t('Attendees', '实考人数') }}</th>
                <th>{{ t('Per hire', '竞争比') }}</th>
                <th>{{ t('Reserved share', '应届生占比') }}</th></template
              >
              <template v-else
                ><th>
                  {{
                    gender
                      ? t('Female students', '女生人数')
                      : t('Entrants', '招生人数')
                  }}
                </th>
                <th>
                  {{
                    gender
                      ? t('Enrollment', '在校人数')
                      : t('Graduates', '毕业人数')
                  }}
                </th>
                <th>
                  {{
                    gender
                      ? t('Female share', '女生占比')
                      : t('Intake share', '全国招生份额')
                  }}
                </th>
                <th>
                  {{
                    gender
                      ? t('Prior stage', '上一阶段')
                      : t('Graduate share', '全国毕业生份额')
                  }}
                </th>
                <th v-if="!gender">{{ t('Concentration', '集中度') }}</th>
                <th>{{ title }}</th></template
              >
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="r in display"
              :key="r.key"
              @click="selected = r.key"
              :class="{ active: r.key === current.key }"
            >
              <td>{{ r.rank }}</td>
              <td>
                <button @click="selected = r.key">{{ label(r.key) }}</button>
              </td>
              <template v-if="civil"
                ><td>{{ number(r.total) }}</td>
                <td>{{ number(r.recent) }}</td>
                <td>{{ number(r.count) }}</td>
                <td>{{ r.pressure.toFixed(1) }}∶1</td>
                <td>{{ r.rate.toFixed(1) }}%</td></template
              >
              <template v-else
                ><td>{{ number(r.count) }}</td>
                <td>{{ number(r.denominator) }}</td>
                <td>{{ (gender ? r.rate : r.entrantShare).toFixed(2) }}%</td>
                <td>{{ (gender ? r.base : r.graduateShare).toFixed(2) }}%</td>
                <td v-if="!gender">{{ r.rate.toFixed(2) }}×</td>
                <td>{{ value(r) }}</td></template
              >
            </tr>
          </tbody>
        </table>
      </div>
      <p v-if="!display.length" role="status">
        {{
          t(
            'No match. Try another region or clear the search.',
            '没有匹配的地区，请更改或清除搜索。',
          )
        }}
      </p>
      <p class="caption">
        {{
          civil
            ? t(
                '¹ Planned positions, before final hiring. Select a cycle to update the chart above.',
                '¹ 此处为计划人数。选择年度可更新上方图表。',
              )
            : t(
                'Select a region to update the chart above. Ranks use unrounded figures.',
                '选择地区可更新上方图表。排名使用未取整数据。',
              )
        }}
      </p>
    </section>
  </template>
</template>
