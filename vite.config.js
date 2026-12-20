import { defineConfig } from 'vite'
import { pagesData } from './scripts/pagesData.js'
import vue from '@vitejs/plugin-vue'
import { viteSingleFile } from 'vite-plugin-singlefile'
import { readFileSync } from 'node:fs'
import { isAbsolute, relative, resolve } from 'node:path'

export default defineConfig(({ command, mode }) => {
  const split = mode === 'pages'
  const review = mode === 'review'
  const path = process.env.EXAM_REVIEW_PATH
  if (
    review &&
    (command !== 'build' ||
      !path ||
      !isAbsolute(path) ||
      !relative(process.cwd(), resolve(path)).startsWith('..' + '/'))
  )
    throw new Error(
      'Review builds require a local file outside the project and cannot run on a dev server',
    )
  return {
    base: './',
    build: { outDir: review ? 'dist-review' : 'dist' },
    plugins: [
      vue(),
      pagesData(split),
      !split && viteSingleFile(),
      {
        name: 'offline-review',
        resolveId(id) {
          if (id === 'virtual:exam-review') return '\0virtual:exam-review'
        },
        load(id) {
          if (id !== '\0virtual:exam-review') return
          if (!review) return 'export default null'
          const json = JSON.stringify(
            JSON.parse(readFileSync(path, 'utf8')),
          ).replaceAll('<', '\\u003c')
          return `import { extendArchive } from '/src/scoreSource.js'
            const review = JSON.parse(${JSON.stringify(json)})
            if (review.extra) extendArchive(review.extra)
            export default review`
        },
      },
    ],
  }
})
