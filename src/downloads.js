// Request only the collection the reader chose. The two complete archive
// downloads intentionally hydrate all of their partitions before exporting.
export async function table(kind) {
  if (kind === 'scores') {
    const { allScores, cycles, loadYear } = await import('./scores.js')
    await Promise.all(cycles.map(loadYear))
    return { rows: allScores(), filename: 'gaokao-scores' }
  }
  if (kind === 'disciplines')
    return {
      rows: (await import('./disciplines.js')).disciplineCsv(),
      filename: kind,
    }
  if (kind === 'civil-local') {
    const [{ loadProvince, local }, { localCsv }] = await Promise.all([
      import('./regionSource.js'),
      import('./expanded.js'),
    ])
    await Promise.all(Object.keys(local).map(loadProvince))
    return { rows: localCsv(), filename: kind }
  }
  if (kind === 'graduate-major-scores')
    return {
      rows: (await import('./majorScores.js')).majorCsv(),
      filename: kind,
    }
  if (kind === 'graduate-programmes')
    return {
      rows: (await import('./programmes.js')).programmesCsv(),
      filename: kind,
    }
  if (kind.startsWith('graduate-pku-')) {
    const { pkuCsv, pkuIndices } = await import('./pku.js')
    return {
      rows: kind.endsWith('plans') ? pkuCsv() : pkuIndices(),
      filename: kind,
    }
  }
  if (kind.startsWith('civil-shandong')) {
    const { shandongCsv, shandongIndices } = await import('./shandong.js')
    return {
      rows: kind.endsWith('indices') ? shandongIndices() : shandongCsv(),
      filename: kind,
    }
  }
  if (kind === 'graduate-regions' || kind.startsWith('civil-')) {
    const { areaCsv, fineCsv } = await import('./geography.js')
    const rows =
      kind === 'civil-districts'
        ? fineCsv()
        : areaCsv(
            kind.split('-')[0],
            kind === 'civil-cities' ? 'city' : 'province',
          )
    return { rows, filename: kind }
  }
  const filename = 'gaokao-' + kind
  const { datasets } = await import('./opportunity.js')
  if (Object.hasOwn(datasets, kind)) return { rows: datasets[kind](), filename }
  const { planExports } = await import('./plans.js')
  if (Object.hasOwn(planExports, kind))
    return { rows: planExports[kind](), filename }
  const { reportExports } = await import('./reports.js')
  return { rows: reportExports[kind](), filename }
}
