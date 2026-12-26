import { merge, feature } from 'topojson-client'
import { fronts, frontLine } from './fronts'
import { events } from './events'
export const successors = {
  UST: 'Russia–Belarus Union',
  SCT: 'Scotland',
  QUE: 'Québec',
  BOU: 'Bougainville',
  CAT: 'Catalonia',
  SOL: 'Somaliland',
  FER: 'Far Eastern Republic',
  EAF: 'East African Federation',
  AES: 'Sahel Federation',
  EUR: 'European Federation',
  KUN: 'Korean Union',
  GRL: 'Greenland',
  NCL: 'New Caledonia',
  CAB: 'Cabinda',
  KRD: 'Iraqi Kurdistan',
}
export const baseOf = {
  UST: 'RUS+BLR',
  SCT: 'GBR',
  QUE: 'CAN',
  BOU: 'PNG',
  SOL: 'SOM',
  CAT: 'ESP',
  FER: 'RUS',
  CAB: 'AGO',
  KRD: 'IRQ',
  EAF: 'KEN+TZA+RWA+UGA',
  AES: 'MLI+NER+BFA',
  EUR: 'DEU+FRA+ITA+NLD+BEL+LUX',
  KUN: 'KOR+PRK',
}
export const political = [
  '#b79c72',
  '#699f9c',
  '#b37f6f',
  '#8c9c70',
  '#9889a6',
  '#6c96b5',
  '#bda569',
  '#ba8982',
  '#86a892',
  '#7c88ab',
  '#c39764',
]
const colors = {
  CAN: '#c5846e',
  USA: '#6f99bf',
  MEX: '#c1a567',
  BRA: '#7eab83',
  ARG: '#7ba4be',
  CHL: '#c79a70',
  COL: '#d5ae69',
  PER: '#c88973',
  BOL: '#9d91af',
  VEN: '#8dabac',
  GRL: '#94afa9',
  RUS: '#a48287',
  CHN: '#c88067',
  MNG: '#bdac7f',
  AUS: '#bc966a',
  IND: '#d8aa65',
  KAZ: '#8eaa9b',
  IDN: '#a988b2',
  JPN: '#b990ad',
  NZL: '#79a39d',
  ZAF: '#729ab7',
  COD: '#729b8c',
  EGY: '#c7a066',
  LBY: '#9aa97e',
  DZA: '#b58a6c',
  SAU: '#83a992',
  IRN: '#aa8ba4',
  PAK: '#7aa291',
  GBR: '#ae8292',
  ESP: '#c5a163',
  FRA: '#779cba',
  DEU: '#9fa477',
  TUR: '#c7876d',
  UKR: '#c9ac6f',
  FIN: '#85aaaf',
  SWE: '#c4ab75',
  NOR: '#708fb2',
  SDN: '#bf836e',
  NGA: '#7ca49e',
  QUE: '#8caecb',
  FER: '#869caa',
  EAF: '#c69863',
  AES: '#ba9c65',
  EUR: '#739abc',
  SCT: '#82b0ad',
  TWN: '#80b9b5',
  BOU: '#f4c881',
  SOL: '#d6b57a',
  KUN: '#ccac73',
  ATA: '#577179',
}
const labels = [
  ['CAN', -111, 58, 13],
  ['USA', -99, 39, 12, 'United States'],
  ['MEX', -102, 23, 10],
  ['BRA', -51, -11, 14],
  ['ARG', -65, -39, 10, 'Argentina', -68],
  ['COL', -73, 4, 8],
  ['PER', -75, -10, 9],
  ['VEN', -66, 7, 8],
  ['BOL', -64, -17, 8],
  ['CHL', -72, -32, 8, 'Chile', -81],
  ['GRL', -42, 76, 9],
  ['RUS', 77, 62, 16, 'Russia'],
  ['CHN', 102, 35, 15],
  ['IND', 79, 18, 11],
  ['MNG', 103, 47, 10],
  ['KAZ', 67, 48, 10],
  ['IRN', 54, 32, 10],
  ['TUR', 35, 39, 9, 'Türkiye'],
  ['SAU', 45, 23, 9, 'Saudi Arabia'],
  ['AUS', 134, -25, 14],
  ['NZL', 173, -43, 8, 'New Zealand', -45],
  ['JPN', 142, 38, 9, 'Japan', -55],
  ['IDN', 118, -5, 10],
  ['THA', 101, 16, 7],
  ['PAK', 68, 29, 8],
  ['ETH', 40, 8, 8],
  ['DZA', 2, 28, 9],
  ['LBY', 17, 27, 9],
  ['EGY', 30, 26, 8],
  ['NGA', 8, 9, 8],
  ['COD', 23, -4, 9, 'D.R. Congo'],
  ['ZAF', 24, -29, 9, 'South Africa'],
  ['AGO', 17, -13, 8],
  ['SDN', 30, 15, 8],
  ['UKR', 32, 49, 8],
  ['FRA', 2, 46, 8],
  ['ESP', -4, 40, 8, 'Spain'],
  ['SWE', 16, 63, 8, 'Sweden', -68],
  ['GBR', -3, 53, 8, 'U.K.'],
  ['QUE', -71, 56, 9],
  ['FER', 128, 61, 12, 'Far East'],
  ['EAF', 35, -3, 9, 'East Africa'],
  ['AES', 1, 19, 9, 'Sahel'],
  ['EUR', 9, 46, 8, 'Europe'],
  ['MLI', -3, 17, 8],
  ['NER', 10, 17, 8],
  ['KEN', 39, -1, 8],
  ['TZA', 35, -6, 7],
  ['DEU', 10, 51, 8, 'Germany'],
  ['BWA', 24, -22, 7],
  ['SCT', -4, 57, 7],
  ['KUN', 127, 38, 8, 'Korea'],
]
const seas = [
  [-141, 4, 'Pacific Ocean'],
  [-31, 26, 'North Atlantic'],
  [-18, -27, 'South Atlantic'],
  [78, -23, 'Indian Ocean'],
  [151, 16, 'Pacific Ocean'],
  [0, 83, 'Arctic Ocean'],
]
const proj = (lon, lat) => [
  180 + lon * (1 - 0.29 * (lat / 90) ** 2),
  96 - lat * 1.1,
]
const clamp = (n, min, max) => Math.max(min, Math.min(n, max))
const pal = ['#577999', '#528e9e', '#75ab9b', '#ccbd7e', '#da935c', '#d5634d']
export const breaks = [
  [1e6, 1e7, 5e7, 1e8, 5e8],
  [1e10, 1e11, 1e12, 5e12, 2e13],
  [1e8, 1e9, 1e10, 1e11, 5e11],
  [10, 100, 500, 1000, 5000],
]
export const ramp = pal
  .map((c) => '<span class="swatch" style="background:' + c + '"></span>')
  .join('')
