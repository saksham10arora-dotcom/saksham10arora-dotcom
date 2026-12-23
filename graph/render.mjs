// node render.mjs still <theme> <t,t,...> [samples] [width]   |   node render.mjs loop <theme> <out.avif> [samples] [width] [fps]
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url'; import { execFileSync } from 'node:child_process'; import puppeteer from 'puppeteer-core'
const root = path.dirname(fileURLToPath(import.meta.url)), [mode, theme, arg, samples = 32, width = 1760, fps = 25] = process.argv.slice(2)
const mime = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.woff2': 'font/woff2' }; let file
const srv = http.createServer((q, s) => {
  if (q.url === '/favicon.ico') { s.statusCode = 204; return s.end() }
  if (q.method === 'POST') { const b = []; q.on('data', d => b.push(d)); q.on('end', () => { fs.writeFileSync(file, Buffer.concat(b)); s.end() }); return }
  const f = path.join(root, new URL(q.url, 'http://x').pathname.replace(/\/$/, '/index.html')); if (!f.startsWith(root) || !fs.existsSync(f)) { s.statusCode = 404; return s.end() }
  s.setHeader('content-type', mime[path.extname(f)] || 'application/octet-stream'); fs.createReadStream(f).pipe(s)
}); await new Promise(r => srv.listen(0, '127.0.0.1', r))
const mac = process.platform === 'darwin'
const b = await puppeteer.launch({ executablePath: process.env.CHROME || (mac ? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome' : '/usr/bin/google-chrome'), headless: true, protocolTimeout: 600000, args: ['--no-sandbox', '--ignore-gpu-blocklist', ...(mac ? ['--enable-gpu', '--use-angle=metal'] : ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'])] })
const p = await b.newPage(); p.on('pageerror', e => console.log('ERROR', e.message)); p.on('console', m => m.type() === 'error' && console.log(m.text()))
await p.goto(`http://127.0.0.1:${srv.address().port}/?theme=${theme}&w=${width}`); await p.waitForFunction('window.ready', { timeout: 60000 })
const dir = path.join(root, 'out', theme); fs.mkdirSync(dir, { recursive: true }); const take = async (t, f) => { file = f; await p.evaluate((t, n) => shot(t, n), t, +samples) }, t0 = Date.now()
if (mode === 'still') for (const t of arg.split(',')) await take(+t, path.join(dir, `still-${t}.png`))
else {
  const { DURATION, FLAT, UP, HOLD1, TURN, HOLD2 } = await p.evaluate(() => beats), ms = 1000 / fps, frames = [], hold = [[0, FLAT], [UP, HOLD1], [TURN, HOLD2]]
  for (let i = 0; i < DURATION * fps; i++) { const t = i / fps, h = hold.find(([a, z]) => t >= a && t < z), last = frames.at(-1); if (h && last?.h === h) last.d += ms; else frames.push({ t: h ? h[0] + 1e-6 : t, d: ms, h }) }
  for (const [i, f] of frames.entries()) { f.f = path.join(dir, `${String(i).padStart(4, '0')}.png`); await take(f.t, f.f); if (i % 40 === 0) 0 && console.log(theme, i, '/', frames.length, ((Date.now() - t0) / 1000).toFixed(0) + 's') }
  // Held frames repeat in the list, which costs the encoder almost nothing.
  const list = path.join(dir, 'list.txt'); fs.writeFileSync(list, frames.map(f => `file '${f.f}'\nduration ${f.d / 1000}`).join('\n') + `\nfile '${frames.at(-1).f}'\n`)
  // Colour and transparency are encoded apart, then joined. An AVIF alpha plane has to be greyscale, which only libaom writes.
  const ff = (...a) => execFileSync('ffmpeg', ['-nostdin', '-y', '-loglevel', 'error', ...a], { stdio: ['ignore', 'inherit', process.env.V ? 'inherit' : 'ignore'] })
  const src = ['-f', 'concat', '-safe', '0', '-i', list], tag = ['-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'iec61966-2-1'], c = path.join(dir, 'colour.mp4'), m = path.join(dir, 'alpha.mp4')
  ff(...src, '-vf', `fps=${fps},scale=out_color_matrix=bt709:out_range=tv,format=yuv420p`, '-c:v', 'libsvtav1', '-crf', process.env.CRF || '36', '-preset', '6', '-g', '999', ...tag, c)
  ff(...src, '-vf', `fps=${fps},format=rgba,alphaextract,format=gray,setparams=colorspace=bt709:color_primaries=bt709:color_trc=iec61966-2-1`, '-c:v', 'libaom-av1', '-cpu-used', '8', '-row-mt', '1', '-tiles', '4x2', '-crf', '44', '-b:v', '0', '-g', '999', ...tag, m)
  ff('-i', c, '-i', m, '-map', '0:v', '-map', '1:v', '-c', 'copy', '-loop', '0', arg)
  console.log(arg, (fs.statSync(arg).size / 1e6).toFixed(2) + ' MB')
}
console.log(((Date.now() - t0) / 1000).toFixed(1) + 's'); await b.close(); srv.close()
