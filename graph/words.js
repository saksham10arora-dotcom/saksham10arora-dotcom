// The two words, and the block positions that satisfy both at once.
// Seen from the front only x matters, seen from the right only y matters, so a
// block may sit at (x, y, row) whenever x is inked in word A and y in word B.
const FONT = {
  S: ['.####', '#....', '#....', '.###.', '....#', '....#', '####.'],
  A: ['.###.', '#...#', '#...#', '#####', '#...#', '#...#', '#...#'],
  K: ['#...#', '#..#.', '#.#..', '##...', '#.#..', '#..#.', '#...#'],
  H: ['#...#', '#...#', '#...#', '#####', '#...#', '#...#', '#...#'],
  M: ['#...#', '##.##', '#.#.#', '#.#.#', '#...#', '#...#', '#...#'],
  D: ['####.', '#...#', '#...#', '#...#', '#...#', '#...#', '####.'],
  I: ['#####', '..#..', '..#..', '..#..', '..#..', '..#..', '#####'],
  G: ['.####', '#....', '#....', '#.###', '#...#', '#...#', '.###.'],
  T: ['#####', '..#..', '..#..', '..#..', '..#..', '..#..', '..#..'],
  L: ['#....', '#....', '#....', '#....', '#....', '#....', '#####'],
}
export const FRONT = 'SAKSHAM', SIDE = 'DIGITAL', WIDTH = FRONT.length * 6 - 1

export const inked = word => Array.from({ length: 7 }, (_, r) =>
  [...word].flatMap((c, i) => [...FONT[c][r]].flatMap((p, x) => (p === '#' ? [i * 6 + x] : []))))

export function rng(seed) {
  return () => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296 }
}
const shuffle = (a, r) => { a = [...a]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]] } return a }

// n = how many blocks each row has to place. Rows short of blocks borrow from the others.
export function place(n, seed = 11) {
  const r = rng(seed), A = inked(FRONT), B = inked(SIDE), out = []
  const need = A.map((a, i) => Math.max(a.length, B[i].length))
  let spare = n.reduce((s, v) => s + v, 0) - need.reduce((s, v) => s + v, 0)
  if (spare < 0) throw new Error('not enough active days to spell both words')
  const want = need.map((v, i) => { const extra = Math.min(Math.max(n[i] - v, 0), spare); spare -= extra; return v + extra })
  for (let i = 0; spare > 0; i = (i + 1) % 7) if (want[i] < A[i].length * B[i].length) { want[i]++; spare-- }
  A.forEach((a, row) => {
    const b = B[row], k = need[row], used = new Set(), cells = []
    const xs = shuffle(a, r), ys = shuffle(b, r)
    for (let i = 0; i < k; i++) { const c = [xs[i % xs.length], ys[i % ys.length]]; if (!used.has('' + c)) { used.add('' + c); cells.push(c) } }
    while (cells.length < want[row]) { const c = [a[Math.floor(r() * a.length)], b[Math.floor(r() * b.length)]]; if (!used.has('' + c)) { used.add('' + c); cells.push(c) } }
    for (const [x, y] of cells) out.push({ x, y, row })
  })
  return out
}
