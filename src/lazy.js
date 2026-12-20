import { defineAsyncComponent, h } from 'vue'
import { t } from './i18n'

const loading = {
  setup: () => () =>
    h(
      'p',
      { class: 'loading-view', role: 'status' },
      t('Loading data…', '数据加载中…'),
    ),
}
const failure = {
  setup: () => () =>
    h('p', { class: 'loading-view', role: 'alert' }, [
      t('This view could not load. ', '数据加载失败。'),
      h(
        'button',
        { class: 'btn', onClick: () => location.reload() },
        t('Reload page', '重新加载页面'),
      ),
    ]),
}

export function lazy(loader) {
  return defineAsyncComponent({
    loader,
    delay: 140,
    loadingComponent: loading,
    errorComponent: failure,
    onError(error, retry, fail, attempts) {
      if (attempts === 1) setTimeout(retry, 500)
      else fail()
    },
  })
}
