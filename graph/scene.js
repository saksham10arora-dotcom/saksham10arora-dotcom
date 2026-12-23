import * as THREE from 'three'
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js'
import { place, rng, WIDTH } from './words.js'

const q = new URLSearchParams(location.search), DARK = q.get('theme') !== 'light', W = +q.get('w') || 1760, H = Math.round(W * 0.36 / 2) * 2
const THEME = DARK
  ? { level: ['#151b23', '#033a16', '#196c2e', '#2ea043', '#56d364'], lit: ['#1f9e41', '#27b84c', '#34d058', '#4ee672', '#86ff9f'], text: '#f0f6fc', dim: '#9198a1', shadow: 0.55 }
  : { level: ['#eff2f5', '#aceebb', '#4ac26b', '#2da44e', '#116329'], lit: ['#7ee89a', '#4fd675', '#2fc05a', '#1fa348', '#15803a'], text: '#1f2328', dim: '#59636e', shadow: 0.34 }
const LEVEL = { NONE: 0, FIRST_QUARTILE: 1, SECOND_QUARTILE: 2, THIRD_QUARTILE: 3, FOURTH_QUARTILE: 4 }
export const DURATION = 14
const FLAT = 2.2, UP = 5.4, HOLD1 = 7.0, TURN = 9.8, HOLD2 = 11.4 // the beats, in seconds

const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), mix = (a, b, t) => a + (b - a) * t
const ease = t => { t = clamp(t); return t < 0.5 ? 8 * t ** 4 : 1 - (-2 * t + 2) ** 4 / 2 }
const soft = t => { t = clamp(t); return t * t * (3 - 2 * t) }

const cal = (await (await fetch('days.json')).json()).data.user.contributionsCollection.contributionCalendar
const days = cal.weeks.flatMap((w, week) => w.contributionDays.map(d => ({ week, row: d.weekday, count: d.contributionCount, level: LEVEL[d.contributionLevel], date: d.date })))
const WEEKS = cal.weeks.length, r = rng(5)

// Every active day gets a seat. Its weekday row becomes its height, so the graph literally stands up.
const active = days.filter(d => d.level), perRow = Array.from({ length: 7 }, (_, i) => active.filter(d => d.row === i).length)
const seats = place(perRow), ranked = [...active].sort((a, b) => a.count - b.count)
ranked.forEach((d, i) => { d.rank = i / ranked.length })
const queue = [...active].sort((a, b) => a.row - b.row || a.week - b.week)
seats.sort((a, b) => a.row - b.row || a.x - b.x).forEach((s, i) => { queue[i].seat = s })
for (const d of days) {
  d.from = new THREE.Vector3(d.week - (WEEKS - 1) / 2, 3 - d.row, 0)
  d.to = d.seat ? new THREE.Vector3(d.seat.x - (WIDTH - 1) / 2, d.seat.y - (WIDTH - 1) / 2, 6 - d.seat.row) : d.from
  d.c0 = new THREE.Color(THEME.level[d.level])
  const k = (d.rank ?? 0) * 3.999, i = Math.floor(k); d.c1 = new THREE.Color(THEME.lit[i]).lerp(new THREE.Color(THEME.lit[i + 1]), k - i)
  d.delay = clamp(0.62 * (d.week / WEEKS) + 0.38 * r()); d.axis = r() < 0.5 ? new THREE.Vector3(1, 0, 0) : new THREE.Vector3(0, 1, 0); d.spin = (r() < 0.5 ? -1 : 1) * Math.PI / 2 * (1 + Math.floor(r() * 2))
}

const renderer = new THREE.WebGLRenderer({ alpha: true, antialias: false, preserveDrawingBuffer: true })
renderer.setSize(W, H, false); renderer.setPixelRatio(1); renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.BasicShadowMap; renderer.setClearColor(0, 0); renderer.autoClear = false
const scene = new THREE.Scene(), camera = new THREE.OrthographicCamera(-1, 1, 1, -1, 1, 400)
const flat = { value: 1 }
const mat = new THREE.MeshLambertMaterial({ color: '#fff' })
mat.onBeforeCompile = s => { s.uniforms.uFlat = flat; s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uFlat;').replace('#include <opaque_fragment>', 'outgoingLight = mix(outgoingLight, diffuseColor.rgb, uFlat);\n#include <opaque_fragment>') }
const mesh = new THREE.InstancedMesh(new RoundedBoxGeometry(1, 1, 1, 3, 0.13), mat, days.length)
mesh.castShadow = mesh.receiveShadow = true; mesh.frustumCulled = false; scene.add(mesh)
const ground = new THREE.Mesh(new THREE.PlaneGeometry(200, 200), new THREE.ShadowMaterial({ opacity: 1 })); ground.receiveShadow = true;
ground.material.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('void main() {', 'varying vec2 vG;\nvoid main() { vG = position.xy;'); s.fragmentShader = s.fragmentShader.replace('void main() {', 'varying vec2 vG;\nvoid main() {').replace('#include <fog_fragment>', 'gl_FragColor.a *= 1. - smoothstep(19., 31., length(vG));\n#include <fog_fragment>') }; ground.position.z = -0.56; scene.add(ground)
const light = new THREE.DirectionalLight('#fff', 1); light.castShadow = true; light.shadow.mapSize.set(2048, 2048); light.shadow.bias = -0.0006; light.shadow.normalBias = 0.03
Object.assign(light.shadow.camera, { left: -38, right: 38, top: 38, bottom: -38, near: 1, far: 160 }); scene.add(light, light.target, new THREE.AmbientLight('#fff', 1.15))

