import { gunzipSync, strFromU8 } from 'fflate'
import { openWindow } from '../.tools/build/atlas-window.js'
import { EV, A11Y_ACT } from '../.tools/build/abi.js'
import { regions, metrics, units, engine } from './model'
import { geography, successors, baseOf, ramp, breaks } from './map'
import { fronts, phases } from './fronts'
import { events, questions } from './events'
const $ = (id) => document.getElementById(id),
  all = (q, r = document) => [...r.querySelectorAll(q)]
const decode = (s) => Uint8Array.from(atob(s), (x) => x.charCodeAt(0))
const esc = (s) =>
  String(s)
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
const {
  panel,
  world,
  lakes,
  icons,
  countries,
  notes,
  checks,
  sources,
  institutions,
  protocol,
  findings,
  briefs,
  papers,
} = JSON.parse(strFromU8(gunzipSync(decode(window.DATA))))
const icon = (k) => '<i>' + icons[k] + '</i>'
const ballots = panel.map((q) => q.events.concat(q.states)),
  avg = (a) => a.reduce((x, y) => x + y, 0) / a.length
const means = events.map((_, i) => avg(ballots.map((r) => r[i]))),
  seq = events.map((_, i) => i).sort((a, b) => events[a][0] - events[b][0])
const ids = Object.keys(countries),
  names = {
    WLD: 'World',
    ...Object.fromEntries(ids.map((i) => [i, countries[i].name])),
    ...successors,
    ...Object.fromEntries(regions.map((r, i) => ['@' + i, r])),
    USA: 'United States',
    RUS: 'Russia',
    TWN: 'Taiwan',
    KOR: 'South Korea',
    PRK: 'North Korea',
    COD: 'DR Congo',
    TUR: 'Türkiye',
    PSE: 'Palestine',
    GBR: 'United Kingdom',
  }
const layers = [
    'Political',
    'Population',
    'Economy',
    'Military',
    'Electricity',
  ],
  branches = ['Panel borders', 'New frontiers', '2026 borders']
const metricColors = ['#19856b', '#385f9f', '#dc2540', '#9c7311'],
  symbols = ['users', 'landmark', 'shield', 'zap']
let watching = -1,
  frontsOn = true,
  continuous = false
let api,
  controls,
  map,
  forecast,
  timer,
  speed = 1,
  sel = 'WLD',
  focusCode = 'WLD',
  event = -1,
  editing = false,
  pick = -1,
  branch = 1,
  edits = [],
  tick = 100,
  path = 0,
  layer = 0,
  points = true,
  playing = false
const relief = new Image()
relief.src = window.RELIEF
const pVote = (i) => (path ? ballots[path - 1][i] : means[i]),
  vote = (i) => +pVote(i).toFixed(1) + '%'
const button = (t, action, cls = '') =>
  '<button class="' +
  cls +
  '" data-act="' +
  esc(action) +
  '">' +
  t +
  '</button>'
const info = (t) => '<div class="hint">' + t + '</div>'
const heading = (tag, title) =>
  '<div class="eyebrow">' + tag + '</div><h2>' + title + '</h2>'
const fmt = (v, k = 0, full = false) => {
  if (v == null) return 'No data'
  if (full)
    return v.toLocaleString('en-US', {
      maximumFractionDigits: k === 5 ? 3 : k === 0 || k === 6 ? 0 : 2,
    })
  let x = k === 3 ? v * 1e9 : v
  const m =
    k === 5
      ? 1
      : x >= 1e15
        ? 1e15
        : x >= 1e12
          ? 1e12
          : x >= 1e9
            ? 1e9
            : x >= 1e6
              ? 1e6
              : x >= 1e3
                ? 1e3
                : 1
  if (k === 3)
    return v >= 1000
      ? (v / 1000).toFixed(2) + ' PWh'
      : +v.toPrecision(4) + ' TWh'
  return (
    ([1, 2, 4].includes(k) ? '$' : '') +
    (x / m).toLocaleString('en-US', {
      maximumFractionDigits: 2,
      minimumFractionDigits: m === 1 ? 0 : 2,
    }) +
    {
      1: '',
      1000: 'K',
      1000000: 'M',
      1000000000: 'B',
      1000000000000: 'T',
      1000000000000000: 'Q',
    }[m] +
    (k === 5 ? '%' : k === 7 ? ' kWh' : '')
  )
}
const choice = (txt, act, on) =>
  button(txt + (on ? icon('check') : ''), act, 'choice ' + (on ? 'chosen' : ''))
const table = (headers, rows) =>
  '<div class="scroll"><table><thead><tr>' +
  headers.map((x) => '<th>' + x + '</th>').join('') +
  '</tr></thead><tbody>' +
  rows
    .map((r) => '<tr>' + r.map((x) => '<td>' + x + '</td>').join('') + '</tr>')
    .join('') +
  '</tbody></table></div>'
