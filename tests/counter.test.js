import test from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { DatabaseSync } from 'node:sqlite'
import worker from '../counter/worker.js'

const site = 'https://yuruotao.github.io'
const zeros = { visits: 0, college: 0, graduate: 0, civil: 0 }

function counter(t) {
  const db = new DatabaseSync(':memory:')
  t.after(() => db.close())
  db.exec(
    readFileSync(new URL('../counter/schema.sql', import.meta.url), 'utf8'),
  )
  const DB = {
    prepare(sql) {
      const stmt = db.prepare(sql)
      const bind = (...args) => ({ first: () => stmt.get(...args) })
      return { bind, ...bind() }
    },
  }
  return (body, headers = {}, method = body == null ? 'GET' : 'POST') =>
    worker.fetch(
      new Request('https://example.org/visits', {
        body,
        method,
        headers: { Origin: site, ...headers },
      }),
      { DB },
    )
}
test('a direct link updates both totals and subsequent exams only update their own tally', async (t) => {
  const send = counter(t)
  const response = await send()
  assert.equal(response.headers.get('Access-Control-Allow-Origin'), site)
  assert.equal(response.headers.get('Cache-Control'), 'no-store')
  assert.deepEqual(await response.json(), zeros)
  assert.deepEqual(await (await send('visits+graduate')).json(), {
    ...zeros,
    visits: 1,
    graduate: 1,
  })
  await send('civil')
  await send('college')
  await send('visits')
  assert.deepEqual(await (await send()).json(), {
    visits: 2,
    college: 1,
    graduate: 1,
    civil: 1,
  })
})

test('counter declines other origins, invalid events, opt-outs and bots', async (t) => {
  const send = counter(t)
  assert.equal(
    (await send('visits', { Origin: 'https://example.org' })).status,
    403,
  )
  assert.equal((await send('visits', { Origin: '' })).status, 403)
  assert.equal((await send(null, {}, 'DELETE')).status, 405)
  assert.equal(
    (await send('visits', { 'Content-Type': 'application/json' })).status,
    415,
  )
  for (const body of [
    'visits+visits',
    'college+civil',
    'reset',
    '1',
    'visits+__proto__',
  ])
    assert.equal((await send(body)).status, 400)
  for (const h of [
    { DNT: '1' },
    { 'Sec-GPC': '1' },
    { 'User-Agent': 'crawler' },
    { 'User-Agent': 'HeadlessChrome' },
  ])
    await send('visits+college', h)
  assert.deepEqual(await (await send()).json(), zeros)
})
