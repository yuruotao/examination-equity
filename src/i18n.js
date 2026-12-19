import { ref, computed } from 'vue'
export function get(key) {
  try {
    return localStorage.getItem('ee.' + key)
  } catch {
    return null
  }
}
export function set(key, value) {
  try {
    localStorage.setItem('ee.' + key, value)
  } catch {}
}
export const zh = ref(get('lang') === 'zh')
export const t = (en, cn) => (zh.value ? cn : en)
export const labels = computed(() => ({
  overview: t('Overview', '总览'),
  college: t('College', '高考'),
  graduate: t('Graduate', '考研'),
  civil: t('Civil service', '国考'),
}))
export const titles = computed(() => ({
  college: t('College entrance', '普通高考'),
  graduate: t('Graduate entrance', '硕士研究生招生考试'),
  civil: t('Civil service', '国家公务员考试'),
}))
export const measure = (k) =>
  k === 'civil'
    ? t('Written attendees', '公共科目笔试实考人数')
    : t('Registrations', '报名人数')
export const scale = (n) =>
  zh.value ? n / 10000 + '万' : (n / 1e6).toFixed(2) + 'M'
