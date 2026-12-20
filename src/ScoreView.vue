<script setup>
import { ref } from 'vue'
import { cycles, loadYear } from './scoreSource.js'
import ScoreMap from './ScoreMap.vue'
import { t } from './i18n'

defineProps({ regional: Object })
const requested = new URLSearchParams(location.hash.split('?')[1]).get('year')
const year = cycles.includes(requested) ? requested : cycles[0]
const ready = ref(false)
const failed = ref(false)
async function start() {
  failed.value = false
  try {
    await loadYear(year)
    ready.value = true
  } catch {
    failed.value = true
  }
}
start()
</script>
<template>
  <ScoreMap v-if="ready" :regional="regional" />
  <p v-else class="loading-view" role="status">
    <button v-if="failed" class="btn" @click="start">
      {{ t('Retry loading scores', '重新加载分数表') }}
    </button>
    <template v-else>{{
      t('Loading score bands…', '正在加载一分一档…')
    }}</template>
  </p>
</template>
