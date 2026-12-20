// Verify both CORS responses without incrementing the public counter.
import assert from 'node:assert/strict'
import { counterUrl, validCounts } from '../src/visits.js'
const origin = 'https://yuruotao.github.io'
for (const method of ['GET', 'POST']) {
  const response = await fetch(process.env.VITE_COUNTER_URL || counterUrl, {
    method,
    headers: {
      Origin: origin,
      DNT: '1',
      'User-Agent': 'Examination-Equity-Preview',
    },
    body: method === 'POST' ? 'visits+college' : undefined,
    signal: AbortSignal.timeout(15000),
    redirect: 'error',
  })
  assert.equal(
    response.status,
    200,
    method + ' counter status ' + response.status,
  )
  assert.equal(
    response.headers.get('access-control-allow-origin'),
    origin,
    method + ' counter CORS',
  )
  assert.ok(validCounts(await response.json()), method + ' counter fields')
  console.log(method + ' returned all four counts')
}
