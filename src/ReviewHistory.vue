<script setup>
import { computed, ref, watch } from 'vue'
import { Download } from 'lucide-vue-next'
import review from 'virtual:exam-review'
import { t, zh } from './i18n'
import { number, download, names } from './analysis'
import { archive } from './scores'
const region = ref('山东'),
  track = ref('理科'),
  year = ref(2015),
  score = ref(562)
const english = {
  理科: 'Science',
  文科: 'Humanities',
  历史类: 'History',
  物理类: 'Physics',
  综合: 'Combined',
}
const series = (y, k = track.value) => review.bands[y]?.[region.value]?.[k]
const available = computed(() =>
  review.lines.filter((r) => r[1] === region.value),
)
const tracks = computed(() => [
  ...new Set([
    ...available.value.map((r) => r[2]),
    ...Object.keys(review.bands).flatMap((y) =>
      Object.keys(review.bands[y][region.value] || {}),
    ),
  ]),
])
const lines = computed(() =>
  available.value
    .filter((r) => r[2] === track.value)
    .sort((a, b) => b[0] - a[0] || b[4] - a[4]),
)
const years = computed(() =>
  [
    ...new Set([
      ...lines.value.map((r) => r[0]),
      ...Object.keys(review.bands)
        .filter((y) => series(y))
        .map(Number),
    ]),
  ].sort((a, b) => b - a),
)
const points = computed(() => series(year.value)?.[2] || [])
const paperMeta = (y) => review.papers[y]?.[region.value]
const paperId = (y) =>
  paperMeta(y)?.[0] || archive[y]?.[region.value]?.paper || ''
