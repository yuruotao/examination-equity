// node scripts/export-opportunity.mjs /path/to/output-directory
import { mkdirSync, writeFileSync, copyFileSync } from 'node:fs'
import { join } from 'node:path'
import { datasets, links } from '../src/opportunity.js'
import { annualExports, origin, academy } from '../src/allocations.js'
import { sources } from '../src/analysis.js'

const out = process.argv[2]
if (!out) throw new Error('Provide an output directory')
mkdirSync(out, { recursive: true })
for (const [name, make] of Object.entries({ ...datasets, ...annualExports })) {
  const [head, ...rows] = make()
  const content = [head, ...rows]
    .map((row) =>
      row
        .map((v) => '"' + String(v ?? '').replaceAll('"', '""') + '"')
        .join(','),
    )
    .join('\r\n')
  writeFileSync(join(out, name + '.csv'), '\uFEFF' + content + '\r\n')
  console.log(name, rows.length)
}
writeFileSync(
  join(out, 'sources.json'),
  JSON.stringify(
    {
      ...links,
      origin,
      academy,
      graduates2023: sources.regional[2023].hs,
      graduates2024: sources.regional[2024].hs,
      officialRegistrations2024: sources.college[2024],
    },
    null,
    2,
  ) + '\n',
)
copyFileSync(
  new URL('../OPPORTUNITY.md', import.meta.url),
  join(out, 'README.md'),
)

for (const file of [
  'ALLOCATIONS.md',
  'data/GaokaoCompass-LICENSE.txt',
  'data/Shandong-plans-LICENSE.txt',
]) {
  copyFileSync(
    new URL('../' + file, import.meta.url),
    join(out, file.split('/').at(-1)),
  )
}
