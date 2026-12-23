"""assets/goated.gif: big type in the calm middle of a sky of flowing strokes."""
from common import *; import sys
W, H, N = 1100, 500, 12; SX, SY = 550, 250
y, x = np.mgrid[0:H, 0:W].astype(np.float32)
def vortex(cx, cy, r, k, inward=.12):
    dx, dy = x - cx, (y - cy) * 1.25; d = np.hypot(dx, dy) + 1e-3; f = np.exp(-(d / r) ** 2) * k; return (-dy / d - inward * dx / d) * f, (dx / d - inward * dy / d) * f
vx = .35 + .25 * np.sin(y / 60 + x / 170); vy = .35 * np.sin(x / 120 + y / 95)
for v in [(SX, SY, 520, 3.2), (75, 85, 125, -2.6), (1030, 60, 115, -2.6), (1010, 440, 125, -2.6), (95, 420, 120, -2.6)]:
    a, b = vortex(*v); vx = vx + a; vy = vy + b
s = np.hypot(vx, vy); vx, vy = vx / s, vy / s
n = noise(H, W, 1.05, 3); L = 26; samples = [n]
for sg in (1, -1):
    px, py = x.copy(), y.copy(); run = []
    for i in range(L):
        ux, uy = map_xy(vx, px, py), map_xy(vy, px, py); px += sg * ux * 1.1; py += sg * uy * 1.1; run.append(map_xy(n, px, py))
    samples = samples + run if sg == 1 else run[::-1] + samples
A = np.stack(samples); u = np.arange(-L, L + 1) / L
D = np.hypot((x - SX) * .62, (y - SY) * 1.15); glow = ss(D, 170, 330); wob = noise(H, W, 40, 8) * .25
paper, blue, navy = hexc('#f4f0e4'), hexc('#2f6fb7'), hexc('#123a73')
black = hexc('#12131c')
SER = SUP + 'Bodoni 72.ttc'
def word(items): t = text_mask(W, H, items); return t, ss(blur(t, 4), .05, .2)
top = [('wait,', SER, 128, 2, 283, 178, 'ls', 0), ('i am', SER, 128, 2, 563, 178, 'ls', 0)]
w1 = word(top[:1]); w2 = word(top + [('goated.', SER, 284, 2, 540, 395, 'ms', 0)])
sky = []
for f in range(N):
    k = (.5 + .5 * np.cos(np.pi * u)) * (1 + .95 * np.cos(TAU * (u * 1.4 - f / N))); a = np.tensordot(k.astype(np.float32), A, 1) / np.sqrt((k ** 2).sum()); a = a / 1.9 + wob
    t1 = ss(a - 1.25 + glow * 1.45, -.16, .16); t2 = ss(a - 1.75 + glow * 1.0, -.16, .16); c = over(np.broadcast_to(paper, (H, W, 3)), blue, t1 * ss(D, 120, 200)); sky.append(over(c, navy, t2 * ss(D, 160, 260)))
frames = []
for f in range(36):
    c = sky[f % N]; t, h = (w1 if f < 11 else w2); c = over(c, paper, h * .92); frames.append(over(c, black, t))
if len(sys.argv) > 1 and sys.argv[1] == 'test': img(np.concatenate([frames[3], frames[20]])).save('t-goated.png')
else: gif(frames, 'goated.gif', 10, 12)
