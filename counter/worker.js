// Deploy separately with an empty D1 database bound as DB. No browser identifiers.
const origin = 'https://yuruotao.github.io'
export default {
  async fetch(request, env) {
    const h = request.headers
    const headers = {
      'Access-Control-Allow-Origin': origin,
      'Cache-Control': 'no-store',
    }
    if (h.get('Origin') !== origin) return new Response(null, { status: 403 })
    if (!['GET', 'POST'].includes(request.method))
      return new Response(null, { status: 405 })
    const count =
      request.method === 'POST' &&
      h.get('DNT') !== '1' &&
      h.get('Sec-GPC') !== '1' &&
      !/bot|crawler|spider|preview|headless/i.test(h.get('User-Agent') || '')
    const statement = count
      ? 'UPDATE totals SET visits=visits+1 WHERE id=1 RETURNING visits'
      : 'SELECT visits FROM totals WHERE id=1'
    const row = await env.DB.prepare(statement).first()
    return Response.json({ visits: row.visits }, { headers })
  },
}