const paper = (y) => {
  const key = paperId(y)
  if (!key) return '—'
  if (key === 'local') return t('Local', '自主命题')
  if (key.includes('混') || key.includes('+')) return t('Mixed', '混合命题')
  return key
}
const at = (y, n) => series(y)?.[2].find(([v]) => v === n)?.[1]
const value = (y, n) => (at(y, n) == null ? '—' : number(at(y, n)))
watch(
  region,
  () => {
    if (!tracks.value.includes(track.value)) track.value = tracks.value[0]
  },
  { flush: 'sync' },
)
watch(
  years,
  (ys) => {
    if (!ys.includes(year.value))
      year.value = ys.find((y) => series(y)) || ys[0]
  },
  { flush: 'sync' },
)
function choose(y, n) {
  year.value = y
  score.value = n
}
function save() {
  download(
    [
      [
        'year',
        'region',
        'track',
        'batch',
        'threshold',
        'line_source_ids',
        'paper',
        'at_or_above',
        'rank_source_id',
      ],
      ...lines.value.map((r) => [
        ...r,
        paperId(r[0]),
        at(r[0], r[4]) ?? '',
        series(r[0])?.[0] ?? '',
      ]),
    ],
    'cutoffs-' + region.value + '-' + track.value,
  )
}
</script>
<template>
  <section id="history" class="panel full research">
    <div class="row controls">
      <h2>
        {{
          t('Historical cutoffs and cumulative counts', '历年批次线与累计人数')
        }}
      </h2>
      <button class="btn" v-if="lines.length" @click="save">
        <Download :size="15" />CSV
      </button>
    </div>
    <p>
      {{
        t(
          'Private review · These purchased tables add cutoffs from 2008–22 and selected score distributions from 2015–23. Coverage varies. See Scores & papers for the main series.',
          '本地核查 · 购入资料包含 2008–2022 年部分批次线和 2015–2023 年部分补充位次表。各地年份不齐，主表请查看「一分一档」。',
        )
      }}
    </p>
    <div class="fields">
      <label
        >{{ t('Region', '省份')
        }}<select v-model="region">
          <option v-for="(n, k) in names" :key="k" :value="k">
            {{ zh ? k : n }}
          </option>
        </select></label
      >
      <label
        >{{ t('Track', '科类')
        }}<select v-model="track">
          <option v-for="k in tracks" :key="k" :value="k">
            {{ zh ? k : english[k] }}
          </option>
        </select></label
      >
      <label
        >{{ t('Year', '年度')
        }}<select v-model="year">
          <option v-for="y in years" :key="y" :value="y">
            {{ y }}{{ series(y) ? ' · ' + t('ranks', '位次') : '' }}
          </option>
        </select></label
      >
      <label
        >{{ t('Minimum score', '分数下限')
        }}<input
          type="number"
          min="0"
          max="900"
          step="1"
          v-model.number="score"
      /></label>
    </div>
    <div class="measures">
      <div>
        <small>{{ t('At or above', '该分及以上人数') }}</small
        ><b>{{ value(year, score) }}</b
        ><small
          >{{ year }} · {{ zh ? region : names[region] }} ·
          {{ zh ? track : english[track] }}</small
        >
      </div>
      <div>
        <small>{{ t('Paper', '试卷') }}</small
        ><b>{{ paper(year) }}</b
        ><small>{{
          paperMeta(year)?.[zh ? 2 : 1] || t('Where recorded', '按已有记录')
        }}</small>
      </div>
      <div>
        <small>{{ t('Listed thresholds', '本年有效分数点') }}</small
        ><b>{{ points.length || '—' }}</b
        ><small v-if="points.length"
          >{{ points.at(-1)[0] }}–{{ points[0][0] }}
          {{ t('points', '分') }}</small
        >
      </div>
      <div>
        <small>{{ t('Years with ranks', '补充位次年份') }}</small
        ><b>{{ years.filter((y) => series(y)).length }}</b
        ><small>{{ t('Within selected track', '当前科类') }}</small>
      </div>
    </div>
    <p>
      {{
        t(
          'Select a cutoff below to look up its cumulative count. A dash indicates missing data. Paper types, subjects and marking rules can change between years.',
          '点击下表分数可查对应累计人数。破折号表示缺失。不同年度的试卷、科类与赋分规则可能不同。',
        )
      }}
    </p>
    <details v-if="points.length">
      <summary>
        {{ year }} ·
        {{ t('Browse all score thresholds', '查看全部补充分数点') }} · #{{
          series(year)[0]
        }}
      </summary>
      <div class="scroll">
        <table>
          <thead>
            <tr>
              <th>{{ t('Minimum score', '分数下限') }}</th>
              <th>{{ t('At or above', '累计人数') }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="[n, v] in points" :key="n">
              <td>
                <button @click="score = n">{{ n }}</button>
              </td>
              <td>{{ number(v) }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </details>
    <div class="scroll" v-if="lines.length">
      <table>
        <thead>
          <tr>
            <th>{{ t('Year', '年度') }}</th>
            <th>{{ t('Batch', '批次') }}</th>
            <th>{{ t('Cutoff', '批次线') }}</th>
            <th>{{ t('At or above', '累计人数') }}</th>
            <th>{{ t('Paper', '试卷') }}</th>
            <th>{{ t('Source ID', '来源编号') }}</th>
          </tr>
        </thead>
        <tbody>
          <tr
            v-for="[y, p, k, b, n, src] in lines"
            :key="y + b"
            :class="{ active: y === year && n === score }"
          >
            <td>{{ y }}</td>
            <td>{{ b }}</td>
            <td>
              <button @click="choose(y, n)">{{ n }} ›</button>
            </td>
            <td>{{ value(y, n) }}</td>
            <td>{{ paper(y) }}</td>
            <td>{{ src }}</td>
          </tr>
        </tbody>
      </table>
    </div>
    <p v-else>
      {{ t('No batch lines for this track.', '该科类无批次线记录。') }}
    </p>
    <details>
      <summary>{{ t('Checks and limits', '核查与局限') }}</summary>
      <div class="links">
        <template v-for="(refs, y) in review.paperRefs" :key="y"
          ><a
            v-for="(url, i) in refs"
            :key="url"
            target="_blank"
            rel="noreferrer"
            :href="url"
            >{{ y }} · {{ t('Paper source', '卷型依据') }} {{ i + 1 }} ↗</a
          ></template
        >
      </div>
      <p>
        {{
          t(
            'Only exact lower endpoints of non-overlapping score bands with consistent cumulative counts appear. Conflicting supplements and keys already in the main series were withheld. A cutoff does not specify seats or admissions. These records have passed internal checks with limited external spot checks. Source numbers refer to the local archive manifest.',
            '只显示区间无重叠、累计人数校验通过的分档下限，不推算合并档内位次。排除来源冲突及主表已有的科类序列。批次线无法说明录取人数和计划数。数据通过内部检查，仅部分经外部抽查。编号对应本地压缩包清单。',
          )
        }}
      </p>
    </details>
  </section>
</template>
<style scoped>
#history input {
  color: inherit;
  font: inherit;
  border: 1px solid var(--line);
  border-radius: 8px;
  padding: 8px 11px;
  background: var(--paper);
  max-width: 100%;
}
#history .scroll {
  max-height: 30rem;
}
#history tr.active {
  font-weight: 700;
  background: color-mix(in srgb, currentColor 9%, transparent);
}
</style>
