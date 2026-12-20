// A single row, updated atomically even when a session begins on an exam page.
const origin = 'https://yuruotao.github.io'
const empty = { visits: 0, college: 0, graduate: 0, civil: 0 }
const headers = {
  'Access-Control-Allow-Origin': origin,
  'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
  'Cache-Control': 'no-store',
  'X-Content-Type-Options': 'nosniff',
  'X-Robots-Tag': 'noindex',
}
const fail = (status) => new Response(null, { status, headers })
const read = 'SELECT visits, college, graduate, civil FROM exam_visits WHERE id = 1'
const update = `INSERT INTO exam_visits (id, visits, college, graduate, civil)
  VALUES (1, ?, ?, ?, ?)
  ON CONFLICT(id) DO UPDATE SET
    visits = visits + excluded.visits,
    college = college + excluded.college,
    graduate = graduate + excluded.graduate,
    civil = civil + excluded.civil
  RETURNING visits, college, graduate, civil`

export default {
  async fetch(request, env) {
    const { pathname, search } = new URL(request.url)
    if ((pathname !== '/visits' && pathname !== '/') || search) return fail(404)
    const h = request.headers
    if (h.has('Origin') && h.get('Origin') !== origin) return fail(403)
    if (request.method === 'OPTIONS') return fail(204)
    if (!['GET', 'POST'].includes(request.method)) return fail(405)
    if (request.method === 'POST' && h.get('Origin') !== origin) return fail(403)
    const count =
      request.method === 'POST' &&
      h.get('DNT') !== '1' &&
      h.get('Sec-GPC') !== '1' &&
      !/bot|crawler|spider|preview|headless|lighthouse|prerender/i.test(h.get('User-Agent') || '')
    try {
      let statement
      if (count) {
        if (!/^text\/plain(?:;|$)/i.test(h.get('Content-Type') || '')) return fail(415)
        if (Number(h.get('Content-Length')) > 24) return fail(413)
        const event = await request.text()
        if (!/^(visits|(?:visits\+)?(?:college|graduate|civil))$/.test(event)) return fail(400)
        const keys = event.split('+')
        statement = env.DB.prepare(update).bind(
          ...Object.keys(empty).map((key) => Number(keys.includes(key))),
        )
      } else {
        statement = env.DB.prepare(read)
      }
      return Response.json((await statement.first()) ?? empty, { headers })
    } catch {
      return fail(503)
    }
  },
}
