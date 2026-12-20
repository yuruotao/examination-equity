<script setup>
import { computed, ref, watch } from 'vue'
import { Download, ArrowLeft } from 'lucide-vue-next'
import { t, zh } from './i18n'
import { number, download } from './analysis'
import {
  listSource,
  breakdown,
  municipal,
  yearsFor,
  shandongCsv,
} from './shandong'

const list = ref(''),
  year = ref('2027'),
  field = ref(1)
const years = computed(() => yearsFor(list.value))
watch(
  list,
  () => {
    year.value = years.value[0]
  },
  { flush: 'sync' },
)
const result = computed(() => breakdown(list.value, year.value, field.value))
const names = Object.fromEntries(
  "济南:Jinan 青岛:Qingdao 淄博:Zibo 枣庄:Zaozhuang 东营:Dongying 烟台:Yantai 潍坊:Weifang 济宁:Jining 泰安:Tai'an 威海:Weihai 日照:Rizhao 临沂:Linyi 德州:Dezhou 聊城:Liaocheng 滨州:Binzhou 菏泽:Heze"
    .split(' ')
    .map((x) => x.split(':')),
)
const label = (c) =>
  c === '省直' ? t('Provincial agencies', '省直机关') : zh.value ? c : names[c]
const criteria = computed(() => [
  t('Bachelor’s accepted', '学历允许本科'),
  t('Graduate degree required', '限研究生'),
  t('Men only', '限男性'),
  t('Women only', '限女性'),
  t('No sex restriction', '性别不限'),
  t('Recent graduates or specified class', '限应届或指定毕业届别'),
  t('No residence restriction', '户籍或生源地不限'),
  t('No minimum service', '基层工作年限不限'),
  t('No political affiliation requirement', '政治面貌不限'),
  t('No target group restriction', '招录对象不限'),
])
const pct = (x) => (x == null ? '—' : (x * 100).toFixed(2) + '%')
const average = computed(() => result.value.count / result.value.total)
const maximum = computed(() => result.value.ranked[0].share || 1)
const overview = ref(null)
function move(city) {
  list.value = city
  overview.value.scrollIntoView({ block: 'start' })
}
</script>
<template>
  <div id="shandong" ref="overview">
    <div class="row controls">
      <h3>
        {{
          list
            ? t('Workplaces in the selected list', '职位表内工作地点')
            : t('All 16 municipal lists', '全省 16 市职位表')
        }}
      </h3>
      <button class="btn" v-if="list" @click="move('')">
        <ArrowLeft :size="15" />{{ t('All cities', '返回各市') }}
      </button>
      <button
        class="btn"
        @click="
          download(
            shandongCsv(list, year),
            'Shandong-' + year + '-' + (list || 'cities'),
          )
        "
      >
        <Download :size="15" /> CSV
      </button>
    </div>
    <div class="fields">
      <label
        >{{ t('Recruitment list', '职位表归属') }}
        <select v-model="list">
          <option value="">{{ t('Compare cities', '市际比较') }}</option>
          <option v-for="c in [...municipal, '省直']" :key="c" :value="c">
            {{ label(c) }}
          </option>
        </select>
      </label>
      <label
        >{{ t('Year', '年度')
        }}<select v-model="year">
          <option v-for="y in years" :key="y">{{ y }}</option>
        </select></label
      >
      <label
        >{{ t('Eligibility criterion', '资格条件')
        }}<select v-model="field">
          <option v-for="(name, i) in criteria" :value="i" :key="i">
            {{ name }}
          </option>
        </select></label
      >
    </div>
    <div class="measures" aria-live="polite">
      <div>
        <small>{{ t('Initial places', '原计划人数') }}</small
        ><b>{{ number(result.total) }}</b
        ><small
          >{{ number(result.listings) }} {{ t('positions', '个职位') }}</small
        >
      </div>
      <div>
        <small>{{ criteria[field] }}</small
        ><b>{{ pct(average) }}</b
        ><small>{{ number(result.count) }} / {{ number(result.total) }}</small>
      </div>
      <div>
        <small>{{ t('Weighted Gini', '加权基尼') }}</small
        ><b>{{ result.gini?.toFixed(3) ?? '—' }}</b
        ><small
          >{{ result.matched }}
          {{ list ? t('workplaces', '个工作地点') : t('cities', '市') }}</small
        >
      </div>
      <div>
        <small>{{ t('Dissimilarity D', '差异指数 D') }}</small
        ><b>{{ pct(result.d) }}</b
        ><small>{{
          list
            ? t('Within this list', '表内地点之间')
            : t('Across cities', '市际差异')
        }}</small>
      </div>
    </div>
    <p v-if="!list">
      {{
        t(
          'Select a city to explore its workplaces. The comparison excludes 392 provincial places and 21 special local-talent places. Only Yantai also has 2025 and 2026 data.',
          '点击市名查看工作地点。市际比较不含省直 392 人及优秀本土人才专项 21 人。目前仅烟台另有 2025 和 2026 年数据。',
        )
      }}
    </p>
    <p v-else>
      {{
        t(
          'Names follow the workplace field. A city-wide label can coexist with district labels. Provincial positions stay in their own list.',
          '沿用原表工作地点，可能同时包含市级和区县级地名。省直职位单独统计。',
        )
      }}
    </p>
    <p class="definition" v-if="result.count">
      {{
        t(
          'The line marks the overall share. A value of 1× equals that share.',
          '竖线标记整体占比。相对值 1 倍表示与整体占比相同。',
        )
      }}
    </p>
    <p v-else class="notice">
      {{
        t(
          'No places match this condition. There is no basis for a relative share or either index.',
          '没有名额符合所选条件，无法计算相对值与两项指数。',
        )
      }}
    </p>
    <div class="scroll">
      <table>
        <thead>
          <tr>
            <th>{{ list ? t('Workplace', '工作地点') : t('City', '地市') }}</th>
            <th>{{ t('Matching / total', '符合 / 计划') }}</th>
            <th>{{ t('Share', '占比') }}</th>
            <th>{{ t('Relative', '相对值') }}</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="r in result.ranked" :key="r.name">
            <td>
              <span class="sd-rank">{{ r.rank }}</span
              ><button v-if="!list" @click="move(r.name)">
                {{ label(r.name) }} ›</button
              ><span v-else>{{ r.name }}</span>
            </td>
            <td>{{ number(r.count) }} / {{ number(r.places) }}</td>
            <td>
              <div class="sd-bar">
                <span aria-hidden="true" v-if="result.count"
                  ><i :style="{ width: pct(r.share / maximum) }"></i
                  ><em :style="{ left: pct(average / maximum) }"></em></span
                ><strong>{{ pct(r.share) }}</strong>
              </div>
            </td>
            <td>
              {{
                r.concentration == null ? '—' : r.concentration.toFixed(2) + '×'
              }}
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <p class="definition">
      {{
        t(
          'Each figure counts places in the initial announcement. A position can have several conditions. These shares describe eligibility rules and cannot predict individual hiring chances.',
          '各项均按初始计划人数加权。同一职位可有多项限制。指标衡量资格条件的分布差异，不能推算个人录用概率。',
        )
      }}
    </p>
    <details>
      <summary>{{ t('Methods and sources', '计算方法与数据来源') }}</summary>
      <p>
        {{
          t(
            'Gini compares the spread of local shares, weighted by planned places. D compares the geographic distribution of matching places with that of all places. Zero counts remain in the calculation. Later revisions are excluded.',
            '基尼系数按计划人数加权，衡量各地占比的离散程度。差异指数比较符合条件的名额与所有计划名额的地域分布。零值纳入计算。后续核减另计。',
          )
        }}
      </p>
      <p>
        {{
          t(
            'Six city files are government spreadsheets linked through 公考雷达. Links to those copies are marked below. Original announcement links may be unavailable.',
            '其中六市使用公考雷达公告所附的政府职位表，已标注副本。部分招考单位原公告链接可能失效。',
          )
        }}
      </p>
      <div class="links" v-for="c in list ? [list] : municipal" :key="c">
        <b>{{ label(c) }}</b>
        <a :href="listSource(c, year).page" target="_blank" rel="noreferrer"
          >{{ t('Announcement', '招考公告') }} ↗</a
        >
        <a :href="listSource(c, year).url" target="_blank" rel="noreferrer"
          >{{
            listSource(c, year).copy
              ? t('Workbook · copy', '职位表 · 副本')
              : t('Workbook', '职位表')
          }}
          ↗</a
        >
      </div>
    </details>
  </div>