// Many jittered lights averaged together: one soft sun plus an even sky, which gives real ambient occlusion.
const half = { type: THREE.HalfFloatType, colorSpace: THREE.LinearSRGBColorSpace }
const one = new THREE.WebGLRenderTarget(W, H, { ...half, samples: 4 }), sum = new THREE.WebGLRenderTarget(W, H, { type: THREE.FloatType })
const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)), qs = new THREE.Scene().add(quad), qc = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1)
const vs = 'varying vec2 v; void main(){ v = uv; gl_Position = vec4(position.xy, 0., 1.); }'
const add = new THREE.ShaderMaterial({ uniforms: { t: { value: one.texture }, k: { value: 1 } }, vertexShader: vs, fragmentShader: 'varying vec2 v; uniform sampler2D t; uniform float k; void main(){ gl_FragColor = texture2D(t, v) * k; }', blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneFactor, depthTest: false, depthWrite: false, transparent: true })
const show = new THREE.ShaderMaterial({ uniforms: { t: { value: sum.texture } }, vertexShader: vs, fragmentShader: `varying vec2 v; uniform sampler2D t; void main(){ vec4 c = texture2D(t, v); vec3 a = c.a > 0. ? c.rgb / c.a : vec3(0.); a = clamp(a, 0., 1.); a = mix(a * 12.92, 1.055 * pow(a, vec3(1. / 2.4)) - .055, step(.0031308, a)); gl_FragColor = vec4(a * c.a, c.a); }`, depthTest: false, depthWrite: false, blending: THREE.NoBlending })

const halton = (i, b) => { let f = 1, x = 0; while (i > 0) { f /= b; x += f * (i % b); i = Math.floor(i / b) } return x }
const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), P = new THREE.Vector3(), S = new THREE.Vector3(), C = new THREE.Color()

function pose(t) {
  // 0 = the flat graph, 1 = standing up
  const rise = t < UP ? (t - FLAT) / (UP - FLAT) : t < HOLD2 ? 1 : 1 - (t - HOLD2) / (DURATION - HOLD2)
  const turn = t < HOLD1 ? 0 : t < TURN ? ease((t - HOLD1) / (TURN - HOLD1)) : 1, p = (t - HOLD2) / (DURATION - HOLD2)
  // Coming back it swings round first and tilts up after, so the long side never points up the frame.
  const back = t < HOLD2 ? 0 : ease(p * 1.45), up = t < HOLD2 ? 0 : ease((p - 0.16) / 0.82)
  const tilt = t < UP ? 1 - ease((t - FLAT) / (UP - FLAT)) : up, az = (turn - back) * Math.PI / 2
  const lift = t > HOLD1 && t < TURN ? Math.sin(Math.PI * turn) * 0.27 : 0, el = clamp(tilt * Math.PI / 2 + lift, 0, Math.PI / 2)
  const depth = 1 - 0.68 * Math.sin(el) ** 2
  days.forEach((d, i) => {
    const raw = clamp((rise - d.delay * 0.34) / 0.62), k = ease(raw), size = d.seat ? mix(0.77, 0.93, k) : 0.77 * (1 - soft(rise * 4))
    P.lerpVectors(d.from, d.to, k); P.y = mix(d.from.y, d.to.y, k * depth); P.z += Math.sin(Math.PI * k) * 2.2
    Q.setFromAxisAngle(d.axis, d.seat ? d.spin * k : 0)
    // thin tile while flat, full cube once it moves (scale is in the block's own axes, so only grow before it turns)
    S.set(size, size, d.seat ? mix(0.06, size, soft(rise * 5)) : 0.06 * (size > 0.01 ? 1 : 0)); if (size < 0.01) S.setScalar(0)
    mesh.setMatrixAt(i, M.compose(P, Q, S)); mesh.setColorAt(i, C.copy(d.c0).lerp(d.c1, d.seat ? soft(raw * 1.4) : 0))
  })
  mesh.instanceMatrix.needsUpdate = mesh.instanceColor.needsUpdate = true
  flat.value = 1 - soft(rise * 5)
  const diag = Math.abs(Math.sin(2 * az)), span = mix(mix(45, 57.5, tilt), 66, clamp(Math.max(diag * (1 - tilt), 1.5 * Math.sin(Math.PI * clamp(tilt))))) + 12 * diag * Math.sin(Math.PI * clamp(tilt))
  const dir = new THREE.Vector3(Math.sin(az) * Math.cos(el), -Math.cos(az) * Math.cos(el), Math.sin(el)), mid = new THREE.Vector3(0, 0, mix(3, 0, tilt))
  camera.position.copy(mid).addScaledVector(dir, 150); camera.up.set(-Math.sin(az) * Math.sin(el), Math.cos(az) * Math.sin(el), Math.cos(el)); camera.lookAt(mid)
  camera.right = span / 2; camera.left = -span / 2; camera.top = span / 2 * H / W; camera.bottom = -camera.top; camera.updateProjectionMatrix(); camera.updateMatrixWorld()
  return { rise, az, el, span }
}