function shape(rings) {
  const a = new Path2D()
  for (const r of rings) {
    if (!r.length) continue
    r.forEach(([x, y], j) => a[j ? 'lineTo' : 'moveTo'](...proj(x, y)))
    a.closePath()
  }
  return a
}
function geom(g) {
  return shape(g.type === 'Polygon' ? g.coordinates : g.coordinates.flat())
}
export function geography(world, lakes, relief, names, forecast, handlers) {
  const cv = document.querySelector('#geo'),
    ctx = cv.getContext('2d'),
    places = world.objects.world.geometries
  // Split only existing Natural Earth polygon parts. Preserve the original indices
  // of all other source areas for session edits. The Belle Isle Strait is the gap.
  const nl = places.find((g) => g.properties[3] === 'CA-NL')
  if (nl) {
    const parts = feature(world, nl).geometry.coordinates
    const north = parts.map((p) => Math.max(...p[0].map((x) => x[1])) > 52)
    const lab = nl.arcs.filter((_, i) => north[i])
    if (lab.length !== 10 || parts.length !== 16)
      throw Error('Review updated CA-NL geometry')
    nl.arcs = nl.arcs.filter((_, i) => !north[i])
    nl.properties[1] = 'Newfoundland'
    nl.properties[3] = 'CA-NL-NFL'
    places.push({
      ...nl,
      arcs: lab,
      properties: ['CAN', 'Labrador', 'CAN', 'CA-NL-LAB', 'Eastern Canada'],
    })
  }
  const theaters = fronts.map((f) =>
    f.id === 'aegean'
      ? shape([
          [
            [24.1, 40.25],
            [26.45, 40.24],
            [26.62, 39.42],
            [27.28, 38.52],
            [27.1, 37.3],
            [27.65, 36.75],
            [26.35, 36.17],
            [24.22, 36.74],
            [23.95, 38.18],
          ],
        ])
      : geom(
          merge(
            world,
            places.filter((g) => f.areas.includes(g.properties[3])),
          ),
        ),
  )
  const water = shape(lakes),
    provincePaths = places.map((g) => geom(feature(world, g).geometry))
  let zoom = 1,
    ox = 0,
    oy = 0,
    W = 0,
    H = 0,
    s = 1,
    dx,
    dy,
    D = 1,
    countries = [],
    signature = '',
    state,
    hovered = '',
    owners = [],
    picked = -1
  const screen = (x, y) => {
    const [a, b] = proj(x, y)
    return [a * s + dx, b * s + dy]
  }
  function rebuild() {
    const { year, branch, yes, edits } = state
    const active = (i) =>
      year >= events[i][0] &&
      (branch === 1 ? true : branch === 2 ? false : yes(i))
    const combined = branch === 1
    const union = combined && year >= 2066 && year < 2088
    const transfer = combined && active(15) && year >= 2092
    const sig = JSON.stringify([
      union,
      transfer,
      year >= 2040,
      events.map((_, i) => active(i)),
      branch,
      edits.filter((e) => e.year <= year),
    ])
    if (sig === signature) return
    signature = sig
    const by = new Map()
    owners = places.map(({ properties: [i, n, g, iso, reg] }, idx) => {
      let id = i
      if (i === 'SOL' && !active(17)) id = 'SOM'
      if (i === 'GRL' && !active(0)) id = 'DNK'
      if (i === 'NCL' && !active(20)) id = 'FRA'
      if (g === 'SCT' && active(14)) id = 'SCT'
      if (g === 'NIR' && active(19)) id = 'IRL'
      if (iso === 'CA-QC' && active(15)) id = 'QUE'
      if (transfer && iso === 'CA-NL-LAB') id = 'QUE'
      if (union && (i === 'BLR' || i === 'RUS')) id = 'UST'
      if (reg === 'Cataluña' && active(18)) id = 'CAT'
      if (g === 'PNB' && active(16)) id = 'BOU'
      if (
        i === 'RUS' &&
        active(4) &&
        /^RU-(BU|ZAB|AMU|YEV|KHA|PRI|MAG|SAK|CHU|SA|KAM)$/.test(iso)
      )
        id = 'FER'
      if (active(5) && ['MLI', 'NER', 'BFA'].includes(i)) id = 'AES'
      if (active(6) && ['KEN', 'UGA', 'TZA', 'RWA'].includes(i)) id = 'EAF'
      if (combined && active(3) && baseOf.EUR.split('+').includes(i)) id = 'EUR'
      if (combined && active(10) && ['KOR', 'PRK'].includes(i)) id = 'KUN'
      if (branch === 0 && year >= 2040 && !yes(9) && i === 'TWN') id = 'CHN'
      let applied = -1
      for (const e of edits)
        if (e.year <= year && e.year >= applied && e.ids.includes(idx)) {
          id = e.to
          applied = e.year
        }
      if (!by.has(id)) by.set(id, [])
      by.get(id).push(places[idx])
      return id
    })
    countries = [...by].map(([id, gs]) => ({
      id,
      path: geom(merge(world, gs)),
      gs,
    }))
  }
  function render() {
    if (!state || !W) return
    rebuild()
    s = Math.min(W / 350, (H - 55) / 166) * zoom
    ox = clamp(
      ox,
      -Math.max(0, s * 180 - W * 0.4),
      Math.max(0, s * 180 - W * 0.4),
    )
    oy = clamp(
      oy,
      -Math.max(0, s * 85 - H * 0.34),
      Math.max(0, s * 85 - H * 0.34),
    )
    dx = W / 2 - 180 * s + ox
    dy = H / 2 - 82 * s + oy
    const c = ctx
    c.setTransform(D, 0, 0, D, 0, 0)
    const grad = c.createRadialGradient(
      W * 0.5,
      H * 0.52,
      0,
      W * 0.5,
      H * 0.5,
      W * 0.68,
    )
    grad.addColorStop(0, '#f4f7f8')
    grad.addColorStop(1, '#edf1f3')
    c.fillStyle = grad
    c.fillRect(0, 0, W, H)
    c.save()
    c.translate(dx, dy)
    c.scale(s, s)
    c.beginPath()
    for (let x = -270; x <= 270; x += 15)
      for (let y = -180; y <= 180; y += 2)
        c[y === -180 ? 'moveTo' : 'lineTo'](
          ...proj(x, clamp(y, -135, 135)).map((n, i) => (i ? 96 - 1.1 * y : n)),
        )
    for (let y = -180; y <= 180; y += 15) {
      c.moveTo(-200, 96 - y * 1.1)
      c.lineTo(560, 96 - y * 1.1)
    }
    c.lineWidth = 0.65 / s
    c.strokeStyle = '#94a7b034'
    c.stroke()
    c.setLineDash([4 / s, 5 / s])
    c.beginPath()
    c.moveTo(-100, 96)
    c.lineTo(460, 96)
    c.strokeStyle = '#83959c77'
    c.stroke()
    c.setLineDash([])
    const layer = state.layer
    const newNation = (id) =>
      [
        'UST',
        'QUE',
        'SCT',
        'FER',
        'EAF',
        'AES',
        'EUR',
        'CAT',
        'KUN',
        'BOU',
        'SOL',
        'NCL',
        'GRL',
      ].includes(id) || id.startsWith('custom')
    function paper(id) {
      if (newNation(id))
        return ['#e7b0a4', '#e8b6ac', '#e8b4ac', '#e4aa9c'][
          id.charCodeAt(0) % 4
        ]
      if (id === 'ATA') return '#dde5e7'
      const original =
        colors[id] ||
        political[
          Array.from(id).reduce((a, x) => a * 7 + x.charCodeAt(0), 0) %
            political.length
        ]
      return (
        'rgb(' +
        [0, 1, 2]
          .map((x, i) =>
            Math.round(
              parseInt(original.slice(1 + 2 * i, 3 + 2 * i), 16) * 0.59 +
                [121, 121, 117][i],
            ),
          )
          .join(',') +
        ')'
      )
    }
    const fill = (code) => {
      if (!layer) return paper(code)
      const v = forecast(code, state.year - 2026, state.path)[layer - 1]
      return v == null
        ? '#506270'
        : pal[breaks[layer - 1].filter((b) => v >= b).length]
    }
    c.lineJoin = 'round'
    const f = state.front
    function drawFront() {
      const zone = theaters[fronts.indexOf(f)]
      c.save()
      c.clip(zone, 'evenodd')
      c.fillStyle = '#72a9de'
      c.fillRect(0, 0, 360, 196)
      const pts = frontLine(f, state.year),
        edge = f.side > 0 ? 180 : -180
      const red = shape([[...pts, [edge, pts.at(-1)[1]], [edge, pts[0][1]]]])
      c.fillStyle = '#ea6c73'
      c.fill(red)
      c.lineWidth = 3.2 / s
      c.strokeStyle = '#fff'
      c.stroke(red)
      c.lineWidth = 1.4 / s
      c.strokeStyle = '#5b1922'
      c.stroke(red)
      c.restore()
      c.save()
      c.strokeStyle = '#332929'
      c.lineWidth = 1.2 / s
      c.setLineDash([4 / s, 3 / s])
      c.stroke(zone)
      c.restore()
    }
    // Paint maritime licensing under the land so no island ever changes hands.
    if (f?.id === 'aegean') drawFront()
    for (const { id, path } of countries) {
      c.fillStyle = fill(id)
      c.fill(path, 'evenodd')
      if (newNation(id) && !layer) {
        c.save()
        c.clip(path, 'evenodd')
        c.beginPath()
        for (let n = -H; n < W + H; n += 5) {
          c.moveTo((n - dx) / s, -dy / s)
          c.lineTo((n - H - dx) / s, (H - dy) / s)
        }
        c.lineWidth = 0.65 / s
        c.strokeStyle = '#cf14362d'
        c.stroke()
        c.restore()
      }
    }
    if (layer)
      places.forEach((g, j) => {
        const i = g.properties[0]
        if (owners[j] !== i) {
          c.fillStyle = fill(i === 'SOL' ? 'SOM' : i)
          c.fill(provincePaths[j], 'evenodd')
        }
      })
    if (f && f.id !== 'aegean') drawFront()
    c.save()
    const terrain = new Path2D()
    for (const q of countries) terrain.addPath(q.path)
    c.clip(terrain, 'evenodd')
    c.globalCompositeOperation = 'hard-light'
    c.globalAlpha = (layer ? 0.38 : 0.78) * Math.min(1, 6 / zoom) ** 0.7
    c.drawImage(relief, 0, 0, 360, 175)
    c.restore()
    c.fillStyle = '#e6edf0'
    c.fill(water, 'evenodd')
    for (const { id, path } of countries) {
      c.strokeStyle =
        id === 'ATA'
          ? '#b4c2c7'
          : newNation(id) && !layer
            ? '#a85151'
            : '#576063bd'
      c.lineWidth = (zoom > 2 ? 1 : 0.7) / s
      c.stroke(path)
    }
    if (state.edit || zoom > 4) {
      c.strokeStyle = '#1c293860'
      c.lineWidth = 0.45 / s
      for (const p of provincePaths) c.stroke(p)
    }
    if (state.edit && picked >= 0) {
      c.fillStyle = '#ffedac88'
      c.fill(provincePaths[picked])
      c.strokeStyle = '#ffe896'
      c.lineWidth = 2 / s
      c.stroke(provincePaths[picked])
    }
    for (const { id, path } of countries)
      if (id === hovered || id === state.selected) {
        c.fillStyle = '#ff00250f'
        c.fill(path, 'evenodd')
        c.strokeStyle = '#df1739'
        c.lineWidth = 1.55 / s
        c.stroke(path)
      }
    c.restore()
    c.textAlign = 'center'
    c.textBaseline = 'middle'
    const live = new Set(countries.map((a) => a.id)),
      busy = []
    function label(x, y, txt, size, angle = 0, ocean = false) {
      const [a, b] = screen(x, y)
      if (a < 0 || a > W || b < 0 || b > H) return
      c.font = ocean
        ? '400 ' + size + 'px GeistSerif,serif'
        : '500 ' + size + 'px Geist,sans-serif'
      c.letterSpacing = (ocean ? size * 0.16 : size * 0.135) + 'px'
      const w = c.measureText(txt).width
      if (
        ocean &&
        (a < w / 2 || a + w / 2 > W || W < 580 || txt === 'Arctic Ocean')
      )
        return
      if (
        state.points &&
        !state.edit &&
        !ocean &&
        !state.watching &&
        events.some(([, lon, lat], i) => {
          if (
            zoom === 1 &&
            ![0, 1, 4, 5, 6, 8, 9, 11, 13, 15, 16, 20].includes(i)
          )
            return false
          const [px, py] = screen(lon, lat)
          return Math.abs(px - a) < w / 2 + 6 && Math.abs(py - b) < size / 2 + 6
        })
      )
        y += 14 / s
      const delta = screen(x, y)[1] - b
      if (
        !angle &&
        busy.some(
          ([u, v, r]) =>
            Math.abs(u - a) < (r + w) / 2 + 4 && Math.abs(b - v) < size + 3,
        )
      )
        return
      busy.push([a, b, angle ? size : w])
      c.save()
      c.translate(a, b + delta)
      c.rotate((angle * Math.PI) / 180)
      c.fillStyle = ocean ? '#718895' : '#252421'
      c.strokeStyle = ocean ? '#f3f6f8' : '#ffffff9e'
      c.lineWidth = ocean ? 2 : 1.65
      c.strokeText(txt, 0, 0)
      c.fillText(txt, 0, 0)
      c.restore()
    }
    if (live.has('UST')) label(77, 62, 'RUSSIA–BELARUS UNION', 13)
    if (
      f?.id === 'labrador' ||
      (zoom > 7 && state.branch === 1 && state.year >= 2072)
    ) {
      label(-62, 54.65, 'LABRADOR', 12)
      label(-56.2, 48.7, 'NEWFOUNDLAND', 10)
    }
    if (f?.id === 'syunik') label(46.24, 39.29, 'SYUNIK', 11)
    if (f?.id === 'aegean') label(25.53, 38.37, 'AEGEAN SEA', 12, 0, true)
    if (f?.id === 'belarus' || (zoom > 7 && live.has('UST')))
      label(27.56, 53.9, 'MINSK', 10)
    for (let [id, x, y, z, txt, angle] of labels) {
      if (
        !live.has(id) &&
        !(
          id === 'GRL' &&
          owners[places.findIndex((g) => g.properties[0] === 'GRL')] === 'DNK'
        )
      )
        continue
      if (z * s < 24 && zoom <= 1.25 && !(W < 680 && z >= 12)) continue
      if (id === 'RUS' && live.has('FER')) x = 67
      const text = (txt || names[id] || id).toUpperCase()
      label(
        x,
        y,
        text,
        clamp(z * (W / 1120) ** 0.55 * Math.min(1.5, zoom ** 0.35), 7, 18),
        angle,
      )
    }
    if (zoom > 1.65 || state.edits.length)
      for (const { id, gs } of countries) {
        if (
          labels.some((l) => l[0] === id) ||
          (!state.edits.some((e) => e.to === id) && zoom < 1.65)
        )
          continue
        let ring = [],
          area = 0
        for (const g of gs) {
          let a = (g.coords ??= feature(world, g).geometry)
          for (const r of a.type === 'Polygon'
            ? [a.coordinates[0]]
            : a.coordinates.map((p) => p[0])) {
            if (!r) continue
            const score = Math.abs(
              r.reduce(
                (q, [x, y], j) =>
                  j ? q + x * r[j - 1][1] - y * r[j - 1][0] : 0,
                0,
              ),
            )
            if (score > area) {
              area = score
              ring = r
            }
          }
        }
        if (!ring.length || area * s * s < 220) continue
        label(
          ...[0, 1].map(
            (i) => ring.reduce((q, a) => q + a[i], 0) / ring.length,
          ),
          (names[id] || id).toUpperCase(),
          10,
        )
      }
    if (zoom < 3)
      for (const [x, y, n] of seas)
        label(x, y, n, clamp((13 * W) / 1100, 10, 17), 0, true)
    if (zoom >= 5) {
      c.font = '500 11px Geist'
      c.letterSpacing = '0px'
      for (let j = 0; j < places.length; j++) {
        const g = places[j]
        if (!g.arcs?.length) continue
        if (f && !f.areas.includes(g.properties[3])) continue
        const bounds = (g.bounds ??= center(g))
        if (!bounds) continue
        const [lon, lat, span] = bounds,
          [a, b] = screen(lon, lat)
        if (a < 0 || b < 0 || a > W || b > H || span * s < 48) continue
        label(lon, lat, g.properties[1], 10, 0)
      }
    }
    handlers.pins(screen, W, H, zoom)
  }
  function center(g) {
    const m = feature(world, g).geometry
    const rings =
      m.type === 'Polygon' ? [m.coordinates[0]] : m.coordinates.map((p) => p[0])
    const r = rings.sort((a, b) => b.length - a.length)[0]
    if (!r?.length) return null
    let lo = 180,
      hi = -180,
      bot = 90,
      top = -90
    for (const [x, y] of r) {
      lo = Math.min(lo, x)
      hi = Math.max(hi, x)
      bot = Math.min(bot, y)
      top = Math.max(top, y)
    }
    return [(lo + hi) / 2, (bot + top) / 2, hi - lo]
  }
  function size() {
    W = cv.clientWidth
    H = cv.clientHeight
    D = Math.min(devicePixelRatio || 1, 2)
    cv.width = W * D
    cv.height = H * D
    render()
  }
  function hit(x, y) {
    const a = (x - dx) / s,
      b = (y - dy) / s
    ctx.save()
    ctx.resetTransform()
    const country = countries.find((k) =>
      ctx.isPointInPath(k.path, a, b, 'evenodd'),
    )
    let j = -1
    if (country)
      j = provincePaths.findIndex(
        (p, i) =>
          owners[i] === country.id && ctx.isPointInPath(p, a, b, 'evenodd'),
      )
    ctx.restore()
    return [country?.id, j]
  }
  function scale(f, x = W / 2, y = H / 2) {
    const q = clamp(zoom * f, 1, 120) / zoom
    ox = (ox + W / 2 - x) * q + x - W / 2
    oy = (oy + H / 2 - y) * q + y - H / 2
    zoom *= q
    if (zoom === 1) ox = oy = 0
    render()
  }
  let down = null,
    raf = 0
  const schedule = () => {
    if (!raf)
      raf = requestAnimationFrame(() => {
        raf = 0
        render()
      })
  }
  cv.onpointerdown = (e) => {
    cv.setPointerCapture(e.pointerId)
    down = [e.clientX, e.clientY, ox, oy]
    handlers.tip()
  }
  cv.onpointermove = (e) => {
    if (down) {
      ox = down[2] + e.clientX - down[0]
      oy = down[3] + e.clientY - down[1]
      schedule()
      return
    }
    const [id, j] = hit(e.offsetX, e.offsetY)
    const code = places[j]?.properties[0]
    if (hovered !== id) {
      hovered = id
      schedule()
    }
    const n = names[id] || places[j]?.properties[1] || id
    handlers.tip(
      id ? (state.edit ? places[j]?.properties[1] + ' · ' + n : n) : '',
      e.offsetX,
      e.offsetY,
      code === 'SOL' ? 'SOM' : code,
    )
  }
  cv.onpointerleave = () => {
    hovered = ''
    handlers.tip()
    schedule()
  }
  cv.onpointercancel = () => (down = null)
  cv.onpointerup = (e) => {
    if (down && Math.hypot(e.clientX - down[0], e.clientY - down[1]) < 5) {
      const [id, j] = hit(e.offsetX, e.offsetY)
      if (j >= 0) {
        picked = j
        handlers.choose(id, j)
      } else if (!state.edit) handlers.choose('WLD', -1)
    }
    down = null
  }
  cv.onwheel = (e) => {
    e.preventDefault()
    scale(Math.exp(-e.deltaY * 0.0015), e.offsetX, e.offsetY)
  }
  cv.ondblclick = (e) => scale(1.8, e.offsetX, e.offsetY)
  new ResizeObserver(size).observe(cv)
  return {
    places,
    scale,
    fit() {
      zoom = 1
      ox = oy = 0
      render()
    },
    set(st) {
      state = st
      render()
    },
    pick(j) {
      picked = j
      render()
    },
    focus(x, y, z) {
      zoom = z
      const [a, b] = proj(x, y)
      let sc = Math.min(W / 350, (H - 55) / 166) * zoom
      ox = (180 - a) * sc
      oy = (82 - b) * sc
      render()
    },
    owner(j) {
      return owners[j]
    },
    render,
  }
}
