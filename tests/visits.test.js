import assert from 'node:assert/strict'
import test from 'node:test'
import { createVisitTracker, isDashboard, validCounts } from '../src/visits.js'

function harness() {
  const memory = new Map()
  const calls = []
  const data = { visits: 0, college: 0, graduate: 0, civil: 0 }
  const updates = []
  const browser = {
    navigator: {},
    sessionStorage: {
      getItem: (k) => memory.get(k),
      setItem: (k, v) => memory.set(k, v),
    },
    async fetch(url, options) {
      calls.push(options)
      if (options.body) for (const k of options.body.split('+')) data[k]++
      return Response.json(data)
    },
  }
  const make = () =>
    createVisitTracker(
      browser,
      (data) => updates.push(data),
      () => updates.push('unavailable'),
    )
  return { browser, calls, updates, make }
}
test('counts each session and each exam once, across navigation and reloads', async () => {
  const { calls, updates, make } = harness()
  const visit = make()
  for (const k of [
    'overview',
    'college',
    'college',
    'overview',
    'graduate',
    'civil',
    'college',
  ])
    await visit(k)
  await make()('graduate')
  assert.deepEqual(
    calls.map((c) => c.body),
    ['visits', 'college', 'graduate', 'civil', undefined],
  )
  assert.equal(calls.at(-1).method, 'GET')
  assert.ok(
    calls.every(
      (c) => c.credentials === 'omit' && c.referrerPolicy === 'no-referrer',
    ),
  )
  assert.deepEqual(updates.at(-1), {
    visits: 1,
    college: 1,
    graduate: 1,
    civil: 1,
  })
})
test('direct entry records both counters, with no duplicate while loading', async () => {
  const { calls, make } = harness()
  const visit = make()
  await Promise.all([visit('graduate'), visit('graduate'), visit('civil')])
  assert.deepEqual(
    calls.map((c) => c.body),
    ['visits+graduate', 'civil'],
  )
})
test('an older response arriving late cannot roll the totals back', async () => {
  const { browser, make, updates } = harness()
  const resolve = []
  browser.fetch = () => new Promise((done) => resolve.push(done))
  const visit = make()
  const done = Promise.all([visit('overview'), visit('civil')])
  const counts = { visits: 1, college: 0, graduate: 0, civil: 1 }
  resolve[1](Response.json(counts))
  await new Promise(setImmediate)
  resolve[0](Response.json({ ...counts, civil: 0 }))
  await done
  assert.deepEqual(updates, [counts])
})
test('privacy signals suppress requests, blocked storage allows reads only', async () => {
  const { browser, calls, make } = harness()
  browser.navigator.doNotTrack = '1'
  await make()('college')
  browser.navigator = { globalPrivacyControl: true }
  await make()('graduate')
  assert.equal(calls.length, 0)
  browser.navigator = {}
  Object.defineProperty(browser, 'sessionStorage', {
    get() {
      throw Error('blocked')
    },
  })
  await make()('civil')
  assert.deepEqual(
    calls.map((c) => c.method),
    ['GET'],
  )
})
test('missing or invalid data cannot turn into zeros or replay a write', async () => {
  const { browser, updates, make } = harness()
  const calls = []
  browser.fetch = async (_, options) => {
    calls.push(options.method)
    return Response.json({ visits: 2 })
  }
  const visit = make()
  await visit('college')
  await visit('college')
  assert.deepEqual(calls, ['POST', 'GET'])
  assert.deepEqual(updates, ['unavailable', 'unavailable'])
  assert.equal(
    validCounts({ visits: 0, graduate: 0, college: 0, civil: -1 }),
    false,
  )
})
test('only the public project can record visits', () => {
  const site = 'https://yuruotao.github.io/'
  const project = new URL(site + 'examination-equity/#/graduate')
  assert.equal(isDashboard(project, false), true)
  assert.equal(isDashboard(project, true), false)
  for (const url of [
    site,
    site + 'other/',
    site + 'examination-equity2/',
    'file:///index.html',
    'http://localhost:5173/examination-equity/',
  ])
    assert.equal(isDashboard(new URL(url), false), false)
})