function draw(t, n) {
  const s = pose(t); if (s.rise <= 0) n = 1
  renderer.setRenderTarget(sum); renderer.clear()
  ground.visible = s.rise > 0 && s.el > 0.004
  const sun = new THREE.Vector3(0.52, -0.62, 0.78).normalize(), base = camera.projectionMatrix.clone()
  for (let i = 0; i < n; i++) {
    const u = halton(i + 1, 2), v = halton(i + 1, 3), isSun = i % 2 === 0, d = new THREE.Vector3()
    if (isSun) d.copy(sun).add(new THREE.Vector3(u - 0.5, v - 0.5, halton(i + 1, 5) - 0.5).multiplyScalar(0.28))
    else { const z = mix(0.12, 1, v), a = u * Math.PI * 2, c = Math.sqrt(1 - z * z); d.set(Math.cos(a) * c, Math.sin(a) * c, z) }
    d.normalize(); light.position.copy(d).multiplyScalar(80); light.intensity = (isSun ? 2.3 : 2.0) * Math.PI / 2 * 0.66
    ground.material.opacity = THEME.shadow * (isSun ? 1 : 0.8)
    camera.projectionMatrix.copy(base); if (n > 1) { camera.projectionMatrix.elements[12] += (halton(i + 1, 7) - 0.5) * 2 / W; camera.projectionMatrix.elements[13] += (halton(i + 1, 11) - 0.5) * 2 / H }
    camera.projectionMatrixInverse.copy(camera.projectionMatrix).invert()
    renderer.setRenderTarget(one); renderer.clear(); renderer.render(scene, camera)
    quad.material = add; add.uniforms.k.value = 1 / n; renderer.setRenderTarget(sum); renderer.render(qs, qc)
  }
  quad.material = show; renderer.setRenderTarget(null); renderer.clear(); renderer.render(qs, qc)
  return s
}

const out = document.createElement('canvas'); out.width = W; out.height = H; document.body.append(out); const g = out.getContext('2d')
await document.fonts.load('20px G')
function labels(rise, span) {
  const a = 1 - soft(rise * 7); if (a <= 0) return
  const u = W / span, X = w => W / 2 + (w - (WEEKS - 1) / 2) * u, Y = row => H / 2 + (row - 3) * u, px = u * 0.88
  g.globalAlpha = a; g.textBaseline = 'middle'; g.fillStyle = THEME.text; g.font = `${px * 1.12}px G`
  g.fillText(`${cal.totalContributions.toLocaleString('en-US')} contributions in the last year`, X(-0.45), Y(-3.6))
  g.font = `${px * 0.88}px G`; g.fillStyle = THEME.text; let last = -1, lastWeek = -9
  cal.weeks.forEach((w, i) => { const m = new Date(w.contributionDays[0].date).getUTCMonth(); if (m !== last) { if (i - lastWeek > 2 && i < WEEKS - 2) { g.fillText(new Date(w.contributionDays[0].date).toLocaleString('en-US', { month: 'short', timeZone: 'UTC' }), X(i - 0.4), Y(-1.35)); lastWeek = i } last = m } })
  g.fillStyle = THEME.dim; const x0 = X(WEEKS - 1) + 0.4 * u; g.textAlign = 'right'; g.fillText('More', x0, Y(8)); const x1 = x0 - g.measureText('More').width - 0.45 * u
  for (let i = 4; i >= 0; i--) { g.fillStyle = THEME.level[i]; g.beginPath(); g.roundRect(x1 - (5 - i) * u + 0.2 * u, Y(8) - 0.385 * u, 0.77 * u, 0.77 * u, 0.13 * u); g.fill() }
  g.fillStyle = THEME.dim; g.fillText('Less', x1 - 5 * u - 0.2 * u, Y(8)); g.textAlign = 'left'; g.globalAlpha = 1
}
window.shot = async (t, n) => {
  const s = draw(t, n); g.clearRect(0, 0, W, H); g.drawImage(renderer.domElement, 0, 0); labels(s.rise, s.span)
  const b = await new Promise(ok => out.toBlob(ok, 'image/png')); await fetch('/frame', { method: 'POST', body: b })
}
window.beats = { DURATION, FLAT, UP, HOLD1, TURN, HOLD2 }; window.ready = true
