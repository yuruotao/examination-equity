// Restrict both parts of the comparison to posts with an education field.
// Lorenz trapezoids avoid a quadratic pairwise pass over several thousand agencies.
export function agencyStats(rows, field = 4) {
  const sum = (i) => rows.reduce((n, r) => n + r[i], 0)
  const base = sum(3),
    count = sum(field)
  const valid = rows
    .filter((r) => r[3] > 0)
    .sort((a, b) => a[field] / a[3] - b[field] / b[3])
  let running = 0,
    area = 0,
    d = 0
  if (count > 0)
    for (const r of valid) {
      const w = r[3] / base,
        share = r[field] / count
      area += w * (2 * running + share)
      running += share
      d += Math.abs(share - w) / 2
    }
  const defined = count > 0 && valid.length > 1
  return {
    total: sum(2),
    listings: sum(1),
    base,
    count,
    matched: valid.length,
    gini: defined ? Math.max(0, 1 - area) : null,
    d: defined ? d : null,
  }
}
