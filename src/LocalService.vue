<script setup>
import { computed, ref, watch } from 'vue'
import { Download, Search } from 'lucide-vue-next'
import { t, zh } from './i18n'
import { names, number, download } from './analysis'
import { loadProvince } from './regionSource.js'
import { local, agencyStats, localCsv, municipalCsv } from './expanded'
import RecruitmentDetails from './RecruitmentDetails.vue'
import ShandongService from './ShandongService.vue'
const regions = [...Object.keys(local), '山东']
const requested = new URLSearchParams(location.hash.split('?')[1] || '').get(
  'region',
)
const region = ref(regions.includes(requested) ? requested : '广东'),
  year = ref(Object.keys(local[region.value] || {}).at(-1) || '2026'),
  field = ref(4),
  query = ref(''),
  limit = ref(40)
const ready = ref(false)
const failed = ref(false)
async function prepare(p) {
  ready.value = false
  failed.value = false
  if (p === '山东') return
  try {
    await loadProvince(p)
    if (region.value === p) ready.value = true
  } catch {
    if (region.value === p) failed.value = true
  }
}
watch(region, prepare, { immediate: true, flush: 'sync' })
const years = computed(() => Object.keys(local[region.value]).reverse())
const report = computed(() => local[region.value][year.value])
const cityStats = computed(() =>
  agencyStats(report.value.cities || [], field.value),
)
const cityRows = computed(() =>
  [...(report.value.cities || [])].sort(
    (a, b) => b[field.value] / b[3] - a[field.value] / a[3] || b[2] - a[2],
  ),
)
const cityNames = Object.fromEntries(
  '沈阳:Shenyang 大连:Dalian 鞍山:Anshan 抚顺:Fushun 本溪:Benxi 丹东:Dandong 锦州:Jinzhou 营口:Yingkou 阜新:Fuxin 辽阳:Liaoyang 盘锦:Panjin 铁岭:Tieling 朝阳:Chaoyang 葫芦岛:Huludao'
    .split(' ')
    .map((p) => p.split(':')),
)
const rows = computed(() => report.value.rows)
const stats = computed(() => agencyStats(rows.value, field.value))
const timeSeries = computed(() =>
  years.value.map((y) => ({
    y,
    ...agencyStats(local[region.value][y].rows, field.value),
  })),
)
const percent = (n, b) => (b ? ((100 * n) / b).toFixed(1) + '%' : '—')
const label = computed(() =>
  field.value === 4
    ? t('Bachelor’s accepted', '学历允许本科')
    : t('Graduate degree required', '限研究生'),
)
const filtered = computed(() =>
  rows.value
    .filter((r) => r[0].includes(query.value.trim()))
    .sort((a, b) => b[2] - a[2]),
)
watch(
  region,
  () => {
    if (region.value === '山东') return
    if (!years.value.includes(year.value)) year.value = years.value[0]
    query.value = ''
  },
  { flush: 'sync' },
)
watch([region, year, query], () => (limit.value = 40))
</script>
<template>
  <section class="panel full research">
    <div class="row controls">
      <h2>
        {{
          region === '山东'
            ? t('Shandong recruitment by city', '山东省考地市比较')
            : t('Provincial recruitment by agency', '省考招录单位比较')
        }}
      </h2>
      <button
        v-if="ready"
        class="btn"
        @click="
          download(localCsv([region], year), region + '-' + year + '-agencies')
        "
      >
        <Download :size="15" />CSV
      </button>
    </div>
    <p v-if="region !== '山东'">
      {{
        t(
          'Choose one provincial exam. Figures count planned hires in the initial position list. Agencies are identified by their published names.',
          '选择一场省考，查看原始职位表中的计划人数。招录单位按表内名称汇总。',
        )
      }}
    </p>
    <div class="fields">
      <label
        >{{ t('Exam area', '招考地区')
        }}<select v-model="region">
          <option v-for="p in regions" :key="p" :value="p">
            {{
              (zh ? p : names[p]) +
              (p === '山东'
                ? ''
                : ' · ' + Object.keys(local[p]).length + t(' yrs', ' 年'))
            }}
          </option>
        </select></label
      >
      <label v-if="region !== '山东'"
        >{{ t('Year', '年份')
        }}<select v-model="year">
          <option v-for="y in years" :key="y">{{ y }}</option>
        </select></label
      >
      <label v-if="region !== '山东'"
        >{{ t('Education criterion', '学历条件')
        }}<select v-model="field">
          <option :value="4">
            {{ t('Bachelor’s accepted', '学历允许本科') }}
          </option>
          <option :value="5">
            {{ t('Graduate degree required', '限研究生') }}
          </option>
        </select></label
      >
    </div>
    <ShandongService v-if="region === '山东'" />
    <button v-else-if="failed" class="btn" @click="prepare(region)">
      {{ t('Retry loading positions', '重新加载职位表') }}
    </button>
    <p v-else-if="!ready" role="status">
      {{ t('Loading positions…', '正在加载职位表…') }}
    </p>
    <template v-else>
      <div class="measures">
        <div>
          <small>{{ t('Planned hires', '计划招录人数') }}</small><b>{{
            number(stats.total)
          }}</b
          ><small
            >{{ number(stats.listings) }} {{ t('listings', '个职位') }}</small
          >
        </div>
        <div>
          <small>{{ label }}</small><b>{{ percent(stats.count, stats.base) }}</b
          ><small>{{ number(stats.count) }} / {{ number(stats.base) }}</small>
        </div>
        <div>
          <small>{{ t('Weighted Gini', '加权基尼') }}</small><b>{{
            stats.gini?.toFixed(3) ?? '—'
          }}</b
          ><small
            >{{ number(stats.matched) }} {{ t('agencies', '个单位') }}</small
          >
        </div>
        <div>
          <small>{{ t('Dissimilarity', '差异指数') }}</small><b>{{
            stats.d == null ? '—' : percent(stats.d, 1)
          }}</b
          ><small>{{ t('Across agencies', '单位之间') }}</small>
        </div>
      </div>
      <p v-if="stats.total !== stats.base" class="notice">
        {{ number(stats.total - stats.base) }}
        {{
          t(
            'planned hires have no row-level education field. They count toward total hires only.',
            '个名额无逐职位学历列，仅计入计划总数。',
          )
        }}
      </p>
      <p>
        {{
          t(
            'The share uses only places with an education field. Additional conditions apply. A higher index means the share varies more across agencies.',
            '比例仅按标明学历的名额计算，实际报考还受其他条件限制。指数越高，单位之间的学历条件差异越大。',
          )
        }}
      </p>
      <p class="notice" v-if="region === '新疆'">
        {{
          t(
            'The regular recruitment figures exclude the separate selection-track sheet.',
            '仅统计常规招录，单列的选调生表已排除。',
          )
        }}
      </p>
      <p class="notice" v-if="region === '贵州'">
        {{
          t(
            'Guizhou groups posts by exam district. The district identifies the exam administration area only.',
            '贵州按考区统计，不能据此判断工作地。',
          )
        }}
      </p>
      <RecruitmentDetails
        :region="region"
        :year="year"
        :field="field"
        :label="label"
      />
      <details v-if="report.cities" class="municipal">
        <summary>
          {{
            region === '贵州'
              ? t('Compare exam districts', '按考区比较')
              : t('Compare local groups', '比较地区分组')
          }}
          · {{ report.cities.length }} {{ t('groups', '组') }}
        </summary>
        <div class="row controls">
          <h3>{{ year }} · {{ label }}</h3>
          <button
            type="button"
            class="btn"
            @click="
              download(
                municipalCsv([region], year),
                region + '-' + year + '-cities',
              )
            "
          >
            <Download :size="15" /> CSV
          </button>
        </div>
        <p>
          {{ t('These groups cover ', '地区分组共计 ')
          }}<b>{{ number(cityStats.total) }}</b>
          {{ t(' planned hires. The remaining ', ' 个计划名额。另有 ')
          }}{{ number(report.outsideCities[1]) }}
          {{
            t(
              ' places fall outside these groups. Groups follow the published lists and can differ from workplaces.',
              ' 个名额未归入地区组。地区按招考表分组，工作地点可能不同。',
            )
          }}
        </p>
        <p>
          {{ t('Weighted Gini across groups', '组间加权基尼') }}
          <b>{{ cityStats.gini?.toFixed(3) ?? '—' }}</b> ·
          {{ t('Dissimilarity', '差异指数') }}
          <b>{{ cityStats.d == null ? '—' : percent(cityStats.d, 1) }}</b>
        </p>
        <div class="scroll">
          <table>
            <thead>
              <tr>
                <th>
                  {{
                    region === '贵州'
                      ? t('Exam district', '考区')
                      : t('Local group', '地区分组')
                  }}
                </th>
                <th>{{ t('Planned', '计划数') }}</th>
                <th>{{ label }}</th>
                <th>{{ t('Share', '占比') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="r in cityRows" :key="r[0]">
                <td>{{ zh ? r[0] : cityNames[r[0]] || r[0] }}</td>
                <td>{{ number(r[2]) }}</td>
                <td>{{ number(r[field]) }}</td>
                <td>{{ percent(r[field], r[3]) }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </details>
      <details v-if="years.length > 1" class="local-history">
        <summary>
          {{ t('Compare years for this exam', '查看该地区历年变化') }}
        </summary>
        <div class="scroll">
          <table>
            <thead>
              <tr>
                <th>{{ t('Year', '年份') }}</th>
                <th>{{ t('Planned', '计划数') }}</th>
                <th>{{ t('Education stated', '已列学历') }}</th>
                <th>{{ label }}</th>
                <th>{{ t('Weighted Gini', '加权基尼') }}</th>
                <th>{{ t('Dissimilarity', '差异指数') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="s in timeSeries" :key="s.y">
                <td>
                  <button @click="year = s.y">{{ s.y }}</button>
                </td>
                <td>{{ number(s.total) }}</td>
                <td>{{ percent(s.base, s.total) }}</td>
                <td>{{ percent(s.count, s.base) }}</td>
                <td>{{ s.gini?.toFixed(3) ?? '—' }}</td>
                <td>{{ s.d == null ? '—' : percent(s.d, 1) }}</td>
              </tr>
            </tbody>
          </table>
        </div>
        <p class="definition">
          {{
            t(
              'Each year uses its own agencies and reported qualifications. Changes in coverage affect the comparison.',
              '各年按当年单位与已列学历的名额计算，收录范围的变化也会影响结果。',
            )
          }}
        </p>
      </details>
      <details>
        <summary>
          {{ t('How to read the agency comparison', '如何理解单位差异') }}
        </summary>
        <p>
          {{
            t(
              'Gini weights each agency’s share by its number of places with a reported education requirement. D compares each agency’s share of qualifying places with its share of all places with known education. Agency boundaries and names change. Neither index estimates personal success.',
              '基尼系数按各单位标明学历的计划数加权。差异指数比较各单位在符合条件名额及全部已知学历名额中的份额。单位名称及划分可能改变，两个指数都不能估计个人录取概率。',
            )
          }}
        </p>
        <p>
          {{
            t(
              'Guangdong includes selection-track sheets when included in the announced total. Only recorded years are selectable. The exam district does not establish workplace. Search by a locality only where it appears in the agency name.',
              '广东公告总数包含选调生时一并计入。只显示已收录的年份，考区不能确定工作地点。地名检索仅匹配单位名称。',
            )
          }}
        </p>
      </details>
      <div class="row controls paging">
        <h3>{{ number(filtered.length) }} {{ t('agencies', '个招录单位') }}</h3>
        <label class="search"
          ><Search :size="15" /><input
            type="search"
            v-model="query"
            :placeholder="
              t('Agency or place, e.g. 深圳', '输入单位或地名，如深圳')
            "
        /></label>
      </div>
      <p class="definition">
        {{
          t(
            'Search filters this list only. Summary figures cover the entire exam.',
            '搜索仅筛选下表，上方统计始终覆盖该场考试。',
          )
        }}
      </p>
      <div class="scroll">
        <table>
          <thead>
            <tr>
              <th>{{ t('Agency', '招录单位') }}</th>
              <th>{{ t('Listings', '职位数') }}</th>
              <th>{{ t('Planned hires', '计划人数') }}</th>
              <th>{{ t('Education stated', '已列学历') }}</th>
              <th>{{ label }}</th>
              <th>{{ t('Share', '占比') }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="r in filtered.slice(0, limit)" :key="r[0]">
              <td>{{ r[0] }}</td>
              <td>{{ number(r[1]) }}</td>
              <td>{{ number(r[2]) }}</td>
              <td>{{ number(r[3]) }}</td>
              <td>{{ r[3] ? number(r[field]) : '—' }}</td>
              <td>{{ percent(r[field], r[3]) }}</td>
            </tr>
          </tbody>
        </table>
      </div>
      <button class="btn" v-if="filtered.length > limit" @click="limit += 80">
        {{ t('Show more', '加载更多') }}
      </button>
      <div class="links">
        <a :href="report.page" target="_blank" rel="noreferrer"
          >{{ t('Official announcement', '招考公告') }} ↗</a
        >
        <a
          v-for="(url, i) in report.files || [report.url]"
          :key="url"
          :href="url"
          target="_blank"
          rel="noreferrer"
          >{{ t('Position workbook', '职位表附件') }}
          {{ report.files?.length > 1 ? i + 1 : '' }} ↗</a
        >
      </div>
    </template>
  </section>
</template>
