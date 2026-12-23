"""assets/goated.gif: an engraved figure under a sky of flowing strokes."""
from common import *; import sys
W, H, N = 1100, 500, 12; SX, SY = 745, 235
y, x = np.mgrid[0:H, 0:W].astype(np.float32)
def vortex(cx, cy, r, k, inward=.12):
    dx, dy = x - cx, (y - cy) * 1.25; d = np.hypot(dx, dy) + 1e-3; f = np.exp(-(d / r) ** 2) * k; return (-dy / d - inward * dx / d) * f, (dx / d - inward * dy / d) * f
vx = .35 + .25 * np.sin(y / 60 + x / 170); vy = .35 * np.sin(x / 120 + y / 95)
for v in [(SX, SY, 430, 3.2), (120, 90, 120, -2.4), (1050, 40, 105, -2.6), (1030, 455, 120, -2.6), (330, 420, 120, 2.2)]:
    a, b = vortex(*v); vx = vx + a; vy = vy + b
s = np.hypot(vx, vy); vx, vy = vx / s, vy / s
n = noise(H, W, 1.05, 3); L = 26; samples = [n]
for sg in (1, -1):
    px, py = x.copy(), y.copy(); run = []
    for i in range(L):
        ux, uy = map_xy(vx, px, py), map_xy(vy, px, py); px += sg * ux * 1.1; py += sg * uy * 1.1; run.append(map_xy(n, px, py))
    samples = samples + run if sg == 1 else run[::-1] + samples
A = np.stack(samples); u = np.arange(-L, L + 1) / L
D = np.hypot(x - SX, (y - SY) * 1.15); glow = ss(D, 190, 380); wob = noise(H, W, 40, 8) * .25
paper, blue, navy = hexc('#f4f0e4'), hexc('#2f6fb7'), hexc('#123a73')
# the figure, mirrored so he faces the sun
P, M = cut('av'); q = 520 / 460; P, M = [ImageOps.mirror(i).resize((int(460 * q), 520), Image.LANCZOS) for i in (P, M)]
F = np.zeros((H, W), np.float32); m = F.copy(); ox, oy = -25, 12; hh, ww = H - oy, P.width + ox
F[oy:, :ww] = arr(ImageOps.autocontrast(P.convert('L'), cutoff=1, mask=M.point(lambda p: 255 * (p > 128))).filter(ImageFilter.UnsharpMask(6, 150, 0)))[:hh, -ox:]; m[oy:, :ww] = arr(M)[:hh, -ox:]
def up(a): return arr(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize((W * 2, H * 2), Image.BICUBIC))
F2 = up(F) ** .82; B = blur(F2, 9); Y, X = np.mgrid[0:H * 2, 0:W * 2].astype(np.float32); tri = lambda p: np.abs((p % 1) * 2 - 1); dk = 1 - F2
l1 = tri((Y + .18 * X - 46 * B) / 8.4); l2 = tri((.8 * Y - X + 30 * B) / 9.5)
ink = np.maximum(ss(dk * 1.12 - l1, -.08, .10), ss((dk - .52) * 1.9 - l2, -.08, .10)); ink = np.maximum(ink, ss(dk, .88, .97)); ink = arr(img(ink).resize((W, H), Image.LANCZOS))
mk = ss(m, .4, .6); halo = ss(blur(mk, 4.5), .06, .16); black = hexc('#12131c')
SER = SUP + 'Bodoni 72.ttc'
def word(items): t = text_mask(W, H, items); return t, ss(blur(t, 4), .05, .2)
w1 = word([('wait,', SER, 84, 2, 492, 150, 'ls', 0)]); w2 = word([('wait,', SER, 84, 2, 492, 150, 'ls', 0), ('i am', SER, 84, 2, 673, 150, 'ls', 0), ('goated.', SER, 194, 2, 478, 306, 'ls', 0)])
sky = []
for f in range(N):
    k = (.5 + .5 * np.cos(np.pi * u)) * (1 + .95 * np.cos(TAU * (u * 1.4 - f / N))); a = np.tensordot(k.astype(np.float32), A, 1) / np.sqrt((k ** 2).sum()); a = a / 1.9 + wob
    t1 = ss(a - 1.25 + glow * 1.45, -.16, .16); t2 = ss(a - 1.75 + glow * 1.0, -.16, .16); c = over(np.broadcast_to(paper, (H, W, 3)), blue, t1 * ss(D, 120, 200)); sky.append(over(c, navy, t2 * ss(D, 160, 260)))
frames = []
for f in range(36):
    c = sky[f % N]; t, h = (w1 if f < 11 else w2); c = over(c, paper, h * .92); c = over(c, black, t); c = over(c, paper, halo); c = over(c, over(np.broadcast_to(paper, (H, W, 3)), black, ink), mk); frames.append(c)
if len(sys.argv) > 1 and sys.argv[1] == 'test': img(np.concatenate([frames[3], frames[20]])).save('t-goated.png')
else: gif(frames, 'goated.gif', 10, 12)