function modal(html) {
  if (playing) press('Pause')
  $('content').innerHTML = html
  $('content').scrollTop = 0
  if (!$('dialog').open) $('dialog').showModal()
}
const close = () => $('dialog').close()
const hide = () => {
  $('results').hidden = $('layerMenu').hidden = true
}
function advance(kind = EV.tick, mods = 0, a = 0, b = 0) {
  const frame = api.step(performance.now(), kind, mods, a, b)
  controls = Object.fromEntries(frame.controls.map((q) => [q.name, q]))
  tick = +controls.Year.value
  playing = !!controls.Pause
  layer = layers.findIndex((x) => +controls[x].value)
  path = panel.findIndex((_, i) => +controls['Panel ' + (i + 1)].value) + 1
  points = !!+controls['Turning points'].value
  branch = branches.findIndex((x) => controls[x].flags & 4)
  speed = +controls.Speed.value
  frontsOn = !!+controls['Conflict fronts'].value
}
function press(key) {
  const id = controls[key].id
  advance(
    EV.a11yAction,
    A11Y_ACT.press,
    Number(id & 0xffffffffn),
    Number(id >> 32n),
  )
  paint()
}
function seek(t) {
  const [x, y, w, h] = controls.Year.rect
  const a = 16 * (x + 8 + ((w - 16) * Math.max(0, Math.min(100, t))) / 100),
    b = 16 * (y + h / 2)
  advance(EV.down, 0, a, b)
  advance(EV.up, 0, a, b)
  paint()
}
function spark(j) {
  const a = Array.from({ length: 51 }, (_, i) => forecast(sel, i * 2, path)[j])
  if (a[0] == null) return ''
  const lo = Math.min(...a),
    hi = Math.max(...a),
    y = (v) => 32 - (28 * (v - lo)) / (hi - lo || 1)
  const d = a
    .map((v, i) => (i ? 'L' : 'M') + i * 2 + ',' + y(v).toFixed(2))
    .join('')
  return (
    '<svg class="chart" viewBox="0 0 102 36" preserveAspectRatio="none"><defs><linearGradient id="g' +
    j +
    '" x1="0" x2="0" y1="0" y2="1"><stop stop-color="currentColor" stop-opacity=".23"/><stop offset="1" stop-color="currentColor" stop-opacity="0"/></linearGradient></defs><g color="' +
    metricColors[j] +
    '"><path d="' +
    d +
    'L100,36H0Z" fill="url(#g' +
    j +
    ')"/><path d="' +
    d +
    '" stroke="currentColor" stroke-width="1.6" fill="none"/><circle cx="' +
    tick +
    '" cy="' +
    y(forecast(sel, tick, path)[j]) +
    '" r="2.6" fill="currentColor"/></g></svg>'
  )
}
function metricsHtml() {
  const a = forecast(sel, tick, path),
    b = forecast(sel, 0, path)
  return metrics
    .slice(0, 4)
    .map((k, j) => {
      const d = b[j] ? 100 * (a[j] / b[j] - 1) : null
      return (
        '<button class="metric" data-act="metric:' +
        j +
        '" style="--tint:' +
        metricColors[j] +
        '"><span class="row">' +
        icon(symbols[j]) +
        k +
        '</span><span class="pair"><span class="value">' +
        fmt(a[j], j) +
        '</span>' +
        spark(j) +
        '</span><span class="delta">' +
        (d == null
          ? a[j] == null
            ? 'Source coverage unavailable'
            : 'Zero baseline'
          : (d >= 0 ? '+' : '') + d.toFixed(1) + '% <small>vs 2026</small>') +
        '</span></button>'
      )
    })
    .join('')
}
function story(i) {
  return button(
    '<b>' +
      events[i][0] +
      '</b><span>' +
      events[i][3] +
      '</span>' +
      icon('chevron-right'),
    'event:' + i,
    'story',
  )
}
function currentFront() {
  if (!frontsOn || editing || layer !== 0 || (watching < 0 && branch !== 1))
    return null
  const y = 2026 + tick
  return (
    fronts.findLast(
      (f, i) =>
        (watching === -1 || watching === i) && y >= f.start && y <= f.end,
    ) || null
  )
}
function conflicts() {
  if (playing) press('Pause')
  modal(
    heading('Illustrative replay', 'Conflict scenarios') +
      '<p>Follow eleven scenarios of territorial control, maritime licensing and negotiated transfers. When dates overlap, the tour follows the newest scene. Open a single replay for its full sequence. Select a region to zoom in and play its sequence. The slider also works in reverse.</p>' +
      button(icon('play') + 'Play all 11 scenarios', 'tour', 'primary') +
      '<div style="margin-top:18px" class="conflictList">' +
      fronts
        .map((f, j) =>
          button(
            '<b>' +
              f.start +
              '–' +
              f.end +
              '</b><span>' +
              f.title +
              '</span>' +
              icon('play'),
            'watch:' + j,
            'story',
          ),
        )
        .join('') +
      '</div>' +
      info(
        'The dates and control lines are hypothetical. The ten ballots did not assess these conflicts. Only New frontiers also shows the negotiated Labrador transfer and temporary Russia–Belarus union.',
      ),
  )
}
function frontPanel() {
  const f = fronts[watching],
    y = 2026 + tick,
    inside = y >= f.start && y <= f.end
  const d =
    inside && y > f.start
      ? (f.lines[y - f.start - 1] - f.lines[y - f.start]) * f.side
      : 0
  $('panel').innerHTML =
    button(icon('arrow-left') + 'Back to atlas', 'world', 'back') +
    heading(
      'Conflict scenario ' + (watching + 1) + ' / ' + fronts.length,
      f.title,
    ) +
    '<div class="frontNow">' +
    y +
    ' <small>' +
    f.start +
    '–' +
    f.end +
    '</small></div>' +
    '<div class="frontKey" style="--team:#72a9de">' +
    esc(f.blue) +
    '</div><div class="frontKey" style="--team:#ea6c73">' +
    esc(f.red) +
    '</div><div class="frontKey split">Scenario extent</div>' +
    '<p class="frontIntro">' +
    (!inside
      ? 'Outside this replay. Start again to follow the front.'
      : f.id
        ? phases[f.id][y - f.start]
        : d > 0
          ? 'Red zone expands this year.'
          : d < 0
            ? 'Blue zone regains territory this year.'
            : 'Opening control line.') +
    '</p>' +
    button(
      icon(playing ? 'pause' : 'play') +
        (playing ? 'Pause' : !inside || y === f.end ? 'Replay' : 'Resume'),
      'toggle',
      'primary',
    ) +
    '<div class="pair">' +
    button('Previous year', 'step:-1', 'jump') +
    button('Next year', 'step:1', 'jump') +
    '</div>' +
    (f.id === 'labrador' || f.id === 'belarus'
      ? '<div class="pair">' +
        (f.id === 'labrador'
          ? button('2072 · Québec', 'settle:2072', 'jump') +
            button('2092 · Labrador', 'settle:2092', 'jump')
          : button('2066 · Union', 'settle:2066', 'jump') +
            button('2088 · Reversal', 'settle:2088', 'jump')) +
        '</div>'
      : '') +
    '<p>' +
    f.why +
    '</p><div class="eyebrow">What would change this view</div><p>' +
    f.test +
    '</p>' +
    (f.id
      ? button(
          'Evidence and alternatives ' + icon('book-open'),
          'brief:' + f.id,
          'wide',
        )
      : '') +
    button('All conflict replays ' + icon('arrow-right'), 'conflicts', 'wide') +
    info(
      'The moving line is illustrative. Neither its timing nor its position was estimated by the ten-member panel.',
    )
}
function openFront(j, tour = false) {
  continuous = tour
  close()
  editing = false
  event = -1
  watching = j
  focusCode = ''
  sel = 'WLD'
  if (layer) press('Political')
  if (!frontsOn) press('Conflict fronts')
  const f = fronts[j]
  seek(f.start - 2026)
  map.focus(f.x, f.y, f.z * (innerWidth < 700 ? 1.15 : 1))
  $('panel').scrollTop = 0
  if (innerWidth <= 820) $('map').scrollIntoView({ block: 'start' })
  if (tour || !matchMedia('(prefers-reduced-motion: reduce)').matches)
    press('Play')
}
function toggle() {
  if (!playing && continuous && tick === 100) {
    openFront(0, true)
    return
  }
  if (!playing && watching >= 0) {
    const f = fronts[watching]
    if (tick + 2026 >= f.end || tick + 2026 < f.start) seek(f.start - 2026)
  }
  press(playing ? 'Pause' : 'Play')
}
function replayLinks(code) {
  return fronts
    .map((f, j) =>
      f.code.split('+').includes(code)
        ? button(icon('play') + 'Replay ' + esc(f.title), 'watch:' + j, 'wide')
        : '',
    )
    .join('')
}
function sidebar() {
  if (watching >= 0) return frontPanel()
  if (editing) return editor()
  if (event >= 0) {
    const [year, x, y, title, code, why, test] = events[event],
      vs = ballots.map((r) => r[event])
    const omissions = vs.map((_, i) => avg(vs.filter((_, k) => i !== k)))
    const sensitivity =
      'Dropping one ballot at a time gives means of ' +
      Math.min(...omissions).toFixed(2) +
      '–' +
      Math.max(...omissions).toFixed(2) +
      '%.' +
      (omissions.some((v) => v > 50 !== means[event] > 50)
        ? ' A single omission changes which side of 50% wins.'
        : '')
    $('panel').innerHTML =
      button(icon('arrow-left') + 'World overview', 'world', 'back') +
      heading('Turning point • ' + year, title) +
      '<p>' +
      questions[event] +
      '</p><div class="pair"><div class="number">' +
      vote(event) +
      '</div><small>' +
      (path ? 'Member ' + path : 'Mean probability') +
      ' for 2126</small></div><div class="bars">' +
      vs
        .map(
          (v, i) =>
            '<span title="Member ' +
            (i + 1) +
            ' · ' +
            v +
            '%" style="height:' +
            v +
            '%"></span>',
        )
        .join('') +
      '</div><div class="pair subtle"><span>10 estimates</span><span>' +
      Math.min(...vs) +
      '–' +
      Math.max(...vs) +
      '%</span></div>' +
      info(sensitivity) +
      '<p>' +
      why +
      '</p><div class="eyebrow">What would change this view</div><p>' +
      test +
      '</p>' +
      (event === 15 ? replayLinks('CAN') : '') +
      button('Inspect on map ' + icon('map-pin'), 'locate:' + event, 'wide') +
      info(
        'The year marks an illustrative turning point. Probabilities refer to the end state in 2126.',
      ) +
      button(
        'Compare all 21 questions ' + icon('arrow-right'),
        'events',
        'wide',
      )
    return
  }
  const gl = sel === 'WLD',
    title = gl
      ? 'The world in ' + (2026 + tick)
      : names[focusCode] || names[sel] || sel
  const related = seq.filter((i) => events[i][4].split('+').includes(sel))
  const top = gl
    ? tick === 100
      ? [0, 16, 9, 8]
      : seq
          .slice()
          .sort(
            (a, b) =>
              Math.abs(events[a][0] - 2026 - tick) -
              Math.abs(events[b][0] - 2026 - tick),
          )
          .slice(0, 4)
    : related.length
      ? related
      : [...seq].filter((i) =>
          events[i][4]
            .split('+')
            .some((c) => countries[c]?.r === countries[sel]?.r),
        )
  $('panel').innerHTML =
    (!gl
      ? button(icon('arrow-left') + 'World overview', 'world', 'back')
      : '') +
    '<div class="pair"><span class="eyebrow">' +
    (path ? 'Member ' + path : 'Panel mean') +
    ' &nbsp;·&nbsp; ' +
    (gl && !path ? '10 forecasts' : tick + 2026) +
    '</span>' +
    button(icon('info'), 'methods') +
    '</div><div class="pair cap"><h1>' +
    esc(title) +
    '</h1></div>' +
    (gl
      ? button(
          (branch === 1
            ? 'Illustrative borders'
            : branch === 2
              ? 'Fixed boundaries'
              : 'Mean vote above 50%') +
            ' ' +
            icon('chevron-down'),
          'scenarios',
          'scope',
        )
      : '') +
    (!gl && focusCode !== sel
      ? info(
          'Figures cover ' +
            esc(
              sel
                .split('+')
                .map((k) => names[k])
                .join(', '),
            ) +
            '. Boundaries follow the scenario. Statistics retain source geography.',
        )
      : gl
        ? ''
        : info('Fixed source geography · ' + esc(sel))) +
    replayLinks(sel === 'RUS+BLR' ? 'BLR' : sel) +
    metricsHtml() +
    button('All indicators ' + icon('arrow-up-right'), 'detail', 'wide') +
    '<div class="section"><div class="pair"><span class="eyebrow">Turning points</span>' +
    button('View all ' + icon('arrow-right'), 'events', 'subtle') +
    '</div>' +
    top.map(story).join('') +
    '</div>' +
    info(
      'Changes use the 2026 model baseline. Money is in constant 2015 US dollars.',
    )
}
function pins(screen, w, h, z) {
  let html = '',
    used = []
  if (points && !editing && watching < 0)
    for (const i of [
      event,
      8,
      9,
      0,
      15,
      4,
      5,
      6,
      13,
      1,
      11,
      2,
      3,
      12,
      16,
      20,
      7,
      17,
      10,
      14,
      18,
      19,
    ]) {
      if (
        i < 0 ||
        (i !== event &&
          z === 1 &&
          ![0, 1, 4, 5, 6, 8, 9, 11, 13, 15, 16, 20].includes(i))
      )
        continue
      const [year, x, y, title] = events[i],
        [a, b] = screen(x, y)
      if (
        a < 8 ||
        b < 8 ||
        a > w - 8 ||
        b > h - 8 ||
        used.some(([p, q]) => Math.hypot(p - a, q - b) < (z > 1 ? 18 : 32))
      )
        continue
      used.push([a, b])
      html +=
        '<button class="pin ' +
        (event === i ? 'sel' : '') +
        '" data-act="event:' +
        i +
        '" aria-label="' +
        esc(title) +
        '" title="' +
        year +
        ' · ' +
        esc(title) +
        ' · ' +
        vote(i) +
        '" style="left:' +
        a +
        'px;top:' +
        b +
        'px"></button>'
    }
  if ($('pins').innerHTML !== html) $('pins').innerHTML = html
}
function tip(n, x, y, code) {
  const el = $('hover')
  el.hidden = !n
  if (!n) return
  el.textContent =
    n +
    (layer && code
      ? ' · ' + fmt(forecast(code, tick, path)[layer - 1], layer - 1)
      : '')
  el.style.left =
    Math.max(3, Math.min(x + 14, $('map').clientWidth - el.offsetWidth - 8)) +
    'px'
  el.style.top = Math.max(3, y - el.offsetHeight - 12) + 'px'
}
function leaveFront() {
  continuous = false
  if (watching >= 0) {
    if (playing) press('Pause')
    watching = -1
    map.fit()
  }
}
function select(code, display = code) {
  leaveFront()
  editing = false
  event = -1
  sel = code
  focusCode = display
  close()
  hide()
  tip()
  paint()
  $('panel').scrollTop = 0
  if (innerWidth <= 820)
    $('panel').scrollIntoView({ behavior: 'smooth', block: 'start' })
}
function choose(id, j) {
  if (editing) {
    pick = j
    map.pick(pick)
    return editor()
  }
  const source = map.places[j]?.properties[0]
  const code = source === 'SOL' ? 'SOM' : source
  if (!source) return select('WLD')
  select(
    baseOf[id]?.includes('+') ? baseOf[id] : code,
    source === 'GRL' || source === 'NCL' ? source : id,
  )
}
function paint() {
  const y = tick + 2026
  if (continuous && watching >= 0) {
    const j = fronts.findLastIndex((f) => f.start <= y)
    if (j >= 0 && j !== watching) {
      watching = j
      const f = fronts[j]
      map.focus(f.x, f.y, f.z)
      $('panel').scrollTop = 0
    }
  }
  $('rate').textContent = speed + '×'
  const front = currentFront()
  $('frontBadge').hidden = !front || watching >= 0
  $('frontBadge').innerHTML =
    front && watching < 0
      ? button(
          '<b>' +
            y +
            '</b> ' +
            esc(front.title) +
            ' · Conflict replay ' +
            icon('play'),
          'watch:' + fronts.indexOf(front),
          'frontButton',
        )
      : ''
  $('conflicts').classList.toggle('active', watching >= 0)
  $('atlas').classList.toggle('active', watching < 0)
  $('year').textContent = y
  $('scrub').value = tick
  $('scrub').setAttribute('aria-valuetext', y)
  $('rail').style.setProperty('--pos', tick + '%')
  $('play').innerHTML = icon(playing ? 'pause' : 'play')
  $('play').ariaLabel = playing ? 'Pause timeline' : 'Play timeline'
  all('#years button').forEach((b) =>
    b.classList.toggle('here', +b.textContent === y),
  )
  $('layers').querySelector('span').textContent = layer
    ? metrics[layer - 1]
    : 'Political map'
  $('scenario').querySelector('span').textContent = edits.length
    ? 'Custom borders'
    : branches[branch]
  $('legend').hidden = watching >= 0
  $('legend').innerHTML = layer
    ? '<div class="legendbar">' +
      fmt(breaks[layer - 1][0], layer - 1) +
      '<div>' +
      ramp +
      '</div>' +
      fmt(breaks[layer - 1][4], layer - 1) +
      '+ · Gray N/A</div>'
    : button(
        '<span class="dot" style="opacity:' +
          (points ? 1 : 0.35) +
          '"></span>Turning points',
        'points',
      ) +
      button(
        '<span class="highlight"></span> ' +
          (branch === 1
            ? 'New states'
            : branch === 2
              ? 'Fixed borders'
              : 'Panel borders'),
        'scenarios',
      )
  sidebar()
  map.set({
    year: y,
    layer,
    path,
    edits,
    branch,
    selected: focusCode,
    yes: (i) => pVote(i) > 50 || (i === 9 && pVote(i) === 50),
    edit: editing,
    points,
    front,
    watching: watching >= 0,
  })
  clearTimeout(timer)
  if (playing)
    timer = setTimeout(
      () => {
        if (watching >= 0 && tick + 2026 >= fronts[watching].end && !continuous)
          press('Pause')
        else press('Advance')
      },
      (watching >= 0 ? 850 : 400) / speed,
    )
}
function scenarios() {
  modal(
    heading('Political geography', 'Choose a border scenario') +
      [
        'Apply sovereignty changes above 50% in the selected ballot. Keep the 2026 position on ties. Self-government in Taiwan follows the control question.',
        'Explore simultaneous secessions and federations, including lower-probability outcomes. This is an illustrative stress case.',
        'Keep the starting boundaries throughout the century.',
      ]
        .map(
          (t, i) => choice(branches[i], 'branch:' + i, branch === i) + info(t),
        )
        .join('') +
      info(
        'Shared treaties do not erase borders. New frontiers includes a temporary Russia–Belarus union from 2066 to 2087 and Labrador joining an independent Québec in 2092. Newfoundland stays Canadian. These are additional assumptions outside the ten ballots. Custom edits override the chosen scenario. Numerical forecasts stay on fixed source geography.',
      ) +
      '<h3>Numerical forecast</h3>' +
      choice('Arithmetic mean of all ten', 'path:0', !path) +
      panel
        .map((p, i) =>
          choice(
            p.id + ' · ' + esc(p.lens.split(':')[0]),
            'path:' + (i + 1),
            path === i + 1,
          ),
        )
        .join(''),
  )
}
function detail(j = 0) {
  const row = forecast(sel, tick, path),
    c = countries[sel]
  const list =
    sel === 'WLD'
      ? ids
      : sel.startsWith('@')
        ? ids.filter((i) => countries[i].r === +sel.slice(1))
        : sel.split('+')
  const label = names[sel] || list.map((k) => names[k]).join(' + ')
  const serie = panel.map((_, i) => forecast(sel, tick, i + 1)[j])
  modal(
    heading(
      tick + 2026 + ' · ' + (path ? 'Member ' + path : 'Panel mean'),
      esc(label),
    ) +
      table(
        ['Indicator', '2026', tick + 2026, 'Coverage'],
        metrics.map((m, k) => [
          button(m, 'metric:' + k),
          fmt(forecast(sel, 0, path)[k], k),
          fmt(row[k], k),
          list.filter((i) => forecast(i, tick, path)[k] != null).length +
            '/' +
            list.length,
        ]),
      ) +
      '<h3>' +
      metrics[j] +
      '</h3><div class="number">' +
      fmt(row[j], j, true) +
      '</div>' +
      info(
        units[j] +
          ' · Member range ' +
          (serie[0] == null
            ? 'unavailable'
            : fmt(Math.min(...serie), j) + ' – ' + fmt(Math.max(...serie), j)) +
          ' · Precision is computational. The range measures disagreement, not statistical coverage.',
      ) +
      table(
        ['Member', '2026', '2050', '2100', '2126'],
        [0, ...panel.map((_, i) => i + 1)].map((n) => [
          button(n ? 'Member ' + n : 'Mean', 'path:' + n),
          ...[0, 24, 74, 100].map((t) => fmt(forecast(sel, t, n)[j], j)),
        ]),
      ) +
      (c
        ? '<h3>Input ledger</h3>' +
          table(
            ['Reported series', 'Observation', 'Year'],
            ['gdp', 'mil', 'forces', 'power'].map((k, i) => [
              [
                'GDP · 2015 USD',
                'Military · % GDP',
                'Personnel',
                'kWh per person',
              ][i],
              c[k] ? fmt(c[k][0], 0, true) : 'Unavailable',
              c[k]?.[1] || '—',
            ]),
          ) +
          info(
            'UN WPP medium population in 2026 · ' +
              fmt(c.Medium[0], 0, true) +
              '. Military personnel can include paramilitaries.',
          )
        : info(
            'Only covered units enter each total. Rates use matched denominators. The military estimate applies the projected burden to modeled real GDP.',
          )) +
      '<div class="tabs">' +
      button(icon('download') + 'Annual CSV', 'export') +
      button('Methodology', 'methods') +
      '</div>',
  )
}
function forecasts(mode = 'events', j = 1) {
  const ranking = ids
    .map((i) => [i, forecast(i, tick, path)[j]])
    .filter((r) => r[1] != null)
    .sort((a, b) => b[1] - a[1])
  modal(
    heading('Forecast atlas · ' + (tick + 2026), 'Forecasts') +
      '<div class="tabs">' +
      [
        ['events', 'Political outcomes'],
        ['regions', 'Regions'],
        ['rank', 'Country rankings'],
        ['members', 'Panel research'],
      ]
        .map(([id, label]) =>
          button(label, 'show:' + id, id === mode ? 'chosen' : ''),
        )
        .join('') +
      '</div>' +
      (mode === 'events'
        ? info(
            'Endpoint judgments for 2126, sorted by the mean of ten estimates. The dates are illustrative. Select a question for its reasoning, opposing case and map location.',
          ) +
          table(
            ['Outcome', 'Mean', 'Min', 'Max'],
            events
              .map((_, i) => i)
              .sort((a, b) => means[b] - means[a])
              .map((i) => [
                button(esc(events[i][3]), 'event:' + i),
                means[i].toFixed(1) + '%',
                Math.min(...ballots.map((v) => v[i])) + '%',
                Math.max(...ballots.map((v) => v[i])) + '%',
              ]),
          ) +
          button(icon('download') + 'Download ballots', 'votes', 'wide')
        : mode === 'members'
          ? info(
              'Ten Mistral 5 Flash runs at maximum thinking, with different regional assignments. Open the research notes for evidence, disagreements, and source limitations. These are raw working papers and may contain errors.',
            ) +
            panel
              .map((p, i) =>
                button(p.id + ' · ' + esc(p.lens), 'note:' + i, 'story'),
              )
              .join('') +
            button('Institutional case studies', 'institutions', 'wide')
          : mode === 'regions'
            ? table(
                ['Region', 'Population', 'Real GDP', 'Military'],
                regions.map((r, i) => [
                  button(esc(r), 'select:@' + i),
                  ...[0, 1, 2].map((j) =>
                    fmt(forecast('@' + i, tick, path)[j], j),
                  ),
                ]),
              ) +
              info(
                'Regions are analytical groups. Mexico is in Latin America, Russia and Belarus are grouped with Central Asia, and Iran and Türkiye are grouped with the Middle East.',
              )
            : '<select id="rankby">' +
              metrics
                .map(
                  (m, k) =>
                    '<option value="' +
                    k +
                    '" ' +
                    (k === j ? 'selected' : '') +
                    '>' +
                    m +
                    '</option>',
                )
                .join('') +
              '</select>' +
              info(
                ranking.length +
                  ' of ' +
                  ids.length +
                  ' areas with coverage · ' +
                  units[j] +
                  '. Click a name for the full ledger.',
              ) +
              table(
                ['Country or area', '2026', 2026 + tick, '2126'],
                ranking.map(([i, v]) => [
                  button(esc(names[i]), 'select:' + i),
                  fmt(forecast(i, 0, path)[j], j),
                  fmt(v, j),
                  fmt(forecast(i, 100, path)[j], j),
                ]),
              )),
  )
  if ($('rankby'))
    $('rankby').onchange = (e) => forecasts('rank', +e.target.value)
}
function methods() {
  const passed = panel.filter(
    (_, i) => forecast('IND', 100, i + 1)[1] > forecast('CHN', 100, i + 1)[1],
  ).length
  modal(
    heading('Methodology', 'How to read this atlas') +
      '<p>Each of ten Mistral 5 Flash runs examined the same data through a different regional lens. Each supplied 60 regional parameters and 21 political judgments. We calculate country levels separately for every run, then take the arithmetic mean. A shared model can repeat the same error ten times. Raw notes include alternative base-year assumptions. Some use a one-year growth bridge or discrete population decay. Those variants are excluded from published totals. The engine uses one common frozen baseline throughout.</p>' +
      '<div class="tabs">' +
      button('Read findings', 'findings') +
      button('Read protocol', 'protocol') +
      button('Research notes', 'show:members') +
      button('Download inputs', 'inputs') +
      '</div>' +
      '<h3>What moves a border?</h3><p>The map opens on New frontiers, a deliberately eventful branch. Select Panel borders for the mean-vote map. Replays overlay separate, hypothetical control lines. Panel borders applies sovereignty changes with more than 50% support. The alternative assumes all seven sovereignty propositions pass, plus a Russian split, sovereign unions in Europe, Korea, East Africa and the Sahel, and independent Greenland. Neither a trade agreement nor a change in GDP transfers territory. Current administrative lines approximate negotiated boundaries. Dates are illustrative.</p>' +
      '<p>For Taiwan, the central branch depicts effective administration, without adjudicating title. The base map uses Natural Earth 5.1.1 boundaries with Crimea and Sevastopol assigned to Ukraine. Disputed borders and tiny islands are generalized. Source areas stay fixed for the numerical layers. Selected unions show the sum of covered members. Split territories show their source country, not invented provincial data.</p>' +
      '<h3>Illustrative conflicts</h3><p>Eleven scenarios use moving control lines. In the Aegean only water is shaded. For Labrador, the renderer separates the mainland and its offshore islands from Newfoundland using distinct Natural Earth polygon parts. Each front follows an authored longitude path with a varying contour. The two colors show control, the white-edged line separates the sides and a dashed perimeter identifies the modeled area. Neither timing nor area is an intelligence estimate. Control is independent of diplomatic recognition.</p>' +
      '<h3>From observations to projections</h3><p>UN WPP 2024 annual population follows a member-specific blend of the medium and high or low paths through 2100. Blend weights ramp up through 2050. From 2101 the 2090–2100 log growth rate decays with a 25-year time constant. All later values are extrapolations.</p>' +
      '<p>Latest available 2018–2025 World Bank observations anchor 2026 per-capita output, electricity, military burden and personnel density. GDP per person compounds at separate regional rates before and after 2050. Electricity follows one rate. Military burden and force density move linearly to member targets. Zero burdens stay zero. Military spending is real GDP times the assumed share. Force counts include some paramilitary personnel and rely on older observations.</p>' +
      '<p>Unavailable series are excluded. Totals are covered sums, with matched denominators for ratios. No exchange-rate forecasts, border dividends, casualty shocks or feedback between ballots and growth are assumed. Country paths within one region share growth inputs. Averages can be pulled up by fast-compounding members.</p>' +
      '<h3>Where the answers disagree</h3><p>India exceeds China’s output in ' +
      passed +
      ' of ten numerical paths by 2126. The mean direct judgment is ' +
      means[8].toFixed(1) +
      '%. The first counts deterministic paths. The second allows members to consider disruptions outside their central growth assumptions. Neither is an observed frequency.</p>' +
      '<h3>Historical challenge</h3><p>Ten-year median absolute percentage errors on matched positive observations. Flat keeps the base value. Trend repeats the prior decade’s growth factor. Half uses its square root. Revisions are included and windows overlap. This tests extrapolation risk, not 100-year accuracy.</p>' +
      table(
        ['Series · start', 'N', 'Flat', 'Trend', 'Half'],
        checks.map((r) => [
          {
            gdp: 'GDP/person',
            pop: 'Population',
            mil: 'Defense %',
            power: 'kWh/person',
            forces: 'Force density',
          }[r.series] +
            ' · ' +
            r.start,
          r.n,
          ...r.medAPE.map((x) => x + '%'),
        ]),
      ) +
      '<h3>Sources and provenance</h3><p>World Bank WDI, including SIPRI and IISS military series. UN DESA World Population Prospects 2024. <a href="https://www.naturalearthdata.com/" target="_blank" rel="noopener">Natural Earth</a> administrative geography and shaded relief. Political notes include source-specific caveats. Some members could not open the original project directories. All ten completed a follow-up with the same methodology summary and kept their estimates frozen.</p>' +
      Object.entries(sources)
        .map(
          ([k, [u, hash]]) =>
            '<p><a target="_blank" rel="noopener" href="' +
            u +
            '">' +
            k +
            '</a><br><small style="overflow-wrap:anywhere">SHA-256 ' +
            hash +
            '</small></p>',
        )
        .join('') +
      '<p><a target="_blank" rel="noopener" href="https://abg.gov.pg/index.php?%2Fnews%2Fread%2Fstatement-from-president-on-ratification-by-national-parliament=">Bougainville ratification statement, December 2026</a></p><p>Built with Blood 0.0.23, pkg/ui and ui.web. All rendering and calculations run locally.</p>' +
      button('Open source licenses', 'licenses', 'wide'),
  )
}
function editor() {
  const pl = map.places,
    g = pl[pick]?.properties
  const current = g?.[0] || 'CAN',
    pool = [...new Set(pl.map((g) => g.properties[0]))].sort((a, b) =>
      (names[a] || a).localeCompare(names[b] || b),
    )
  const areas = pl
    .map((q, j) => [q.properties[1], j])
    .filter(([, j]) => pl[j].properties[0] === current)
    .sort((a, b) => a[0].localeCompare(b[0]))
  const opt = (a, v) =>
    a
      .map(
        ([n, i]) =>
          '<option value="' +
          i +
          '" ' +
          (v === i ? 'selected' : '') +
          '>' +
          esc(n) +
          '</option>',
      )
      .join('')
  const labels = pool.map((i) => [names[i] || i, i])
  $('panel').innerHTML =
    button(icon('arrow-left') + 'Finish editing', 'world', 'back') +
    heading('Custom scenario', 'Redraw borders') +
    info(
      'Choose a country or click a province on the map. Transfers take effect in the selected year and persist as you move forward.',
    ) +
    '<label>Source geography</label><select id="origin">' +
    opt(labels, current) +
    '</select><label>Territory</label><select id="area">' +
    opt([['Whole source area', -1], ...areas], pick) +
    '</select><label>Transfer to</label><select id="dest">' +
    opt(
      [
        ['Create a sovereign state', 'new'],
        ...[...new Set([...edits.map((e) => e.to), ...pool])].map((i) => [
          names[i] || i,
          i,
        ]),
      ],
      'new',
    ) +
    '</select><input class="field" id="stateName" placeholder="New state name" aria-label="New state name" maxlength="44" style="margin:10px 0" value="' +
    esc(g?.[1] || '') +
    '">' +
    button('Apply in ' + (2026 + tick) + ' ' + icon('check'), 'apply', 'wide') +
    info(
      'Edits change political geometry only. Country statistics stay on their original boundaries. Edits last for this session.',
    ) +
    (edits.length
      ? '<h3>Changes</h3>' +
        edits
          .map((e) =>
            info(
              e.year + ' · ' + esc(e.label) + ' → ' + esc(names[e.to] || e.to),
            ),
          )
          .join('') +
        button('Undo last change', 'undo', 'wide') +
        button('Download changes', 'save', 'wide')
      : '')
  $('origin').onchange = (e) => {
    pick = pl.findIndex((q) => q.properties[0] === e.target.value)
    map.pick(pick)
    editor()
    $('area').value = '-1'
    $('stateName').value = ''
  }
  $('area').onchange = (e) => {
    let n = +e.target.value
    map.pick(n)
    $('stateName').value = pl[n]?.properties[1] || ''
  }
  $('dest').onchange = (e) => {
    $('stateName').hidden = e.target.value !== 'new'
  }
}
function apply() {
  const source = $('origin').value,
    j = +$('area').value
  let to = $('dest').value
  if (to === 'new') {
    const name = $('stateName').value.trim()
    if (!name) {
      $('stateName').focus()
      $('stateName').setCustomValidity('Enter a state name')
      $('stateName').reportValidity()
      $('stateName').oninput = () => $('stateName').setCustomValidity('')
      return
    }
    to = 'custom' + edits.length
    names[to] = name
  }
  edits.push({
    year: 2026 + tick,
    ids:
      j === -1
        ? map.places.flatMap((g, k) => (g.properties[0] === source ? [k] : []))
        : [j],
    to,
    label: j === -1 ? names[source] || source : map.places[j].properties[1],
  })
  pick = -1
  map.pick(-1)
  paint()
}
function save(name, text) {
  const url = URL.createObjectURL(
    new Blob([text], { type: 'text/plain;charset=utf-8' }),
  )
  const a = document.createElement('a')
  a.href = url
  a.download = name
  a.click()
  setTimeout(() => URL.revokeObjectURL(url), 1000)
}
function download() {
  const rows = [
    [
      'year',
      'source_area',
      'panel_0_is_mean',
      ...metrics.map((k, i) => k + ' (' + units[i] + ')'),
    ],
  ]
  for (let t = 0; t <= 100; t++)
    for (let n = 0; n <= 10; n++)
      rows.push([2026 + t, sel, n, ...forecast(sel, t, n)])
  save('Meridian-' + sel + '.csv', rows.map((r) => r.join(',')).join('\n'))
}
function act(action) {
  const [key, val] = action.split(':'),
    j = +val
  hide()
  switch (key) {
    case 'world':
      select('WLD')
      break
    case 'select':
      select(val)
      break
    case 'detail':
      detail()
      break
    case 'metric':
      detail(j)
      break
    case 'event':
      leaveFront()
      close()
      editing = false
      event = j
      focusCode = ''
      paint()
      $('panel').scrollTop = 0
      if (innerWidth <= 820) $('panel').scrollIntoView({ block: 'start' })
      break
    case 'locate':
      seek(events[j][0] - 2026)
      map.focus(events[j][1], events[j][2], 3.6)
      $('map').scrollIntoView({ block: 'center' })
      break
    case 'events':
      forecasts()
      break
    case 'show':
      forecasts(val)
      break
    case 'methods':
      methods()
      break
    case 'scenarios':
      scenarios()
      break
    case 'branch':
      close()
      leaveFront()
      press(branches[j])
      break
    case 'settle': {
      continuous = false
      watching = -1
      if (branch !== 1) press(branches[1])
      seek(j - 2026)
      const lab = j === 2072 || j === 2092
      map.focus(...(lab ? [-62.0, 53.6, 12] : [28, 53.6, 14]))
      select(
        lab ? 'CAN' : j === 2066 ? 'RUS+BLR' : 'BLR',
        lab ? 'QUE' : j === 2066 ? 'UST' : 'BLR',
      )
      break
    }
    case 'brief': {
      if (playing) press('Pause')
      const r = briefs[val]
      const paper = esc(papers[val] || papers['caucasus-aegean'])
        .replace(/\[([^\]]+)\]\(\/home\/drew\/drews\/[^)]+\)/g, '$1')
        .replace(
          /\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g,
          '<a rel="noopener" target="_blank" href="$2">$1</a>',
        )
        .replace(/\*\*([^*]+)\*\*/g, '<b>$1</b>')
        .replace(/^#+ (.+)$/gm, '<b>$1</b>')
      modal(
        heading('Scenario research', r.title) +
          '<div class="text">' +
          esc(r.body) +
          '</div>' +
          (val === 'labrador'
            ? '<h3>Test your own assumption</h3><label for="conditional">If Québec is independent, what chance would you give a transfer of Labrador?</label><input type="range" min="0" max="100" value="50" id="conditional"><output id="joint" for="conditional"></output>' +
              info(
                'The starting 50% is an example. This calculation holds the panel mean for Québec independence fixed and leaves all ballots and maps unchanged.',
              )
            : '') +
          '<h3>Sources</h3>' +
          r.links
            .map(
              ([label, url]) =>
                '<p><a target="_blank" rel="noopener" href="' +
                esc(url) +
                '">' +
                esc(label) +
                '</a></p>',
            )
            .join('') +
          '<details class="paper"><summary>Full research memo and source checks</summary><div class="text">' +
          paper +
          '</div></details>',
      )
      if (val === 'labrador') {
        const slider = $('conditional')
        slider.oninput = () => {
          $('joint').textContent =
            means[15] +
            '% × ' +
            slider.value +
            '% = ' +
            ((means[15] * Number(slider.value)) / 100).toFixed(2) +
            '% for both outcomes in 2126'
        }
        slider.oninput()
      }
      break
    }
    case 'watch':
      openFront(j)
      break
    case 'tour':
      openFront(0, true)
      break
    case 'toggle':
      toggle()
      break
    case 'step':
      seek(tick + j)
      break
    case 'fronts':
      if (watching >= 0) leaveFront()
      press('Conflict fronts')
      break
    case 'conflicts':
      conflicts()
      break
    case 'path':
      close()
      press('Panel ' + j)
      break
    case 'points':
      press('Turning points')
      break
    case 'layer':
      leaveFront()
      press(layers[j])
      break
    case 'year':
      seek(j)
      break
    case 'apply':
      apply()
      break
    case 'undo':
      edits.pop()
      paint()
      break
    case 'export':
      download()
      break
    case 'votes':
      save('ballots.json', JSON.stringify({ questions, means, panel }, null, 2))
      break
    case 'inputs':
      save('sources-and-inputs.json', JSON.stringify({ sources, countries }))
      break
    case 'save':
      save(
        'borders.json',
        JSON.stringify(
          edits.map((e) => ({
            ...e,
            destination: names[e.to],
            areas: e.ids.map((j) => map.places[j].properties),
          })),
          null,
          2,
        ),
      )
      break
    case 'note':
    case 'findings':
    case 'protocol':
    case 'institutions':
    case 'licenses': {
      const txt =
        key === 'findings'
          ? findings
          : key === 'note'
            ? notes[j]
            : key === 'protocol'
              ? protocol
              : key === 'institutions'
                ? institutions
                : $('licenses').content.textContent
      modal(
        button(icon('arrow-left') + 'Research notes', 'show:members', 'back') +
          '<div class="text">' +
          esc(txt).replace(
            /https?:\/\/[^\s)\]<>]+/g,
            (u) =>
              '<a target="_blank" rel="noopener" href="' +
              u +
              '">' +
              u +
              '</a>',
          ) +
          '</div>',
      )
      break
    }
  }
}
async function main() {
  api = await openWindow(decode(window.WASM), 1200, 1300, true)
  forecast = engine(api.forecast, countries, panel)
  advance()
  await Promise.all([
    relief.decode(),
    document.fonts.load('500 12px Geist'),
    document.fonts.load('400 30px GeistSerif'),
  ])
  all('[data-i]').forEach((el) => (el.innerHTML = icons[el.dataset.i]))
  map = geography(world, lakes, relief, names, forecast, { tip, pins, choose })
  for (let i = 0; i <= 100; i++) {
    $('ticks').insertAdjacentHTML(
      'beforeend',
      '<span style="left:' +
        i +
        '%" class="' +
        (i % 10 ? '' : 'major') +
        '"></span>',
    )
    if (i % 10 === 0)
      $('years').insertAdjacentHTML(
        'beforeend',
        '<button data-act="year:' +
          i +
          '" style="left:' +
          i +
          '%">' +
          (2026 + i) +
          '</button>',
      )
  }
  $('layers').onclick = () => {
    const m = $('layerMenu')
    m.hidden = !m.hidden
    m.innerHTML =
      layers
        .map((x, i) =>
          choice(
            icon(i ? symbols[i - 1] : 'map') +
              (i ? metrics[i] : 'Political map'),
            'layer:' + i,
            layer === i,
          ),
        )
        .join('') +
      '<hr style="border:0;border-top:1px solid var(--line)">' +
      choice('Turning points', 'points', points) +
      choice('Conflict fronts', 'fronts', frontsOn)
  }
  $('plus').onclick = () => map.scale(1.5)
  $('minus').onclick = () => map.scale(1 / 1.5)
  $('fit').onclick = () => map.fit()
  $('scenario').onclick = scenarios
  $('play').onclick = toggle
  $('conflicts').onclick = conflicts
  $('rate').onclick = () => press('Speed')
  $('prev').onclick = () =>
    seek(
      (seq
        .map((i) => events[i][0])
        .reverse()
        .find((y) => y < tick + 2026) || 2026) - 2026,
    )
  $('next').onclick = () =>
    seek(
      (seq.map((i) => events[i][0]).find((y) => y > tick + 2026) || 2126) -
        2026,
    )
  $('scrub').oninput = (e) => seek(+e.target.value)
  $('close').onclick = close
  $('methods').onclick = methods
  $('forecasts').onclick = () => forecasts()
  $('atlas').onclick = () => {
    map.fit()
    select('WLD')
  }
  $('edit').onclick = () => {
    leaveFront()
    if (playing) press('Pause')
    if (layer) press('Political')
    editing = !editing
    event = -1
    pick = -1
    map.pick(-1)
    paint()
    $('panel').scrollTop = 0
    if (innerWidth <= 820) $('panel').scrollIntoView({ block: 'start' })
  }
  $('dialog').onclick = (e) => {
    if (e.target === $('dialog')) close()
  }
  $('expand').onclick = async () => {
    try {
      if (document.fullscreenElement) await document.exitFullscreen()
      else await document.documentElement.requestFullscreen()
    } catch {
      document.body.classList.toggle('large')
    }
  }
  const search = $('search')
  search.onfocus = search.oninput = () => {
    const s = search.value.toLowerCase().trim()
    const matches = ids
      .filter((i) =>
        (names[i] + ' ' + i + ' ' + countries[i].name)
          .toLowerCase()
          .includes(s),
      )
      .sort((a, b) => names[a].localeCompare(names[b]))
      .slice(0, 12)
    $('results').innerHTML =
      matches.map((i) => button(esc(names[i]), 'select:' + i)).join('') ||
      info('No matching source area.')
    $('results').hidden = false
  }
  search.onkeydown = (e) => {
    if (e.key === 'Enter') $('results').querySelector('button')?.click()
  }
  document.addEventListener('click', (e) => {
    const target = e.target.closest('[data-act]')
    if (target) {
      if (target.closest('#results')) {
        search.value = ''
        search.blur()
      }
      act(target.dataset.act)
    }
    if (!e.target.closest('#find')) $('results').hidden = true
    if (!e.target.closest('.toolbar')) $('layerMenu').hidden = true
  })
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      hide()
      search.blur()
      return
    }
    if (
      $('dialog').open ||
      ['INPUT', 'SELECT', 'TEXTAREA'].includes(e.target.tagName)
    )
      return
    if (e.key === '/') {
      e.preventDefault()
      search.focus()
    }
    if (e.key === 'ArrowLeft' || e.key === 'ArrowRight')
      seek(tick + (e.key === 'ArrowLeft' ? -1 : 1))
  })
  paint()
}
main().catch((e) => {
  $('panel').textContent = 'Unable to load the atlas. ' + e.message
  console.error(e)
})
