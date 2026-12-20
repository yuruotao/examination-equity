<script setup>
import { computed, ref, watch } from 'vue'
import { names, number, download } from './analysis.js'
import { zh, t } from './i18n'
import { latest, sourcePair } from './latest.js'
import ProvinceMap from './ProvinceMap.vue'
import { ArrowDownUp, Download } from 'lucide-vue-next'
const series = ['college', 'graduate', 'civil'].map(latest)
const tab = ref(0),
  region = ref('山东'),
  desc = ref(true)
const data = computed(() => series[tab.value])
const chosen = computed(() =>
  data.value.rows.find((r) => r.key === region.value),
)
const ordered = computed(() =>
  [...data.value.rows].sort((a, b) =>
    desc.value ? b.ratio - a.ratio : a.ratio - b.ratio,
  ),
)
const words = computed(() => [
  [
    t('Gaokao', '高考'),
    t('Project 985 plans', '985 高校招生计划'),
    t('Grade 12 enrolment, prior year', '上年普高高三在校生'),
    t('Gaokao Compass', 'Gaokao Compass'),
    t('Ministry of Education', '教育部'),
  ],
  [
    t('Graduate entrance', '考研'),
    t('Master’s entrants by campus', '培养地硕士新生'),
    t('Local undergraduate graduates', '当地本科毕业生'),
    t('Ministry of Education · master’s', '教育部 · 硕士'),
    t('Ministry of Education · undergraduate', '教育部 · 本科'),
  ],
  [
    t('Civil service', '国考'),
    t('Planned hires by workplace', '工作地招录计划'),
    t('Residents, 2020 census', '七普常住人口'),
    t('National job archive', '国考职位表存档'),
    t('2020 census archive', '七普数据存档'),
  ],
])
const w = computed(() => words.value[tab.value])
const name = (k) => (zh.value ? k : names[k])
const pct = (x) => (x * 100).toFixed(2) + '%'
const colors = [
  '#cedeed',
  '#adcae0',
  '#91b1cc',
  '#537a9c',
  '#40668d',
  '#23486f',
]
const cut = [0.6, 0.8, 1, 1.2, 1.5]
const shade = (x) => colors[cut.filter((v) => x >= v).length]
const cells = computed(() =>
  Object.keys(names).map((key) => {
    const r = data.value.rows.find((r) => r.key === key)
    return {
      key,
      missing: !r,
      title:
        name(key) +
        ' · ' +
        (r ? r.ratio.toFixed(2) + '×' : t('Outside sample', '样本未覆盖')),
      fill: r ? shade(r.ratio) : 'var(--soft)',
      ink: r ? (r.ratio >= 1 ? 'white' : '#182e47') : 'var(--muted)',
    }
  }),
)
const max = computed(() => Math.max(...data.value.rows.map((r) => r.ratio)))
const sources = computed(() =>
  sourcePair(data.value, chosen.value?.key || ordered.value[0].key),
)
const list = ref()
watch(tab, () => {
  list.value.scrollTop = 0
  if (!chosen.value) region.value = ordered.value[0].key
})
function select(key) {
  region.value = key
  const index = ordered.value.findIndex((r) => r.key === key)
  const el = list.value.children[index]
  if (el) list.value.scrollTop = el.offsetTop - list.value.clientHeight / 2
}
function save() {
  const { exam, year } = data.value
  download(
    [
      [
        'series',
        'year',
        'province',
        w.value[1],
        w.value[2],
        'share',
        'reference_share',
        'representation',
        'gini',
        'd',
        'source',
        'reference_source',
      ],
      ...ordered.value.map((r) => [
        exam,
        year,
        r.key,
        r.count,
        r.base,
        r.share,
        r.weight,
        r.ratio,
        data.value.gini,
        data.value.d,
        ...sourcePair(data.value, r.key),
      ]),
    ],
    exam + '-equity-' + year,
  )
}
</script>
<template>
  <section class="latest">
    <div class="series">
      <button
        v-for="(s, i) in series"
        :key="s.exam"
        @click="tab = i"
        :aria-pressed="tab === i"
      >
        <span class="sTitle"
          ><b>{{ words[i][0] }}</b
          ><span
            >{{ s.year }} · {{ s.rows.length }}/31
            {{ t('regions', '省区市') }}</span
          ></span
        >
        <span class="measure"
          ><strong>{{ s.gini.toFixed(3) }}</strong
          ><span>{{ t('Weighted Gini', '加权基尼') }}</span></span
        >
        <span class="description"
          >{{ words[i][1] }}<br />{{ t('Reference · ', '参照')
          }}{{ words[i][2] }}</span
        >
        <span class="d"
          >{{ t('Dissimilarity', '差异指数') }} <b>{{ pct(s.d) }}</b></span
        >
      </button>
    </div>
    <div class="atlas">
      <div class="ledger">
        <div class="chart">
          <div class="line">
            <h2>
              {{ w[0] }} · {{ data.year }}
              {{ t('representation', '省际代表性') }}
            </h2>
            <button class="btn" @click="save">
              <Download :size="14" /> CSV
            </button>
          </div>
          <p>
            {{
              t(
                '1× means the two shares are equal within the sample.',
                '1× 表示在样本内，该省名额占比与参照人口占比相等。',
              )
            }}
          </p>
          <ProvinceMap
            :cells="cells"
            :region="region"
            :caption="w[0]"
            managed
            @select="select"
          />
          <div class="ramp">
            <span
              v-for="(c, i) in colors"
              :key="c"
              :style="{ 'border-color': c }"
              >{{
                i === 0
                  ? '&lt;0.6'
                  : i === 5
                    ? '≥1.5'
                    : cut[i - 1] + '–' + cut[i]
              }}</span
            ><span v-if="data.rows.length < 31" class="empty">{{
              t('No data', '未覆盖')
            }}</span>
          </div>
        </div>
        <div class="ranked">
          <div class="line">
            <h2>{{ t('Provincial ranking', '省际排名') }}</h2>
            <button class="sort" @click="desc = !desc">
              {{
                desc
                  ? t('Highest first', '从高到低')
                  : t('Lowest first', '从低到高')
              }}
              <ArrowDownUp :size="15" />
            </button>
          </div>
          <div class="record">
            <div class="line">
              <b>{{ name(region) }}</b
              ><strong>{{
                chosen
                  ? chosen.ratio.toFixed(2) + '×'
                  : t('Outside sample', '样本未覆盖')
              }}</strong>
            </div>
            <template v-if="chosen">
              <div
                class="line"
                v-for="(value, i) in [chosen.count, chosen.base]"
                :key="i"
              >
                <span>{{ w[1 + i] }}</span
                ><span
                  >{{ number(value) }} ·
                  {{ pct(i ? chosen.weight : chosen.share) }}</span
                >
              </div>
            </template>
            <p v-else>
              {{
                t(
                  'Missing regions are excluded from both shares.',
                  '缺少可比数据的省份不计入两项占比。',
                )
              }}
            </p>
          </div>
          <div ref="list" class="rail">
            <button
              v-for="(r, i) in ordered"
              :key="r.key"
              @click="region = r.key"
              :aria-pressed="region === r.key"
            >
              <small>{{ desc ? i + 1 : ordered.length - i }}</small
              ><span>{{ name(r.key) }}</span>
              <span class="bar"
                ><i
                  :style="{
                    width: (100 * r.ratio) / max + '%',
                    background: shade(r.ratio),
                  }"
                ></i
                ><em :style="{ left: 100 / max + '%' }"></em
              ></span>
              <b>{{ r.ratio.toFixed(2) }}×</b>
            </button>
          </div>
        </div>
      </div>
      <div class="below">
        <p v-if="tab === 0">
          {{
            t(
              'Published plan counts only. School coverage varies by province. Missing entries are unknown.',
              '只统计已收录的计划数。各省覆盖院校不同，未列出的计划按缺失处理。',
            )
          }}
        </p>
        <p v-else-if="tab === 1">
          {{
            t(
              'Both counts follow institution location. Students can move between provinces, so this measures training capacity.',
              '两项人数都按学校所在地统计。学生可能跨省升学，此处反映培养资源的分布。',
            )
          }}
        </p>
        <p v-else>
          {{
            t(
              'The recruitment cycle identifies planned posts. Locations refer to the workplace, irrespective of candidates’ origins.',
              '年份为招录年度，名额按工作地统计，不区分考生生源地。',
            )
          }}
        </p>
        <div class="line refs">
          <span
            >{{ t('Sources', '数据来源') }} ·
            <template v-for="(url, i) in sources" :key="i"
              ><a
                v-if="url && (chosen || tab !== 0 || i)"
                :href="url"
                target="_blank"
                rel="noreferrer"
                >{{ w[3 + i]
                }}{{ !tab && !i ? ' · ' + name(region) : '' }} ↗</a
              >
            </template></span
          >
          <a
            :href="
              '#/' +
              data.exam +
              (tab === 0 ? '?cycle=' + data.year + '&region=' + region : '')
            "
            >{{ t('Explore ', '查看') }}{{ w[0]
            }}{{ t(' in detail', '详情') }} →</a
          >
        </div>
      </div>
    </div>
    <details class="explain">
      <summary>
        {{ t('How to read the two indices', '如何理解两个指数') }}
      </summary>
      <p>
        {{
          t(
            'The weighted Gini measures how unevenly places per reference person vary across regions. Dissimilarity is half the sum of absolute differences between the two regional shares. Both are zero under proportional allocation.',
            '加权基尼衡量各地人均名额的差距，以参照人口为权重。差异指数等于各省名额占比与参照人口占比之差的绝对值之和的一半。完全按参照人口比例分配时，两项均为零。',
          )
        }}
      </p>
      <p>
        {{
          t(
            'Each series has its own denominator and coverage. Neither index estimates individual admission chances or establishes discrimination.',
            '各考试的参照人群与覆盖范围不同，不宜直接排名。指标不能推断个人录取概率或判断是否存在歧视。',
          )
        }}
      </p>
    </details>
  </section>
