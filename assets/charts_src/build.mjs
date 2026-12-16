import { createRequire } from 'node:module'
import { readFileSync, writeFileSync, existsSync, realpathSync } from 'node:fs'
import { dirname, basename, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
import { createHash } from 'node:crypto'
import { gzipSync } from 'node:zlib'

const here = dirname(fileURLToPath(import.meta.url))
const moduleDir = resolve(process.env.DECK_CHARTS_NODE_MODULES || join(here, 'node_modules'))
const require = createRequire(join(moduleDir, '..', 'package.json'))
const esbuild = require('esbuild')
const lock = JSON.parse(readFileSync(join(here, 'package-lock.json'), 'utf8'))
if (esbuild.version !== lock.packages['node_modules/esbuild'].version) {
  throw new Error(`Expected locked esbuild version, received ${esbuild.version}`)
}
const shadcnRevision = '3ba91b1cc83e1bbe4ab35a422ff2a694849c5048'
const bundle = 'deck-charts.iife.js'

function locatePackage(input) {
  let dir = dirname(resolve(here, input))
  while (dir !== dirname(dir)) {
    const manifest = join(dir, 'package.json')
    if (existsSync(manifest)) {
      const pkg = JSON.parse(readFileSync(manifest, 'utf8'))
      if (pkg.name && pkg.version) return { dir, pkg }
    }
    dir = dirname(dir)
  }
}

const result = await esbuild.build({
  absWorkingDir: here,
  entryPoints: ['src/deck-charts.jsx'],
  outfile: bundle,
  write: false,
  bundle: true,
  minify: true,
  format: 'iife',
  globalName: 'DeckCharts',
  target: ['chrome100', 'safari16', 'firefox102'],
  define: { 'process.env.NODE_ENV': '"production"' },
  loader: { '.css': 'text' },
  alias: { cn: './src/vendor/cn.js' },
  nodePaths: [moduleDir],
  legalComments: 'inline',
  banner: { js: `/* DeckCharts · shadcn/ui ${shadcnRevision} · see LICENSES.txt */` },
  metafile: true,
})

const locked = new Set(Object.entries(lock.packages).filter(([path]) => path).map(([path, pkg]) => (
  `${path.split('node_modules/').at(-1)}@${pkg.version}`
)))
const modules = new Map()
const mainOutput = result.metafile.outputs[bundle]
for (const [input, details] of Object.entries(mainOutput.inputs)) {
  if (!details.bytesInOutput || !realpathSync(resolve(here, input)).includes('/node_modules/')) continue
  const found = locatePackage(input)
  const identity = `${found.pkg.name}@${found.pkg.version}`
  if (!locked.has(identity)) throw new Error(`Bundle input missing from the package lock: ${identity}`)
  modules.set(identity, found)
}

function notice(heading, content) {
  return `# ${heading}\n\n${content.trim()}\n`
}

const notices = [
  notice(`shadcn/ui @ ${shadcnRevision}`, readFileSync(join(here, 'src/vendor/shadcn-LICENSE.md'), 'utf8')),
]
for (const [identity, { dir, pkg }] of [...modules].sort(([a], [b]) => a.localeCompare(b))) {
  const files = ['LICENSE', 'LICENSE.md', 'LICENSE.txt', 'LICENCE', 'LICENCE.md', 'COPYING', 'NOTICE', 'NOTICE.md']
    .map((name) => join(dir, name)).filter(existsSync)
  if (identity === 'victory-vendor@37.3.6' && !files.length) {
    files.push(join(here, 'src/vendor/victory-vendor-37.3.6-LICENSE.txt'))
  }
  if (!files.length) throw new Error(`Missing upstream license text for ${identity}`)
  const content = files.map((file) => `## ${basename(file)}\n\n${readFileSync(file, 'utf8').trim()}`).join('\n\n')
  notices.push(notice(`${identity} · ${pkg.license}`, content))
}

const output = result.outputFiles[0].contents
writeFileSync(join(here, bundle), output)
writeFileSync(join(here, 'LICENSES.txt'), notices.join('\n---\n\n'))
console.log(JSON.stringify({
  esbuild: esbuild.version,
  bytes: output.length,
  gzip9: gzipSync(output, { level: 9 }).length,
  sha256: createHash('sha256').update(output).digest('hex'),
  modules: [...modules.keys()].sort(),
}, null, 2))
