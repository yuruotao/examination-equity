import { shandongCsv, shandongIndices } from './shandong.js'
import { localCsv } from './expanded.js'
import { majorCsv } from './majorScores.js'
import { areaCsv, fineCsv } from './geography.js'
import { programmesCsv } from './programmes.js'
export * from './geography.js'
export * from './programmes.js'
import { pkuCsv, pkuIndices } from './pku.js'
export const researchDownloads = {
  'graduate-pku-plans': () => pkuCsv(),
  'graduate-pku-indices': pkuIndices,
  'civil-shandong': () => shandongCsv(),
  'civil-shandong-indices': shandongIndices,
  'civil-local': () => localCsv(),
  'civil-provinces': () => areaCsv('civil'),
  'civil-cities': () => areaCsv('civil', 'city'),
  'civil-districts': fineCsv,
  'graduate-regions': () => areaCsv('graduate'),
  'graduate-major-scores': majorCsv,
  'graduate-programmes': () => programmesCsv(),
}