</template>
<style scoped>
.latest {
  margin-bottom: 24px;
  font-variant-numeric: tabular-nums;
}
.series {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  border: 1px solid var(--line);
  background: var(--paper);
  border-bottom: 0;
}
.series button {
  display: flex;
  flex-direction: column;
  align-items: stretch;
  text-align: left;
  padding: 17px 24px;
  gap: 6px;
  min-width: 0;
  border-top: 3px solid transparent;
  color: var(--text);
}
.series button + button {
  border-left: 1px solid var(--line);
}
.series button:hover,
.series button[aria-pressed='true'] {
  background: var(--soft);
  border-top-color: var(--green);
}
.sTitle,
.line,
.measure,
.sort,
.d {
  display: flex;
  align-items: center;
  gap: 10px;
}
.line,
.sTitle {
  justify-content: space-between;
}
.sTitle {
  font-size: 17px;
  flex-wrap: wrap;
}
.sTitle span,
.measure span,
.d,
.description,
.sort,
.refs {
  font-size: 13px;
  color: var(--muted);
}
.measure {
  align-items: baseline;
  flex-wrap: wrap;
  gap: 0 12px;
}
.measure strong {
  font-size: clamp(30px, 3vw, 43px);
  letter-spacing: -0.04em;
  font-weight: 560;
  line-height: 1.16;
  color: var(--green);
}
.d b {
  color: var(--text);
}
.atlas {
  border: 1px solid var(--line);
  background: var(--paper);
}
.ledger {
  display: grid;
  grid-template-columns: minmax(0, 1.23fr) minmax(0, 1fr);
}
.chart,
.ranked,
.below {
  padding: 21px 24px;
  min-width: 0;
}
.ranked {
  border-left: 1px solid var(--line);
  display: flex;
  flex-direction: column;
}
h2 {
  font-size: 21px;
}
.chart .btn {
  padding: 6px 9px;
}
.chart :deep(.map) {
  max-width: 465px;
}
.chart :deep(.map-body) {
  margin: 4px auto;
}
.chart :deep(.tools) {
  min-height: 20px;
  margin-top: 0;
  justify-content: center;
}
.ramp {
  display: flex;
  justify-content: center;
  margin-top: 10px;
  font-size: 11px;
  text-align: center;
  color: var(--muted);
}
.ramp span {
  border-top: 8px solid;
  min-width: 12%;
  padding: 4px 3px 0;
}
.ramp .empty {
  border-top-color: var(--soft);
}
.chart :deep(.map .boundary.empty) {
  stroke: var(--muted);
  stroke-dasharray: 2 3;
}
.record {
  margin: 12px 0;
  padding: 12px 14px;
  background: var(--soft);
  font-size: 13px;
  line-height: 1.78;
}
.record .line:first-child {
  font-size: 17px;
}
.record .line span:first-child {
  color: var(--muted);
}
.record .line span + span {
  text-align: right;
}
.rail {
  position: relative;
  overflow-y: auto;
  flex: 1;
  height: 0;
  min-height: 240px;
  scrollbar-width: thin;
}
.rail button {
  width: 100%;
  display: grid;
  grid-template-columns: 26px 105px 1fr 54px;
  gap: 6px;
  align-items: center;
  padding: 7px;
  font-size: 14px;
  text-align: left;
  border-bottom: 1px solid var(--line);
}
.rail button:hover,
.rail button[aria-pressed='true'] {
  background: var(--soft);
}
.rail b {
  text-align: right;
}
.rail small {
  color: var(--muted);
}
.bar {
  position: relative;
  background: var(--soft);
  height: 10px;
}
.bar i {
  display: block;
  height: 100%;
}
.bar em {
  position: absolute;
  width: 1px;
  top: -5px;
  bottom: -5px;
  background: var(--text);
  opacity: 0.62;
}
.below {
  border-top: 1px solid var(--line);
  padding-block: 14px;
}
.refs {
  margin-top: 6px;
  flex-wrap: wrap;
}
.refs a {
  color: var(--green);
  font-weight: 600;
  margin-right: 10px;
}
.explain {
  padding: 13px 0;
  font-size: 14px;
}
.explain summary {
  cursor: pointer;
  color: var(--green);
  width: fit-content;
}
.explain p {
  margin-top: 6px;
}
@media (max-width: 920px) {
  .ledger {
    grid-template-columns: 1fr;
  }
  .ranked {
    border-left: 0;
    border-top: 1px solid var(--line);
  }
  .rail {
    flex: none;
    height: 320px;
  }
  .series button,
  .chart,
  .ranked,
  .below {
    padding: 14px;
  }
}
@media (max-width: 650px) {
  .series {
    grid-template-columns: 1fr;
  }
  .series button {
    display: grid;
    grid-template-columns: 1fr auto;
    gap: 2px 8px;
    border-top: 1px solid var(--line);
    border-left: 3px solid transparent;
    padding: 10px 12px;
  }
  .series button + button {
    border-left: 3px solid transparent;
  }
  .series button[aria-pressed='true'] {
    border-left-color: var(--green);
    border-top-color: var(--line);
  }
  .sTitle {
    font-size: 15px;
    gap: 2px 8px;
    justify-content: flex-start;
  }
  .sTitle span,
  .description,
  .measure span,
  .d {
    font-size: 11px;
  }
  .measure {
    align-items: end;
    flex-direction: column;
  }
  .measure strong {
    font-size: 24px;
  }
  .d {
    align-self: end;
    justify-content: end;
    gap: 4px;
  }
  .rail button {
    grid-template-columns: 20px 92px 1fr 44px;
    font-size: 12px;
    padding-inline: 3px;
  }
  h2 {
    font-size: 17px;
  }
  .chart p {
    font-size: 12px;
  }
  .ramp {
    font-size: 10px;
  }
}
</style>
