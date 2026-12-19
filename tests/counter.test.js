import test from 'node:test'
import assert from 'node:assert/strict'
import worker from '../counter/worker.js'
test('counter declines other origins and skips privacy signals and bots', async () => {
  let visits = 0
  const env = {
    DB: {
      prepare: (q) => ({
        first: async () => ({
          visits: q.startsWith('UPDATE') ? ++visits : visits,
        }),
      }),
    },
  }
  const send = (headers = {}, method = 'POST') =>
    worker.fetch(
      new Request('https://example.org/', {
        method,
        headers: { Origin: 'https://yuruotao.github.io', ...headers },
      }),
      env,
    )
  assert.equal((await send({ Origin: 'https://example.org' })).status, 403)
  await send({ DNT: '1' })
  await send({ 'Sec-GPC': '1' })
  await send({ 'User-Agent': 'crawler' })
  assert.equal(visits, 0)
  await send()
  assert.deepEqual(await (await send({}, 'GET')).json(), { visits: 1 })
})
