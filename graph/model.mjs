// Writes the two-word sculpture as ASCII STL, which GitHub shows as a 3D model you can turn.
// Here each letter pair is one solid (S/D, A/I, K/G ...) along a diagonal, so perspective does not break the words.
import { inked, FRONT, SIDE, WIDTH } from './words.js'
const A = inked(FRONT), B = inked(SIDE), N = FRONT.length, S = +(process.argv[2] || 1), key = (x, y, z) => `${x},${y},${z}`
const solid = new Set()
for (let row = 0; row < 7; row++) for (let i = 0; i < N; i++) {
  const seg = a => a.filter(v => v >= i * 6 && v < i * 6 + 5)
  for (const x of seg(A[row])) for (const y of seg(B[row])) solid.add(key(x, y, 6 - row))
}
// Join blocks into the biggest boxes that fit, then keep only faces that touch air.
const tris = [], half = (WIDTH - 1) / 2, axes = [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]]
for (const n of axes) {
  const ax = n.findIndex(Boolean), u = (ax + 1) % 3, v = (ax + 2) % 3, done = new Set()
  const face = p => solid.has(key(...p)) && !solid.has(key(...p.map((c, i) => c + n[i])))
  for (const k of [...solid].map(k => k.split(',').map(Number)).sort((a, b) => a[v] - b[v] || a[u] - b[u])) {
    const at = (i, j) => { const p = [...k]; p[u] += i; p[v] += j; return p }, free = (i, j) => face(at(i, j)) && !done.has(key(...at(i, j)))
    if (!free(0, 0)) continue
    let w = 1, h = 1; while (free(w, 0)) w++
    grow: for (;;) { for (let i = 0; i < w; i++) if (!free(i, h)) break grow; h++ }
    for (let i = 0; i < w; i++) for (let j = 0; j < h; j++) done.add(key(...at(i, j)))
    const c = (i, j) => { const p = [...k]; p[ax] += n[ax] > 0 ? 1 : 0; p[u] += i; p[v] += j; return `${(p[0] - half) * S} ${(p[1] - half) * S} ${p[2] * S}` }
    const q = [c(0, 0), c(w, 0), c(w, h), c(0, h)]; if (n[ax] < 0) q.reverse()
    for (const t of [[0, 1, 2], [0, 2, 3]]) tris.push(`facet normal ${n.join(' ')}\nouter loop\n${t.map(i => 'vertex ' + q[i]).join('\n')}\nendloop\nendfacet`)
  }
}
console.error(solid.size, 'blocks', tris.length, 'triangles')
console.log(`solid saksham_digital\n${tris.join('\n')}\nendsolid saksham_digital`)
