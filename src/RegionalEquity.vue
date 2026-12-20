<script setup>
import { ref, computed, watch } from 'vue'
import { Download, Search, ArrowUpRight } from 'lucide-vue-next'
import { t, zh } from './i18n'
import { number, signed, names, rank, download, sources } from './analysis'
import {
  civil,
  cities,
  provinces,
  cyclesFor,
  geography,
  jobMetrics,
  pgMetrics,
  districtRows,
  jobSource,
  censusSource,
  official,
  nbs,
  equityCsv,
} from './geography'
import ProvinceMap from './ProvinceMap.vue'

const props = defineProps({ exam: String })
const jobs = props.exam === 'civil'
const years = cyclesFor(props.exam)
const year = ref(years[0]),
  level = ref('province'),
  province = ref('山东'),
  city = ref('370100')
const measure = ref(jobs ? 'hires' : 'masterNew'),
  base = ref(jobs ? 'people' : 'bachelorGrads')
const positive = ref(false),
  order = ref('ratio'),
  query = ref('')
const showCountry = ref(true)
const local = computed(() => level.value !== 'province')
const key = computed(() => (local.value ? city.value : province.value))
const title = computed(() =>
  jobs
    ? t('Where are the jobs?', '招录名额分布在哪里？')
    : t(
        'Where is graduate training concentrated?',
        '研究生培养资源集中在哪里？',
      ),
)
const metrics = computed(() => ({
  hires: t('Planned hires', '招录人数'),
  listings: t('Job listings', '职位数'),
  bachelorAllowed: t('Bachelor’s accepted', '学历允许本科'),
  graduateOnly: t('Master’s or doctorate required', '仅硕士或博士可报'),
  noExperience: t('No minimum work at grassroots level', '基层工作年限不限'),
  openPolitics: t('Political affiliation unrestricted', '政治面貌不限'),
  openService: t('No grassroots project requirement', '基层项目经历不限'),
  countyLevel: t('County-level agencies or below', '县区级及以下机构'),
  fourConditions: t(
    'Bachelor’s + three unrestricted fields',
    '本科可报且三项不限',
  ),
  masterNew: t('Master’s entrants', '硕士招生'),
  doctorNew: t('Doctoral entrants', '博士招生'),
  pgNew: t('All postgraduate entrants', '研究生招生'),
  pgNewF: t('Female postgraduate entrants', '研究生招生中女性人数'),
  masterGrads: t('Master’s completions', '硕士毕结业'),
  doctorGrads: t('Doctoral completions', '博士毕结业'),
  master: t('Enrolled master’s students', '硕士在校生'),
  doctor: t('Enrolled doctoral students', '博士在校生'),
  people: t('2020 census residents', '2020 年常住人口'),
  bachelorGrads: t('Regular undergraduate graduates', '普通本科毕业生'),
}))
const bases = computed(() =>
  jobs
    ? [
        'people',
        ...(!['hires', 'listings'].includes(measure.value) ? ['hires'] : []),
      ]
    : [
        'bachelorGrads',
        'people',
        ...(['pgNewF', 'doctorNew', 'masterNew'].includes(measure.value)
          ? ['pgNew']
          : []),
      ],
)
function changeMeasure() {
  if (!bases.value.includes(base.value)) base.value = bases.value[0]
  if (measure.value === 'pgNewF') base.value = 'pgNew'
}
const provinceName = (k) => (zh.value ? k : names[k])
const label = (k) => civil.cities[k]?.[1] || provinceName(k)
const cityKeys = computed(() =>
  cities.filter(
    (k) => civil.cities[k][0] === province.value && civil.cities[k][2],
  ),
)
function choose(k) {
  if (local.value && !provinces.includes(k) && !civil.cities[k]?.[2]) return
  if (civil.cities[k]) {
    province.value = civil.cities[k][0]
    city.value = k
  } else {
    province.value = k
    city.value = cityKeys.value[0]
  }
}
function zoom() {
  level.value = local.value ? 'province' : 'within'
}
watch([level, year], () => {
  query.value = ''
})
const series = computed(() =>
  years.map((y) =>
    geography({
      exam: props.exam,
      year: y,
      level: level.value,
      province: level.value === 'within' ? province.value : null,
      measure: measure.value,
      base: base.value,
      positive: positive.value,
    }),
  ),
)
const stats = computed(() => series.value[years.indexOf(year.value)])
const row = computed(() => stats.value.rows.find((r) => r.key === key.value))
const record = computed(() =>
  stats.value.records.find((r) => r.key === key.value),
)
const districts = computed(() =>
  local.value ? districtRows(year.value, city.value) : [],
)
const areaJobs = computed(() =>
  jobs ? civil.years[year.value].geo[key.value]?.[1] || 0 : 0,
)
const fixed = (x, n = 2) => (x == null ? '—' : x.toFixed(n))
const percent = (x) => (x == null ? '—' : fixed(100 * x, 1) + '%')
const intensity = (r) =>
  base.value === 'people'
    ? fixed(r.rate * 100)
    : base.value === 'bachelorGrads'
      ? fixed(r.rate / 100)
      : fixed(r.rate / 100) + '%'
