<script setup>
import { computed, ref, shallowRef, watch } from 'vue'
import { MapPin, ZoomIn, Undo2 } from 'lucide-vue-next'
import { geo, loadCities } from './geometry.js'
import { zh, t } from './i18n'
const props = defineProps({
  cells: Array,
  region: String,
  caption: String,
  cityCells: Object,
  nationwide: Boolean,
  selectedCity: String,
  managed: Boolean,
})
const emit = defineEmits(['select', 'city', 'zoom'])
const code = {
  黑龙江: 'HL',
  新疆: 'XJ',
  内蒙古: 'NM',
  北京: 'BJ',
  辽宁: 'LN',
  吉林: 'JL',
  青海: 'QH',
  甘肃: 'GS',
  宁夏: 'NX',
  山西: 'SX',
  河北: 'HE',
  天津: 'TJ',
  西藏: 'XZ',
  四川: 'SC',
  陕西: 'SN',
  河南: 'HA',
  山东: 'SD',
  江苏: 'JS',
  重庆: 'CQ',
  湖北: 'HB',
  安徽: 'AH',
  上海: 'SH',
  云南: 'YN',
  贵州: 'GZ',
  湖南: 'HN',
  江西: 'JX',
  浙江: 'ZJ',
  广西: 'GX',
  广东: 'GD',
  福建: 'FJ',
  海南: 'HI',
}
const showLocal = ref(false)
const local = computed(() =>
  props.managed ? !!props.cityCells : showLocal.value,
)
const cities = shallowRef(null)
const failed = ref(false)
async function showCities() {
  failed.value = false
  try {
    cities.value = await loadCities()
  } catch {
    failed.value = true
  }
}
watch(
  local,
  (visible) => {
    if (visible && !cities.value) showCities()
  },
  { immediate: true },
)
function pick(k) {
  if (props.managed) emit('city', k)
  else city.value = k
}
const hover = ref('')
const city = ref('')
const area = computed(() => geo[props.region])
const selected = computed(
  () => props.cells.find((c) => c.key === props.region) || {},
)
const activeCity = computed(() => props.selectedCity || city.value)
const active = computed(
  () => props.cells.find((c) => c.key === hover.value) || selected.value,
)
const cityName = computed(
  () =>
    cities.value?.[props.region]?.find(
      ([k]) => k === (hover.value || city.value),
    )?.[1],
)
watch([() => props.region, local], () => {
  hover.value = ''
  city.value = ''
})
// Direct municipalities use a single census unit. Chongqing's two
// cartographic components must carry the same value across the whole city.
function paths(region) {
  const unit = cities.value[region]
  return props.managed && ['北京', '上海', '天津', '重庆'].includes(region)
    ? [[unit[0][0], region, geo[region].path]]
    : unit
}
const cityPaths = computed(() =>
  props.nationwide
    ? props.cells.flatMap((c) => paths(c.key))
    : paths(props.region),
)
const frame = computed(() => {
  if (!local.value || props.nationwide) return '0 0 760 625'
  const [x, y, w, h] = area.value.inset ? [455, 564, 188, 277] : area.value.box
  const pad = Math.max(w, h) * 0.065
  return [x - pad, y - pad, w + 2 * pad, h + 2 * pad].join(' ')
})
</script>
<template>
  <div class="map-body">
    <div v-if="local && !cities" class="loading-view" role="status">
      <button v-if="failed" class="btn" @click="showCities">
        {{ t('Retry loading map', '重新加载地图') }}
      </button>
      <template v-else>{{
        t('Loading city boundaries…', '正在加载地市边界…')
      }}</template>
    </div>
    <svg
      v-else
      class="map"
      :viewBox="frame"
      role="group"
      :aria-label="caption"
      @mouseleave="hover = ''"
    >
      <template v-if="!local">
        <path
          v-for="key in ['香港', '澳门', '台湾']"
          :key="key"
          class="boundary empty"
          :d="geo[key].path"
        />
        <g
          v-for="c in cells"
          :key="c.key"
          tabindex="0"
          role="button"
          :aria-label="c.title"
          :aria-pressed="region === c.key"
          @click="emit('select', c.key)"
          @keydown.enter="emit('select', c.key)"
          @keydown.space.prevent="emit('select', c.key)"
          @focus="hover = c.key"
          @blur="hover = ''"
          @mouseenter="hover = c.key"
          @mouseleave="hover = ''"
        >
          <path
            :d="geo[c.key].path"
            class="boundary"
            :fill="c.fill"
            :class="{ empty: c.missing }"
          />
          <title>{{ c.title }}</title>
        </g>
        <rect x="648" y="523" width="75" height="96" class="inset" />
        <svg
          x="648"
          y="523"
          width="75"
          height="96"
          viewBox="480 615 158 220"
          @click="emit('select', '海南')"
          @mouseenter="hover = '海南'"
          @mouseleave="hover = ''"
        >
          <path
            :d="geo.海南.offshore"
            class="boundary offshore"
            :fill="cells.find((c) => c.key === '海南').fill"
          />
        </svg>
        <path :d="area.path" class="boundary outline" />
        <path
          v-if="hover && geo[hover]"
          :d="geo[hover].path"
          class="boundary outline hover"
        />
        <g class="labels" aria-hidden="true">
          <path d="M639 381 L665 381" stroke="var(--muted)" fill="none" />
          <text
            v-for="c in cells"
            :key="c.key"
            :x="c.key === '上海' ? 686 : geo[c.key].center[0]"
            :y="geo[c.key].center[1] + 5"
            text-anchor="middle"
            :class="{ small: ['北京', '天津', '河北', '宁夏'].includes(c.key) }"
            :fill="c.key === '上海' ? 'var(--text)' : c.ink"
          >
            {{ zh ? c.key : code[c.key] }}
          </text>
        </g>
      </template>
      <template v-else>
        <g
          v-for="[k, name, path] in cityPaths"
          :key="k"
          tabindex="0"
          role="button"
          :aria-label="cityCells?.[k]?.title || name"
          :aria-disabled="cityCells && !cityCells[k]"
          :aria-pressed="activeCity === k"
          @focus="hover = k"
          @blur="hover = ''"
          @mouseenter="hover = k"
          @mouseleave="hover = ''"
          @click="pick(k)"
          @keydown.enter="pick(k)"
          @keydown.space.prevent="pick(k)"
        >
          <path
            class="boundary city"
            :class="{
              picked: (hover || activeCity) === k,
              empty: cityCells && (!cityCells[k] || cityCells[k].missing),
              nationalCity: nationwide,
            }"
            :d="path"
            :fill="cityCells?.[k]?.fill || selected.fill"
          />
          <title>{{ cityCells?.[k]?.title || name }}</title>
        </g>
        <template v-if="nationwide">
          <path
            v-for="k in ['香港', '澳门', '台湾']"
            :key="k"
            class="boundary empty"
            :d="geo[k].path"
          />
          <path
            v-for="c in cells"
            :key="c.key"
            class="boundary border"
            :d="geo[c.key].path"
          />
          <rect x="648" y="523" width="75" height="96" class="inset" />
          <svg x="648" y="523" width="75" height="96" viewBox="480 615 158 220">
            <path :d="geo.海南.offshore" class="boundary empty" />
          </svg>
        </template>
      </template>
    </svg>
    <div class="tools">
      <strong aria-live="polite"
        ><MapPin :size="15" />{{
          cityCells
            ? cityCells[hover || activeCity]?.title || caption
            : (local && cityName ? cityName + ' · ' : '') + active.title
        }}</strong
      >
      <button
        v-if="!managed || cityCells || selectedCity"
        :aria-pressed="local"
        @click="managed ? emit('zoom') : (showLocal = !local)"
      >
        <component :is="local ? Undo2 : ZoomIn" :size="15" />{{
          local
            ? t('All regions', '返回全国')
            : managed
              ? t('City data', '查看地市')
              : t('City boundaries', '地市边界')
        }}
      </button>
    </div>
    <p v-if="local && !managed" class="footnote">
      {{
        t(
          'City outlines give geographic context. The value is for the whole province.',
          '地市边界仅供定位，数值仍为全省统计。',
        )
      }}
    </p>
  </div>