</template>
<style scoped>
#shandong {
  scroll-margin-top: 95px;
}
#shandong .scroll {
  max-height: min(65vh, 600px);
}
#shandong th:nth-child(2) {
  text-align: right;
}
#shandong td:first-child button {
  display: inline-flex;
}
#shandong td:first-child {
  white-space: nowrap;
}
#shandong td:nth-child(3) {
  width: 46%;
}
#shandong td {
  padding-block: 10px;
}
.sd-bar strong {
  font-weight: 500;
  min-width: 65px;
  text-align: right;
}
.sd-rank {
  display: inline-block;
  min-width: 2.1em;
  color: var(--muted);
  font-size: 12px;
}
.sd-bar {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 16px;
}
.sd-bar span {
  position: relative;
  flex: 1;
  min-width: 80px;
  background: var(--soft);
  height: 8px;
  border-radius: 2px;
}
.sd-bar i {
  display: block;
  background: var(--green);
  height: 100%;
  border-radius: 2px;
}
.sd-bar em {
  position: absolute;
  width: 2px;
  height: 16px;
  top: -4px;
  background: var(--orange);
}
@media (max-width: 650px) {
  .sd-bar {
    flex-direction: column-reverse;
    align-items: end;
    gap: 6px;
  }
  .sd-bar span {
    flex: none;
    min-width: 0;
    width: 68px;
  }
  #shandong :is(th, td) {
    padding-inline: 5px;
    font-size: 12px;
  }
  .sd-rank {
    min-width: 1.6em;
  }
}
</style>
