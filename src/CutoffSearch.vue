<script setup>
import { computed, ref, shallowRef, watch } from 'vue'
import { Download, ChevronLeft, ChevronRight, Search } from 'lucide-vue-next'
import { cutoffs, linesFor, cutoffCsv } from './expanded'
import { download, number, names } from './analysis'
import { t, zh } from './i18n'
const region = defineModel('region', { required: true })
const term = ref(''),
  year = ref(''),
  track = ref(''),
  offset = ref(0),
  archive = shallowRef(null),
  error = ref(false)
const pageSize = 25,
  scroll = ref(null)
watch([term, year, track, offset], () => scroll.value?.scrollTo(0, 0))
const years = computed(() =>
  Object.keys(cutoffs[region.value]?.urls || {}).reverse(),
)
watch(
  region,
  async (p, prior, onCleanup) => {
    let stale = false
    onCleanup(() => {
      stale = true
    })
    archive.value = null
    error.value = false
    track.value = ''
    year.value = ''
    offset.value = 0
    if (!cutoffs[p]) return
    try {
      const result = await linesFor(p)
      if (!stale) archive.value = result
    } catch {
      if (!stale) error.value = true
    }
  },
  { immediate: true },
)
watch([term, track, year], () => (offset.value = 0))
const matched = computed(() => {
  const q = term.value.trim()
  const result = (archive.value?.rows ?? []).filter(
    (r) =>
      (!year.value || +year.value === r[0]) &&
      (!track.value || track.value === r[2]) &&
      r[1].includes(q),
  )
  return result.sort(
    (a, b) =>
      Number(b[1] === q) - Number(a[1] === q) || b[0] - a[0] || b[4] - a[4],
  )
})
const visible = computed(() =>
  matched.value.slice(offset.value, offset.value + pageSize),
)
function span(lo, hi) {
  return lo == null ? '—' : number(lo) + (lo === hi ? '' : '–' + number(hi))
}
</script>
<template>
  <div class="research cutoff">
    <div class="fields">
      <label
        >{{ t('Candidate province', '生源省份')
        }}<select v-model="region">
          <option v-for="(_, p) in names" :key="p" :value="p">
            {{ zh ? p : names[p] }}
          </option>
        </select></label
      >
      <label class="grow"
        >{{ t('University', '院校')
        }}<span class="search"
          ><Search :size="15" /><input
            type="search"
            v-model="term"
            :placeholder="
              t('Chinese name, e.g. 山东大学', '输入校名，如山东大学')
            " /></span
      ></label>
      <label
        >{{ t('Year', '年份')
        }}<select v-model="year">
          <option value="">{{ t('All years', '全部年份') }}</option>
          <option v-for="y in years" :key="y">{{ y }}</option>
        </select></label
      >
      <label
        >{{ t('Track', '科类')
        }}<select v-model="track">
          <option value="">{{ t('All tracks', '全部科类') }}</option>
          <option v-for="s in archive?.tracks" :key="s">{{ s }}</option>
        </select></label
      >
    </div>
    <p v-if="!cutoffs[region]">
      {{
        t('No verified tables for this province.', '该省暂无通过核验的表格。')
      }}
    </p>
    <p v-else-if="error">
      {{
        t(
          'The offline table could not be decoded. Open in a recent Chrome, Safari or Firefox.',
          '离线表格解压失败，请使用新版 Chrome、Safari 或 Firefox。',
        )
      }}
    </p>
    <p v-else-if="!archive">
      {{ t('Reading local records…', '正在读取本地数据…') }}
    </p>
    <template v-else>
      <div class="row controls">
        <p>
          <b>{{ number(matched.length) }}</b> {{ t('results', '条记录') }} ·
          {{
            t(
              'Scores and ranks by year, track and batch',
              '按年份、科类和批次列出最低分及位次',
            )
          }}
        </p>
        <button
          class="btn"
          :disabled="!matched.length"
          @click="download(cutoffCsv(region, matched), region + '-cutoffs')"
        >
          <Download :size="15" />CSV
        </button>
      </div>
      <p class="definition">
        {{
          t(
            'Ranges span published group minima. A dash means missing data. Compare within one province, year and track. Cutoffs alone cannot tell us how many students were admitted.',
            '区间显示同一院校不同记录的最低分范围。破折号表示缺测。请在同省、同年、同科类内比较。仅凭最低分无法推算录取人数。',
          )
        }}
      </p>
      <div class="scroll" ref="scroll" v-if="matched.length">
        <table>
          <thead>
            <tr>
              <th>{{ t('University', '院校') }}</th>
              <th>{{ t('Year', '年份') }}</th>
              <th>{{ t('Track', '科类') }}</th>
              <th>{{ t('Batch', '批次') }}</th>
              <th>{{ t('Min. score', '最低分') }}</th>
              <th>{{ t('Rank', '最低位次') }}</th>
              <th>{{ t('Rank coverage', '有位次记录') }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="r in visible" :key="JSON.stringify(r.slice(0, 4))">
              <td>
                <button @click="term = r[1]">{{ r[1] }}</button>
              </td>
              <td>{{ r[0] }}</td>
              <td>{{ r[2] }}</td>
              <td>{{ r[3] }}</td>
              <td>{{ span(r[4], r[5]) }}</td>
              <td>{{ span(r[6], r[7]) }}</td>
              <td>{{ r[9] }} / {{ r[8] }}</td>
            </tr>
          </tbody>
        </table>
      </div>
      <p v-else>
        {{
          t(
            'No records match. Try a shorter name or clear the year.',
            '无匹配数据，可缩短校名或清除年份。',
          )
        }}
      </p>
      <div class="row controls paging">
        <a
          href="https://www.modelscope.cn/datasets/choucisan/Gaokao-Compass-11M"
          target="_blank"
          rel="noreferrer"
          >Gaokao Compass ↗</a
        >
        <div v-if="matched.length" class="row">
          <button
            class="btn"
            :aria-label="t('Previous', '上一页')"
            :disabled="!offset"
            @click="offset -= pageSize"
          >
            <ChevronLeft :size="15" />
          </button>
          {{ offset + 1 }}–{{ offset + visible.length }} /
          {{ number(matched.length) }}
          <button
            class="btn"
            :aria-label="t('Next', '下一页')"
            :disabled="offset + pageSize >= matched.length"
            @click="offset += pageSize"
          >
            <ChevronRight :size="15" />
          </button>
        </div>
      </div>
    </template>
  </div>
</template>
