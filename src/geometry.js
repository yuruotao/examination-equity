import geo from '../data/boundaries.json' with { type: 'json' }
export { geo }
export async function loadCities() {
  return Object.fromEntries(
    Object.entries(geo).map(([key, row]) => [key, row.cities]),
  )
}