</template>
<style scoped>
.map-body {
  margin: 6px 0 14px;
}
.map {
  display: block;
  width: 100%;
  aspect-ratio: 760/625;
  max-width: 620px;
  margin: auto;
}
.map g[role],
.offshore {
  cursor: pointer;
  outline: none;
}
.boundary {
  transform: scale(0.1);
  vector-effect: non-scaling-stroke;
  fill-rule: evenodd;
  stroke: var(--paper);
  stroke-width: 0.8px;
  stroke-linejoin: round;
}
.empty,
.inset {
  stroke: var(--line);
  fill: var(--soft);
}
.inset {
  fill: none;
}
.offshore {
  stroke: var(--muted);
  stroke-width: 0.85px;
}
.outline {
  fill: none;
  pointer-events: none;
  stroke: var(--orange);
  stroke-width: 2.3px;
}
.hover {
  stroke: var(--blue);
  stroke-width: 1.9px;
}
.city {
  stroke: color-mix(in srgb, var(--text) 40%, var(--paper));
  stroke-width: 1px;
}
.border {
  fill: none;
  stroke: var(--text);
  opacity: 0.45;
  pointer-events: none;
}
.nationalCity {
  stroke: var(--paper);
  stroke-width: 0.5px;
}
.picked {
  stroke: var(--orange);
  stroke-width: 2.5px;
}
.labels {
  pointer-events: none;
  font-size: 16px;
  font-weight: 650;
}
.small {
  font-size: 12.5px;
}
.tools,
.tools strong,
.tools button {
  display: flex;
  align-items: center;
  gap: 6px;
}
.tools {
  justify-content: space-between;
  flex-wrap: wrap;
  font-size: 13px;
  margin: 8px 0;
}
.tools svg {
  flex: none;
  color: var(--green);
}
.tools button {
  border-radius: 7px;
  background: var(--soft);
  color: var(--green);
  font-weight: 650;
  padding: 5px 9px;
}
.tools button:hover {
  background: var(--line);
}
@media (max-width: 560px) {
  .labels {
    font-size: 19px;
  }
  .tools {
    font-size: 12px;
  }
}
</style>
