import { readFileSync as read, writeFileSync as write } from 'node:fs'
import assert from 'node:assert/strict'
import { engine, metrics, regions } from '../web/model'
import { questions, events } from '../web/events'
const data = (p) => JSON.parse(read(p))
const c = data('data/countries.json'),
  panel = Array.from({ length: 10 }, (_, i) =>
    data('research/panel/' + String(i + 1).padStart(2, '0') + '.json'),
  )
const wasm = await WebAssembly.instantiate(read('web/atlas.wasm'), {})
assert.equal(WebAssembly.Module.imports(wasm.module).length, 0)
const forecast = engine(wasm.instance.exports, c, panel),
  ids = Object.keys(c)
const near = (a, b) =>
  assert(Math.abs(a - b) <= Math.max(Math.abs(a), 1) * 1e-10, a + ' vs ' + b)
const mean = (a) => a.reduce((q, v) => q + v, 0) / a.length
const rows = [['area', 'year', 'member_0_is_mean', ...metrics]],
  memberTotals = []
for (let n = 0; n <= 10; n++) {
  const totals = []
  for (let t = 0; t <= 100; t++) {
    const r = forecast('WLD', t, n)
    assert(r.every((x) => Number.isFinite(x) && x > 0))
    totals.push(r)
    rows.push(['WLD', 2026 + t, n, ...r])
    if (n === 0 && [0, 24, 49, 74, 100].includes(t))
      for (const i of ids) rows.push([i, 2026 + t, n, ...forecast(i, t, n)])
  }
  memberTotals.push(totals)
}
for (let t = 0; t <= 100; t++)
  for (let j = 0; j < 8; j++)
    near(memberTotals[0][t][j], mean(memberTotals.slice(1).map((a) => a[t][j])))
const checks = []
for (const [n, b] of panel.entries()) {
  const major = ids
    .filter((i) => c[i].r === n && c[i].gdp)
    .sort((a, b) => c[b].Medium[0] - c[a].Medium[0])[0]
  for (const i of ids) {
    const d = c[i],
      [a, e, l, m, h, k] = b.regions[d.r],
      v = a < 0 ? d.Low : d.High
    const at = (t) => d.Medium[t] * (1 - Math.abs(a)) + v[t] * Math.abs(a)
    const p = at(74) * Math.pow(at(74) / at(64), 2.5 * (1 - Math.exp(-26 / 25)))
    const r = forecast(i, 100, n + 1)
    near(p, r[0])
    if (d.gdp)
      near(
        ((p * d.gdp[0]) / d.gdp[2]) * (1 + e / 100) ** 24 * (1 + l / 100) ** 76,
        r[1],
      )
    else assert.equal(r[1], null)
    if (d.mil && d.gdp) near((r[1] * (d.mil[0] === 0 ? 0 : m)) / 100, r[2])
    else assert.equal(r[2], null)
    if (d.forces) near(((d.forces[0] * p) / d.forces[2]) * h, r[6])
    if (d.power) near(((d.power[0] * p) / 1e9) * (1 + k / 100) ** 100, r[3])
    if (i === major) checks.push([n + 1, i, p, r[1], (p * d.gdp[0]) / d.gdp[2]])
  }
}
const votes = panel.map((b) => b.events.concat(b.states))
const politics = questions.map((q, j) => {
  const v = votes.map((a) => a[j])
  return {
    question: q,
    year: events[j][0],
    mean: mean(v),
    min: Math.min(...v),
    max: Math.max(...v),
    members: v,
    leaveOneOut: v.map((_, i) => mean(v.filter((_, k) => k !== i))),
  }
})
const sensitive = politics.filter((r) =>
  r.leaveOneOut.some((v) => v > 50 !== r.mean > 50),
)
assert.deepEqual(
  sensitive.map((r) => r.question),
  [questions[16]],
)
const result = {
  areas: ids.length,
  coverage: metrics.map((k, j) => [
    k,
    ids.filter((i) => forecast(i, 0, 0)[j] != null).length,
  ]),
  checks,
  world: metrics.map((name, j) => {
    const vals = memberTotals.slice(1).map((a) => a[100][j])
    return {
      name,
      start: memberTotals[0][0][j],
      mean: mean(vals),
      min: Math.min(...vals),
      max: Math.max(...vals),
      leaveOneOut: vals.map((v) => (mean(vals) * 10 - v) / 9),
    }
  }),
  politics,
  indiaOverChina: panel.map(
    (_, n) => forecast('IND', 100, n + 1)[1] / forecast('CHN', 100, n + 1)[1],
  ),
}
write('data/audit.json', JSON.stringify(result, null, 2))
write('data/forecast.csv', rows.map((r) => r.join(',')).join('\n'))
write(
  'data/ballots.csv',
  [
    [
      'Question',
      'Illustrative year',
      'Mean',
      'Min',
      'Max',
      ...panel.map((b) => b.id),
    ].join(','),
    ...politics.map((r) =>
      [
        JSON.stringify(r.question),
        r.year,
        r.mean,
        r.min,
        r.max,
        ...r.members,
      ].join(','),
    ),
  ].join('\n'),
)
console.log(
  result.coverage,
  checks,
  result.world.map((r) => [r.name, r.mean, r.min, r.max]),
  politics.map((r, i) => [events[i][3], r.mean, r.min, r.max]),
  result.indiaOverChina,
)