const unit = computed(() =>
  base.value === 'people'
    ? t('per million', '每百万人')
    : base.value === 'bachelorGrads'
      ? t('per 100 graduates', '每百名本科毕业生')
      : t('Share', '占比'),
)
const colors = [
  '#ad562b',
  '#df9968',
  '#f4dabe',
  '#e1e6ec',
  '#96adc5',
  '#47698e',
  '#1d3854',
]
const stops = [0.5, 0.8, 0.95, 1.05, 1.25, 2]
function cell(k) {
  const r = stats.value.rows.find((x) => x.key === k)
  const i = r ? stops.filter((z) => r.ratio >= z).length : -1
  return {
    key: k,
    missing: !r,
    fill: colors[i] || 'var(--soft)',
    ink: i < 0 ? 'var(--muted)' : i === 0 || i >= 5 ? 'white' : '#19232e',
    title:
      label(k) +
      ' · ' +
      (r
        ? number(r.count) + ' · ' + fixed(r.ratio) + '×'
        : t('Outside comparison', '未纳入比较')),
  }
}
const cells = computed(() => provinces.map(cell))
const cityCells = computed(() =>
  local.value
    ? Object.fromEntries(
        (level.value === 'cities'
          ? cities.filter((k) => civil.cities[k][2])
          : cityKeys.value
        ).map((k) => [k, cell(k)]),
      )
    : undefined,
)
const minResidents = ref(0)
const sorted = computed(() =>
  rank(
    stats.value.rows.filter(
      (r) => !local.value || civil.cities[r.key][2] >= minResidents.value,
    ),
    (r) => (order.value === 'low' ? r.ratio : -r[order.value]),
  ).filter((r) =>
    (r.key + label(r.key) + (civil.cities[r.key]?.[0] || ''))
      .toLowerCase()
      .includes(query.value.toLowerCase()),
  ),
)
const maxD = computed(() =>
  Math.max(0.01, ...series.value.map((s) => s.d || 0)),
)
</script>
<template>
  <section class="panel full research" id="geography">
    <div class="row controls">
      <h2>{{ title }}</h2>
      <select v-model="year" :aria-label="t('Analysis year', '分析年份')">
        <option v-for="y in years" :key="y">{{ y }}</option>
      </select>
      <button
        class="btn"
        @click="
          download(
            equityCsv(series),
            exam + '-' + level + '-' + measure + '-' + base,
          )
        "
      >
        <Download :size="15" /> {{ t('All years', '全部年份') }} CSV
      </button>
    </div>
    <p>
      {{
        jobs
          ? t(
              'National civil service exam · Workplaces in annual recruitment plans. The exam cycle may follow the announcement year.',
              '国考 · 按年度招考简章的工作地点统计，招考年度可晚于公告发布年份。',
            )
          : t(
              'Ministry of Education · Counts follow the institution. Students can cross provincial borders and enter through several routes.',
              '教育部 · 按学校或培养机构所在地计数。学生可以跨省就读，入学渠道也不止统考。',
            )
      }}
    </p>
    <div class="fields">
      <label v-if="jobs"
        >{{ t('Compare', '比较范围')
        }}<select v-model="level">
          <option value="province">
            {{ t('31 provinces', '全国 31 省区市') }}
          </option>
          <option value="cities">
            {{ t('Cities nationwide', '全国城市') }}
          </option>
          <option value="within">
            {{ t('Cities in one province', '省内城市') }}
          </option>
        </select></label
      >
      <label
        >{{ t('Measure', '统计指标')
        }}<select v-model="measure" @change="changeMeasure">
          <option
            v-for="k in jobs
              ? jobMetrics.slice(1).concat('listings')
              : pgMetrics"
            :key="k"
            :value="k"
          >
            {{ metrics[k] }}
          </option>
        </select></label
      >
      <label
        >{{ t('Reference', '参照群体')
        }}<select v-model="base">
          <option v-for="k in bases" :key="k" :value="k">
            {{ metrics[k] }}
          </option>
        </select></label
      >
    </div>
    <p v-if="jobs && measure === 'fourConditions'">
      {{
        t(
          'The degree field permits a bachelor’s and the political affiliation, grassroots years and service-project fields are unrestricted. Major, age, graduation year and other requirements still apply.',
          '学历允许本科，政治面貌、基层工作最低年限和服务基层项目经历均不限。专业、年龄、毕业年份等其他要求仍然适用。',
        )
      }}
    </p>
    <label class="check" v-if="local"
      ><input type="checkbox" v-model="positive" />
      {{
        t(
          'Exclude cities with no explicitly located hires',
          '剔除没有明确招录地点记录的城市',
        )
      }}
      ({{ stats.noListing }})</label
    >
    <div class="measures">
      <div>
        <small>{{ metrics[measure] }}</small
        ><b>{{ number(stats.seats) }}</b>
      </div>
      <div>
        <small>{{ t('Areas compared', '纳入比较的地区') }}</small
        ><b>{{ stats.rows.length }}</b>
      </div>
      <div>
        <small>{{ t('Weighted Gini', '加权基尼') }}</small
        ><b>{{ fixed(stats.gini, 3) }}</b>
      </div>
      <div>
        <small>{{ t('Dissimilarity D', '差异指数 D') }}</small
        ><b>{{ percent(stats.d) }}</b>
      </div>
    </div>
    <p v-if="local" class="notice">
      {{
        t(
          'Hires matched to a city with census data',
          '匹配到有普查人口城市的名额',
        )
      }}
      <b>{{ number(stats.assigned) }} / {{ number(stats.hires) }}</b> ·
      {{ number(stats.hires - stats.assigned) }}
      {{ t('outside the comparison', '未计入') }} ·
      {{ t('Resident coverage', '常住人口覆盖') }}
      {{ percent(stats.census / stats.reference) }}.
      {{
        t(
          'Zero means no explicit city listing. Province-only hires stay at province level.',
          '零表示没有明确定位到该市的记录。仅列省份的名额不向下分摊。',
        )
      }}
    </p>
    <div class="geo-columns">
      <div>
        <div class="row controls">
          <select
            :value="province"
            @change="choose($event.target.value)"
            :aria-label="t('Selected province', '所选省份')"
          >
            <option v-for="p in provinces" :key="p" :value="p">
              {{ provinceName(p) }}
            </option>
          </select>
          <select
            v-if="local"
            v-model="city"
            :aria-label="t('Selected city', '所选城市')"
          >
            <option v-for="k in cityKeys" :key="k" :value="k">
              {{ label(k) }}
            </option>
          </select>
          <button
            v-if="level === 'cities'"
            class="btn"
            @click="showCountry = !showCountry"
          >
            {{
              showCountry
                ? t('Zoom to province', '放大本省')
                : t('National map', '全国地图')
            }}
          </button>
          <small v-if="local">{{
            level === 'cities'
              ? t('National reference', '全国参照')
              : t('Within-province reference', '省内参照')
          }}</small>
        </div>
        <ProvinceMap
          managed
          :cells="cells"
          :region="province"
          :selectedCity="jobs ? city : undefined"
          :cityCells="cityCells"
          :nationwide="level === 'cities' && showCountry"
          :caption="title"
          @select="choose"
          @city="choose"
          @zoom="zoom"
        />
        <div class="scale-key">
          <span v-for="c in colors" :key="c" :style="{ background: c }"></span>
        </div>
        <div class="scale-values">
          <span v-for="v in stops" :key="v">{{ v }}×</span>
        </div>
        <p class="definition">
          {{
            t(
              'Index = share of the measure divided by reference share. At 1× the shares match. Gray areas are excluded.',
              '指数为地区指标份额除以参照份额。1× 表示份额相等，灰色表示未参与比较。',
            )
          }}
        </p>
      </div>
      <aside v-if="record">
        <div class="row controls">
          <h3>{{ label(key) }}</h3>
          <strong>{{ row ? fixed(row.ratio) + '×' : '—' }}</strong>
        </div>
        <dl>
          <dt>{{ metrics[measure] }}</dt>
          <dd>{{ number(record.count) }}</dd>
          <dt>{{ metrics[base] }}</dt>
          <dd>{{ record.base == null ? '—' : number(record.base) }}</dd>
          <template v-if="row">
            <dt>{{ unit }}</dt>
            <dd>{{ intensity(row) }}</dd>
            <dt>{{ t('Proportional count', '按参照份额分配') }}</dt>
            <dd>{{ number(Math.round(row.expected)) }}</dd>
            <dt>{{ t('Observed minus proportional', '实际数减参照数') }}</dt>
            <dd>{{ signed(row.gap) }}</dd>
          </template>
        </dl>
        <h4>
          {{
            jobs
              ? t('Requirements · share of hires', '资格条件 · 占招录名额比重')
              : t('Training at local institutions', '本地院校培养规模')
          }}
        </h4>
        <div
          v-for="k in jobs
            ? [
                'bachelorAllowed',
                'graduateOnly',
                'noExperience',
                'openPolitics',
                'openService',
                'fourConditions',
              ]
            : [
                'masterNew',
                'doctorNew',
                'masterGrads',
                'doctorGrads',
                'pgNewF',
              ]"
          :key="k"
          class="profile"
        >
          <div>
            <span>{{ metrics[k] }}</span
            ><b>{{
              jobs
                ? percent(areaJobs ? record.v[k] / areaJobs : null)
                : number(record.v[k])
            }}</b>
          </div>
          <i v-if="jobs"
            ><i
              :style="{
                width: (areaJobs ? (100 * record.v[k]) / areaJobs : 0) + '%',
              }"
            ></i
          ></i>
        </div>
        <button v-if="jobs && !local" class="btn jump" @click="zoom">
          {{ t('Explore cities and districts', '查看地市与区县') }}
          <ArrowUpRight :size="15" />
        </button>
        <details v-if="local">
          <summary>
            {{ t('Districts & counties', '区县明细') }} · {{ districts.length }}
          </summary>
          <p>
            {{
              t('Explicit district matches only', '仅统计明确写出且匹配的区县')
            }}
            · {{ number(districts.reduce((a, r) => a + r.count, 0)) }} /
            {{ number(areaJobs) }} {{ t('hires', '个名额') }}
          </p>
          <div class="districts">
            <div v-for="d in districts" :key="d.code">
              <span>{{ d.name }}</span
              ><b>{{ number(d.count) }}</b>
            </div>
          </div>
        </details>
      </aside>
    </div>
    <section v-if="stats.split" class="theil">
      <h3>
        {{
          t(
            'How much of the city disparity is within provinces?',
            '城市间差异有多少来自省内？',
          )
        }}
      </h3>
      <div class="split-labels">
        <span
          >{{ t('Within provinces', '省内') }}
          <b>{{ percent(stats.split.fraction) }}</b></span
        ><span
          >{{ t('Between provinces', '省际') }}
          <b>{{ percent(1 - stats.split.fraction) }}</b></span
        >
      </div>
      <div class="split-bar">
        <i :style="{ width: percent(stats.split.fraction) }"></i>
      </div>
      <p class="definition">
        {{ t('Theil T', '泰尔指数 T') }} {{ fixed(stats.split.total, 4) }} =
        {{ fixed(stats.split.within, 4) }} {{ t('within', '省内') }} +
        {{ fixed(stats.split.between, 4) }} {{ t('between', '省际') }}.
        {{
          t(
            'The calculation regroups the same matched cities by province. The within component captures differences among cities of the same province.',
            '将同一组已匹配城市按省归组。省内部分衡量同一省份各城市之间的分布差异。',
          )
        }}
      </p>
    </section>
    <details class="year-fold">
      <summary>{{ t('Compare years', '比较历年差异') }}</summary>
      <div class="by-year">
        <h3>{{ t('Dissimilarity over time', '历年差异指数') }}</h3>
        <div>
          <button
            v-for="r in series.slice().reverse()"
            :key="r.year"
            :aria-pressed="r.year === year"
            @click="year = r.year"
            :title="'Gini ' + fixed(r.gini, 3)"
          >
            <span>{{ percent(r.d) }}</span
            ><i :style="{ height: ((r.d || 0) / maxD) * 55 + 'px' }"></i
            >{{ r.year }}
          </button>
        </div>
      </div>
    </details>
    <div class="row controls">
      <h3>{{ t('Ranking', '地区排名') }}</h3>
      <select v-model="order" :aria-label="t('Rank by', '排名依据')">
        <option value="ratio">{{ t('Highest index', '指数从高到低') }}</option>
        <option value="low">{{ t('Lowest index', '指数从低到高') }}</option>
        <option value="count">{{ t('Largest count', '数量从高到低') }}</option>
        <option value="contribution">
          {{ t('Contribution to D', '对差异指数的贡献') }}
        </option>
      </select>
      <select
        v-if="local"
        v-model="minResidents"
        :aria-label="t('Minimum residents in ranking', '排名最低人口')"
      >
        <option :value="0">{{ t('All city sizes', '全部人口规模') }}</option>
        <option v-for="n in [100000, 500000, 1000000]" :key="n" :value="n">
          {{ t('Residents ≥ ', '常住人口 ≥ ') + number(n) }}
        </option>
      </select>
      <label class="search"
        ><Search :size="14" /><input
          type="search"
          v-model.trim="query"
          :placeholder="t('Find area', '查找地区')"
      /></label>
    </div>
    <p class="definition" v-if="local">
      {{
        t(
          'One vacancy can produce a high rate in a small city. The population filter changes only this ranking. The map and indices keep the full comparison.',
          '小城市一个名额就可能显著抬高人均值。人口筛选仅改变本表排名，地图和不平等指数保留原比较范围。',
        )
      }}
    </p>
    <div class="scroll">
      <table>
        <thead>
          <tr>
            <th>#</th>
            <th>{{ t('Area', '地区') }}</th>
            <th>{{ metrics[measure] }}</th>
            <th>{{ metrics[base] }}</th>
            <th>{{ unit }}</th>
            <th>{{ t('Index', '指数') }}</th>
            <th>{{ t('Gap', '与参照差额') }}</th>
            <th>{{ t('D contribution', '差异贡献') }}</th>
          </tr>
        </thead>
        <tbody>
          <tr
            v-for="r in sorted"
            :key="r.key"
            :class="{ focusRow: r.key === key }"
          >
            <td>{{ r.rank }}</td>
            <td>
              <button @click="choose(r.key)">
                {{ local ? provinceName(civil.cities[r.key][0]) + ' · ' : ''
                }}{{ label(r.key) }}
              </button>
            </td>
            <td>{{ number(r.count) }}</td>
            <td>{{ number(r.base) }}</td>
            <td>{{ intensity(r) }}</td>
            <td>{{ fixed(r.ratio) }}×</td>
            <td>{{ signed(r.gap) }}</td>
            <td>{{ fixed(100 * r.contribution, 2) }}%</td>
          </tr>
        </tbody>
      </table>
    </div>
    <p v-if="!sorted.length">
      {{
        t(
          'No matching areas or positive totals for this comparison.',
          '本次比较没有匹配地区或汇总值为零。',
        )
      }}
    </p>
    <p class="definition">
      {{
        jobs
          ? t(
              'Job locations measure recruitment concentration. Applicant origin, exam scores and hires actually made are unknown. Eligibility fields can overlap.',
              '工作地点反映招录计划集中程度。缺少考生来源、笔试成绩与实际录用人数，资格条件可重叠。',
            )
          : t(
              'The index measures local training capacity. Cross-province movement, recommendations and different cohorts prevent interpreting it as a resident’s admission probability.',
              '指数反映当地培养资源。跨省流动、推免及生源届别差异使其不能代表本地考生录取概率。',
            )
      }}
    </p>
    <details>
      <summary>
        {{ t('How to read these comparisons', '比较方法与局限') }}
      </summary>
      <p>
        {{
          t(
            'D is half the sum of absolute differences between the two shares. It gives the fraction that would have to move for the geographic distributions to match. Gini weights each area’s rate by its reference population. Zero means identical rates. Both are hidden for fewer than two areas.',
            'D 是各地两种份额差值绝对值之和的一半，表示若要使两种分布一致需重新分配的比例。基尼系数按参照人数加权，零表示比率相同。少于两个地区时不计算两项指数。',
          )
        }}
      </p>
      <p>
        {{
          t(
            'The 2020 census is fixed across years. The 31 province totals exclude active military personnel. City totals do not fully reconcile in Hebei, Jilin, Hainan, Shaanxi and Xinjiang. Ten Xinjiang cities lack denominators.',
            '各年固定使用 2020 年普查人口，31 省合计不含现役军人。河北、吉林、海南、陕西和新疆地市汇总与省级人口有差异。新疆十个城市缺人口分母。',
          )
        }}
      </p>
      <p v-if="jobs">
        {{
          t(
            'A listing may cover multiple hires. The separate national trend uses rounded announcements. Municipalities are single cities. Laiwu is grouped with Jinan. District coverage is partial and is never used for per-capita ranks.',
            '一个职位可招多人。下方全国趋势沿用公告约数。直辖市按一个城市处理，莱芜并入济南。区县仅展示明确匹配的数量，不作人均排名。',
          )
        }}
      </p>
    </details>
    <div class="links">
      <template v-if="jobs"
        ><a :href="jobSource" target="_blank" rel="noreferrer"
          >{{ t('Archived workbooks', '历年招考简章') }} ↗</a
        ><a :href="official" target="_blank" rel="noreferrer"
          >{{ t('2025 government copy', '2025 政府原表') }} ↗</a
        ><a :href="censusSource" target="_blank" rel="noreferrer"
          >{{ t('City census compilation', '城市普查汇编') }} ↗</a
        ></template
      >
      <template v-else
        ><a
          v-for="k in ['pg', 'ug']"
          :key="k"
          :href="sources.regional[year][k]"
          target="_blank"
          rel="noreferrer"
          >{{
            k === 'pg'
              ? t('Graduate table', '研究生表')
              : t('Undergraduate table', '本科生表')
          }}
          ↗</a
        ></template
      >
      <a :href="nbs" target="_blank" rel="noreferrer"
        >{{ t('Population census', '人口普查') }} ↗</a
      >
    </div>
  </section>
</template>
