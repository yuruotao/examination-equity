import base from '../data/allocations.json' with { type: 'json' }
import { supplement } from './reports.js'
export { graduates, graduateLinks } from './reports.js'
export const archive = supplement(base)
