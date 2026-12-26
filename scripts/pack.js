import {
  readFileSync as read,
  writeFileSync as write,
  mkdirSync,
} from 'node:fs'
import { gzipSync } from 'node:zlib'
const raw = (p) => read(p, 'utf8'),
  data = (p) => JSON.parse(raw(p)),
  b64 = (p) => read(p).toString('base64')
const ids = Array.from({ length: 10 }, (_, i) => String(i + 1).padStart(2, '0'))
const panel = ids.map((id) => {
  const q = data('research/panel/' + id + '.json')
  if (
    q.id !== id ||
    q.regions.length !== 10 ||
    q.regions.some(
      (r) =>
        r.length !== 6 ||
        r.some(
          (x, j) =>
            !Number.isFinite(x) ||
            x < [-1, -2, -2, 0, 0.05, -1][j] ||
            x > [1, 6, 6, 12, 2, 5][j],
        ),
    ) ||
    q.events.length !== 14 ||
    q.states?.length !== 7 ||
    [...q.events, ...q.states].some((x) => !(x >= 0 && x <= 100)) ||
    raw('research/panel/' + id + '.md').split(/\s+/).length < 650
  )
    throw Error('Invalid ballot ' + id)
  return q
})
const icons = {}
for (const k of 'search maximize minimize layers chevron-down git-fork plus minus scan pen-line skip-back skip-forward x play pause users landmark shield zap arrow-up-right arrow-right arrow-left globe chevron-right check info map-pin earth book-open download clock compass flag map rotate-ccw'.split(
  ' ',
))
  icons[k] = raw('node_modules/lucide-static/icons/' + k + '.svg').replace(
    /<!--.*?-->/gs,
    '',
  )
const payload = {
  papers: Object.fromEntries(
    ['labrador', 'belarus', 'caucasus-aegean'].map((id) => [
      id,
      raw('research/' + id + '.md'),
    ]),
  ),
  briefs: data('research/scenarios.json'),
  panel,
  icons,
  findings: raw('research/findings.md'),
  notes: ids.map(
    (id) =>
      raw('research/panel/' + id + '.md') +
      '\n\n' +
      raw('research/checks/' + id + '.md'),
  ),
  institutions: raw('research/institutions.md'),
  protocol: raw('research/protocol.md'),
}
for (const f of ['countries', 'checks', 'world', 'lakes', 'sources'])
  payload[f] = data('data/' + f + '.json')
const bundle = await Bun.build({
  entrypoints: ['web/app.js'],
  target: 'browser',
  minify: true,
})
if (!bundle.success) throw Error(bundle.logs.join('\n'))
const js =
  'window.DATA="' +
  gzipSync(JSON.stringify(payload)).toString('base64') +
  '";window.WASM="' +
  b64('web/atlas.wasm') +
  '";window.RELIEF="data:image/webp;base64,' +
  b64('web/relief.webp') +
  '";' +
  (await bundle.outputs[0].text())
const font = (name) =>
  b64(
    'node_modules/@fontsource-variable/' +
      name +
      '/files/' +
      name +
      '-latin-wght-normal.woff2',
  )
const css = raw('web/style.css')
  .replace(
    '__SERIF__',
    b64(
      'node_modules/@fontsource-variable/geist-serif/files/geist-serif-latin-full-normal.woff2',
    ),
  )
  .replace('__SANS__', font('geist'))
  .replace('__MONO__', font('geist-mono'))
const notices = [
  'web/Blood-LICENSE.txt',
  ...[
    '@fontsource-variable/geist',
    '@fontsource-variable/geist-mono',
    '@fontsource-variable/geist-serif',
    'lucide-static',
    'topojson-client',
    'fflate',
  ].map((k) => 'node_modules/' + k + '/LICENSE'),
]
  .map((p) => p + '\n' + raw(p))
  .join('\n')
const html = raw('web/index.html')
  .replace('__CSS__', () => css)
  .replace('__JS__', () => js.replace(/<\/script/gi, '<\\/script'))
  .replace(
    '</body>',
    () =>
      '<template id="licenses">' +
      notices.replaceAll('&', '&amp;').replaceAll('<', '&lt;') +
      '</template></body>',
  )
write('index.html', html)
console.log('Portable atlas', html.length, 'bytes')
