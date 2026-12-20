export const counterUrl =
  import.meta.env?.VITE_COUNTER_URL ||
  'https://examination-equity-visits.balancedhoney2048.chatgpt.site/visits'

const exams = ['college', 'graduate', 'civil']
const fields = ['visits', ...exams]

export function isDashboard(location, review) {
  return (
    !review &&
    location.origin === 'https://yuruotao.github.io' &&
    /^\/examination-equity\/(index\.html)?$/.test(location.pathname)
  )
}

export function validCounts(data) {
  return fields.every(
    (key) => Number.isSafeInteger(data?.[key]) && data[key] >= 0,
  )
}

// Only four flags live in this tab. No URL, filter, visitor ID or timestamp
// is sent. Mark before dispatch so rapid navigation cannot double-submit.
export function createVisitTracker(browser, publish, unavailable) {
  const sent = new Set()
  let latest
  let pending = 0

  function eventFor(page) {
    const keys = exams.includes(page) ? ['visits', page] : ['visits']
    try {
      const storage = browser.sessionStorage
      const fresh = keys.filter(
        (key) => !sent.has(key) && !storage.getItem('ee.count.' + key),
      )
      for (const key of fresh) {
        storage.setItem('ee.count.' + key, '1')
        sent.add(key)
      }
      return fresh.join('+')
    } catch {
      // A browser that blocks tab storage can still read the aggregates.
      return ''
    }
  }

  return async function visit(page) {
    const { navigator } = browser
    if (navigator.doNotTrack === '1' || navigator.globalPrivacyControl) return
    const body = eventFor(page)
    if (!body && (pending || latest)) return
    pending++
    try {
      const response = await browser.fetch(counterUrl, {
        method: body ? 'POST' : 'GET',
        body: body || undefined,
        credentials: 'omit',
        referrerPolicy: 'no-referrer',
        redirect: 'error',
        keepalive: true,
        signal: AbortSignal.timeout(10000),
      })
      if (!response.ok) throw new Error('Counter unavailable')
      const data = await response.json()
      if (!validCounts(data)) throw new Error('Invalid counts')
      // The database only increments. Ignore an older response arriving late.
      if (!latest || fields.every((key) => data[key] >= latest[key])) {
        latest = data
        publish(data)
      }
    } catch {
      // A lost response may follow a committed write. Never replay the POST.
      if (!latest && pending === 1) unavailable()
    } finally {
      pending--
    }
  }
}
