// Writes the two-word sculpture as ASCII STL, for GitHub's 3D viewer.
// The viewer opens looking down at 63.4 degrees, so this version is cut for that angle: it reads the first
// word as soon as it loads, and the second from directly behind (half a turn, which its play button does).
import { inked, FRONT, SIDE, WIDTH } from './words.js'
const A = inked(FRONT), B = inked(SIDE), key = p => p.join(), E = Math.atan2(2, 1)
// A cell is (column, height in word one, height in word two). From behind, columns run the other way.
const solid = new Set()
for (let c = 0; c < WIDTH; c++) for (let a = 0; a < 7; a++) for (let b = 0; b < 7; b++)
  if (A[6 - a].includes(c) && B[6 - b].includes(WIDTH - 1 - c)) solid.add(key([c, a, b]))
// Slanted so that the first height is "up" from the front view and the second is "up" from the back view.
// The camera sits five radii away, so columns narrow slightly as they get closer to it. That keeps letter sides edge-on.
const DIST = 5 * Math.hypot(WIDTH / 2, 7 / (2 * Math.cos(E)))
const place = ([c, a, b]) => { const y = (a - b) / (2 * Math.sin(E)), z = (a + b - 7) / (2 * Math.cos(E)); return [(c - WIDTH / 2) * (1 - z * Math.sin(E) / DIST), y, z].map(v => Math.round(v * 10)) }
const sub = (p, q) => p.map((v, i) => v - q[i]), cross = (p, q) => [p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0]]
const tris = []
for (const n of [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]]) {
  const ax = n.findIndex(Boolean), u = (ax + 1) % 3, v = (ax + 2) % 3, done = new Set()
  const face = p => solid.has(key(p)) && !solid.has(key(p.map((c, i) => c + n[i])))
  for (const k of [...solid].map(k => k.split(',').map(Number)).sort((p, q) => p[v] - q[v] || p[u] - q[u])) {
    // Grow the biggest rectangle of open faces from here, so flat areas cost two triangles.
    const at = (i, j) => { const p = [...k]; p[u] += i; p[v] += j; return p }, free = (i, j) => face(at(i, j)) && !done.has(key(at(i, j)))
    if (!free(0, 0)) continue
    let w = 1, h = 1; while (free(w, 0)) w++
    grow: for (;;) { for (let i = 0; i < w; i++) if (!free(i, h)) break grow; h++ }
    for (let i = 0; i < w; i++) for (let j = 0; j < h; j++) done.add(key(at(i, j)))
    const corner = (i, j) => { const p = at(i, j); p[ax] += n[ax] > 0 ? 1 : 0; return p }, mid = place([k[0] + .5, k[1] + .5, k[2] + .5])
    let q = [corner(0, 0), corner(w, 0), corner(w, h), corner(0, h)].map(place), m = cross(sub(q[1], q[0]), sub(q[2], q[0]))
    if (m.reduce((s, c, i) => s + c * (q[0][i] - mid[i]), 0) < 0) { q.reverse(); m = m.map(c => -c) }
    // Printed 100 times smaller: the viewer's floor grid has fixed 10-unit squares, so a tiny model sits inside one of them.
    const num = v => String(v / 100).replace('0.', '.'), l = Math.hypot(...m), nn = m.map(c => +(c / l).toFixed(2) + 0).join(' ')
    for (const t of [[0, 1, 2], [0, 2, 3]]) tris.push(`facet normal ${nn}\nouter loop\n${t.map(i => 'vertex ' + q[i].map(num).join(' ')).join('\n')}\nendloop\nendfacet`)
  }
}
console.error(solid.size, 'cells', tris.length, 'triangles')
console.log(`solid saksham_digital\n${tris.join('\n')}\nendsolid saksham_digital`)
