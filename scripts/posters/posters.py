"""assets/poster-*.gif: three tall collage posters. python3 posters.py degrees|data|drums [test]"""
from common import *; import sys
W, H = 440, 780; which, test = sys.argv[1], len(sys.argv) > 2
y, x = np.mgrid[0:H, 0:W].astype(np.float32); IMP = SUP + 'Impact.ttf'; HN = SYS + 'HelveticaNeue.ttc'; ANB = SUP + 'Arial Narrow Bold.ttf'
def place(im, m, w, ox, oy):
    h = int(im.height * w / im.width); im, m = im.resize((w, h), Image.LANCZOS), m.resize((w, h), Image.LANCZOS); C, K = Image.new('RGB', (W, H)), Image.new('L', (W, H)); C.paste(im, (ox, oy)); K.paste(m, (ox, oy)); return arr(C), arr(K)
grain = noise(H, W, .6, 1)
def degrees():
    N = 24; P, M = cut('av'); G = ImageOps.autocontrast(P.convert('L'), cutoff=1, mask=M.point(lambda p: 255 * (p > 128)))
    g, m = place(G.convert('RGB'), M, 478, -44, 352); g = blur(g[..., 0], 1.6); m = ss(m, .4, .6); edge = blur(m, 16)
    heat = [(0, '#1b0a5e'), (.16, '#5a17c9'), (.32, '#d414a6'), (.5, '#ff3b2f'), (.68, '#ff8a00'), (.84, '#ffd800'), (1, '#fffbe0')]
    st = np.random.default_rng(5); stars = [(st.integers(0, W), st.integers(0, H), st.random(), st.random()) for _ in range(150)]
    big = [('TWO', IMP, 128, 0, 220, 118, 'ms', 0), ('DEGREES', IMP, 128, 0, 220, 238, 'ms', 0), ('AT ONCE', IMP, 128, 0, 220, 358, 'ms', 0)]; T = text_mask(W, H, big)
    lab = text_mask(W, H, [('BS DATA SCIENCE', ANB, 21, 0, 34, 716, 'ls', 0), ('IIT MADRAS', ANB, 21, 0, 34, 740, 'ls', 0), ('BTECH CSE', ANB, 21, 0, 406, 716, 'rs', 0), ('GGSIPU', ANB, 21, 0, 406, 740, 'rs', 0)])
    a1, a2 = noise(H, W, 55, 2), noise(H, W, 70, 9); drip = blur(np.repeat(noise(1, W, 0, 4), 9, 0), 5)[4]; drip = (drip - drip.min()) / (drip.max() - drip.min())
    out = []
    for f in range(N):
        p = f / N; w = (y + 46 * a1 + 30 * np.sin(x / 70 + TAU * p) + 22 * a2 * np.cos(TAU * p)) / 128; b = .5 + .5 * np.sin(TAU * w)
        c = ramp(b, [(0, '#050608'), (.42, '#07130c'), (.62, '#0c6b34'), (.76, '#35c06a'), (.86, '#8f7bea'), (1, '#c79bff')]); c = c * (1 + .10 * grain[..., None])
        for sx, sy, r, q in stars:
            v = .35 + .65 * (.5 + .5 * np.sin(TAU * (p + q))); z = 1 if r < .85 else 2; c[sy:sy + z, sx:sx + z] = c[sy:sy + z, sx:sx + z] * (1 - v) + v
        c = over(c, hexc('#eaf56b'), T)
        y0 = 668 + 60 * drip[None, :] + 0 * y; st_ = 1 + 1.5 * drip[None, :]; yy = np.where(y > y0, y0 + (y - y0) / st_ / 1.6, y); gg, mm = map_xy(g, x + 3 * np.sin(yy / 24 + TAU * p), yy), map_xy(m, x + 3 * np.sin(yy / 24 + TAU * p), yy)
        t = gg * .74 + .14 + .12 * np.sin(TAU * (gg * 1.6 - p)) + .05 * np.sin(yy / 30 + TAU * p); q = np.floor(t * 14) / 14 * .55 + t * .45; hc = ramp(q, heat); ring = ss(blur(mm, 3), .06, .2) * (1 - mm)
        c = over(c, hexc('#ffffff'), ring); c = over(c, hc, mm); c = c * (1 - lab_bg[..., None] * .82); c = over(c, 1, lab); out.append(c)
    return out, 12, 40
lab_bg = ((y > 690) & (y < 752) & (((x > 24) & (x < 192)) | ((x > 292) & (x < 416)))).astype(np.float32)
def halftone(g, s, ang, X=None, Y=None):
    a = np.deg2rad(ang); X, Y = (x if X is None else X), (y if Y is None else Y); u, v = (X * np.cos(a) + Y * np.sin(a)) / s, (-X * np.sin(a) + Y * np.cos(a)) / s; d = np.cos(TAU * u) * np.cos(TAU * v) * .5 + .5; return ss((1 - g) - d, -.12, .12)
def data():
    N = 20; P, M = cut('saksham-arora'); blue, cream, pink, ink = map(hexc, ('#2438c9', '#f3ead2', '#ff6fae', '#14131f'))
    a1, a2 = noise(H, W, 38, 2), noise(H, W, 18, 7); hz = noise(H, W, 2.2, 6); hz2 = np.stack([blur(noise(H, W, 0, 11), 1)] * 1)[0]
    # framed close-up: x 200..620, y 210..470 of the 800px photo
    fx, fy, fw, fh = 26, 232, 388, 330; crop = ImageOps.autocontrast(P.convert('L').crop((262, 118, 662, 118 + int(400 * fh / fw))).resize((fw, fh), Image.LANCZOS), cutoff=1).filter(ImageFilter.UnsharpMask(5, 120, 0)); g = arr(crop); k = arr(M.crop((262, 118, 662, 118 + int(400 * fh / fw))).resize((fw, fh), Image.LANCZOS))
    yy, xx = np.mgrid[0:fh, 0:fw].astype(np.float32); body = halftone(np.clip(g ** .75 * 1.12, 0, 1), 4.2, 28, xx, yy); q = 388 / 400
    def shape(polys, grow=0):  # smooth closed curves through the points, at 4x
        m = Image.new('L', (fw * 4, fh * 4)); d = ImageDraw.Draw(m)
        for poly in polys:
            P4 = np.array(poly, np.float32); n = len(P4); pts4 = []
            for i in range(n):
                a, b, c_, e = P4[i - 1], P4[i], P4[(i + 1) % n], P4[(i + 2) % n]
                for t in np.linspace(0, 1, 10, endpoint=False): pts4.append(.5 * (2 * b + (c_ - a) * t + (2 * a - 5 * b + 4 * c_ - e) * t * t + (3 * b - a - 3 * c_ + e) * t ** 3))
            pts4 = [((px - 262) * q * 4, (py - 118) * q * 4) for px, py in pts4]; d.polygon(pts4, fill=255)
            if grow: d.line(pts4 + pts4[:2], fill=255, width=grow * 8, joint='curve')
        return arr(m.resize((fw, fh), Image.LANCZOS))
    lens, frame, halo = shape(LENS), shape([FRAME]), shape([FRAME], 2)
    wear = ss(noise(H, W, 1.3, 21) + .5 * noise(H, W, 9, 22), 1.5, 1.9)
    T = text_mask(W, H, [('I SAW IT IN', IMP, 76, 0, 220, 640, 'ms', 0), ('THE DATA', IMP, 104, 0, 220, 738, 'ms', 0)]); pinkm = np.zeros((H, W), np.float32)
    lab = Image.new('RGBA', (W * 2, H * 2)); d = ImageDraw.Draw(lab); d.rectangle((476, 44, 852, 400), fill='#ffe9f0')
    for i, l in enumerate(['train.', 'test.', 'touch', 'grass.']): d.text((500, 58 + i * 78), l, font=font(HN, 84, 1), fill='#14131f')
    lab = lab.rotate(-3, center=(660, 220), resample=Image.BICUBIC).resize((W, H), Image.LANCZOS); L = arr(lab)
    blk = Image.new('RGBA', (W * 2, H * 2)); d = ImageDraw.Draw(blk); d.rectangle((48, 60, 400, 420), fill='#2411c4')
    for i, (l, dx) in enumerate([('read it', 0), ('break it', 70), ('fix it', 18), ('post it', 50), ('anyway', 92)]): d.text((66 + dx, 74 + i * 64), l, font=font(HN, 62, 0), fill='#ffffff')
    blk = arr(blk.rotate(2, center=(224, 240), resample=Image.BICUBIC).resize((W, H), Image.LANCZOS)); rs = np.random.default_rng(3); pts = [(rs.random(), rs.normal(0, .10)) for _ in range(60)]; out = []
    for f in range(N):
        p = f / N; r = .5 + .5 * np.sin(TAU * (y / 210 + .22 * a1 + .08 * np.sin(x / 60 + TAU * p))); c = ramp(r, [(0, '#5a6fd6'), (.35, '#8f7fd8'), (.6, '#c9a0c9'), (.8, '#d8d27a'), (1, '#7fb08a')]); rip = ss(np.roll(hz, int(round(W * 0)), 1) + .8 * np.sin(y / 3.2 + 5 * a2 + TAU * p), .9, 1.5); c = over(c, hexc('#3b4bb8'), rip * .75); c = c * (1 + .09 * grain[..., None])
        fr = np.zeros((H, W), np.float32); fr[fy - 12:fy + fh + 206, fx - 12:fx + fw + 12] = 1; per = ((np.hypot((x - 7) % 14 - 7, np.minimum(np.abs(y - (fy - 12)), np.abs(y - (fy + fh + 206)))) < 4) | (np.hypot((y - 3) % 14 - 7, np.minimum(np.abs(x - (fx - 12)), np.abs(x - (fx + fw + 11)))) < 4)); c = over(c, cream, fr * (1 - per))
        Z = over(np.broadcast_to(cream, (fh, fw, 3)), blue, (1 - k) * (ss(.5 + .5 * np.sin(yy / 2.4 + 3 * np.sin(xx / 40 + TAU * p)), .35, .65))); Z = over(Z, cream, k); Z = over(Z, pink, k * ss(g, .30, .55) * (1 - ss(g, .62, .85)) * .55); Z = over(Z, ink, body * k)
        sc = Image.new('RGB', (fw * 2, fh * 2), '#1a1f8f'); d = ImageDraw.Draw(sc); grow = min(1, p * 1.7)
        # one chart, seen through both lenses, tilted the way the glasses sit
        at = lambda u, v: (((BOX[0] + BOX[2] * u) - 262) * q * 2, ((BOX[1] + BOX[3] * v + BOX[2] * u * .055) - 118) * q * 2)
        for i in range(1, 13): d.line((*at(i / 13, -.2), *at(i / 13, 1.2)), fill='#3f49d6', width=2)
        for i in range(0, 6): d.line((*at(0, i / 5), *at(1, i / 5)), fill='#3f49d6', width=2)
        d.line((*at(.03, .86), *at(.03 + .94 * grow, .86 - .74 * grow)), fill='#ff4d8d', width=7)
        for u, e in pts:
            if u < grow: X0, Y0 = at(.03 + .94 * u, .86 - .74 * u + e); d.ellipse((X0 - 6, Y0 - 6, X0 + 6, Y0 + 6), fill='#ffe45c')
        Z = over(Z, cream, halo); Z = over(Z, ink, frame); Z = over(Z, arr(sc.resize((fw, fh), Image.LANCZOS)), lens); c[fy:fy + fh, fx:fx + fw] = Z
        bar = ((y > fy + fh + 8) & (y < fy + fh + 196) & (x > fx) & (x < fx + fw)).astype(np.float32); c = over(c, blue, bar * (1 - .9 * wear)); c = over(c, cream, T * (1 - .8 * wear)); c = over(c, L[..., :3], L[..., 3]); c = over(c, blk[..., :3], blk[..., 3]); out.append(c)
    return out, 10, 96
# traced from the glasses in the photo
FRAME = [(352, 297), (380, 297), (420, 301), (448, 311), (466, 316), (484, 313), (510, 310), (545, 311), (592, 320), (588, 345), (577, 370), (568, 388), (548, 394), (518, 393), (499, 387), (490, 366), (484, 344), (472, 335), (462, 339), (450, 356), (440, 374), (426, 382), (398, 381), (372, 374), (361, 358), (357, 325)]
LENS = [[(367, 306), (395, 304), (428, 308), (450, 318), (452, 332), (443, 354), (431, 371), (412, 375), (390, 373), (373, 366), (367, 350), (364, 325)], [(491, 319), (515, 316), (548, 317), (578, 323), (579, 338), (571, 364), (561, 384), (540, 387), (515, 385), (502, 375), (495, 352), (488, 332)]]; BOX = (363, 303, 217, 78)
def drums():
    N = 16; red, cream, ink = map(hexc, ('#ff3a1f', '#fff1d0', '#120a0c')); out = []; T = text_mask(W, H, [('GRADE 8', IMP, 122, 0, 24, 128, 'ls', 0), ('DRUMS', IMP, 144, 0, 22, 262, 'ls', 0)]); S = text_mask(W, H, [('sorry,', HN, 46, 1, 30, 676, 'ls', 0), ('neighbours.', HN, 46, 1, 30, 722, 'ls', 0)]); Sh = ss(blur(T, 4), .05, .2)
    for f in range(N):
        p = f / N; hit = np.exp(-4.5 * p); cx, cy = 288, 470; dx, dy = x - cx, y - cy
        tilt = .30 + .13 * np.sin(TAU * p) * np.exp(-1.2 * p) * (1 - p) ; rot = -.18 + .10 * np.sin(TAU * p) * (1 - p); u, v = dx * np.cos(rot) + dy * np.sin(rot), (-dx * np.sin(rot) + dy * np.cos(rot)) / tilt
        R0 = np.hypot(dx, dy); R1 = np.hypot(x - 40, y - 790); a = np.sin(TAU * (R0 / 30 - 2 * p)); b = np.sin(TAU * (R1 / 34 - 2 * p)); k = ss(a * b, -.08, .08); c = over(np.broadcast_to(red, (H, W, 3)), ink, k); c = over(c, hexc('#ffb300'), ss(np.sin(TAU * (R0 / 30 - 2 * p)) , .86, .96) * (1 - k))
        r = np.hypot(u, v) / 186; an = np.arctan2(v, u); gold = .52 + .30 * np.cos(2 * (an - .6 - .5 * hit)) + .10 * np.sin(r * 150) + .06 * np.cos(7 * an + 3); gc = ramp(gold, [(0, '#5b2d05'), (.35, '#b8690c'), (.6, '#f0b429'), (.85, '#ffe98a'), (1, '#ffffff')]); bell = ss(.24 - r, -.01, .01); gc = over(gc, ramp(.55 + .45 * np.cos(an + .9), [(0, '#8a4b08'), (.6, '#f7c948'), (1, '#fffbe6')]), bell); rim = ss(1.045 - r, -.012, .012); c = over(c, cream, rim); c = over(c, gc, ss(1 - r, -.008, .008)); c = over(c, ink, ss(.035 - r, -.01, .01))
        sw = -.62 + .55 * (1 - hit) * np.sin(np.pi * p) ; tip = np.array([200., 455.]); L = 520; ca, sa = np.cos(sw + 2.55), np.sin(sw + 2.55); lx, ly = (x - tip[0]) * ca + (y - tip[1]) * sa, -(x - tip[0]) * sa + (y - tip[1]) * ca; wd = np.where(lx < 26, 9 * np.sqrt(np.clip(1 - ((lx - 13) / 13.5) ** 2, 0, 1)), np.clip(4 + (lx - 26) * .045, 4, 12)); on = lambda g: ss(wd + g - np.abs(ly), 0, 1.5) * ((lx > -g) & (lx < L)); c = over(c, cream, on(4)); c = over(c, ramp(.6 - ly / 26, [(0, '#8a5a2b'), (.5, '#d9a566'), (1, '#f7dcae')]), on(0))
        if p < .2:
            q = np.arctan2(y - tip[1], x - tip[0]); rr = np.hypot(x - tip[0], y - tip[1]); c = over(c, 1, ss(64 * (1 - 2.5 * p) * (.55 + .45 * np.abs(np.cos(4 * q))) ** 2 - rr, 0, 2))
        c = over(c, ink, Sh); c = over(c, cream, T); box = ((x > 18) & (x < 308) & (y > 628) & (y < 744)).astype(np.float32); c = over(c, cream, box); c = over(c, ink, S); out.append(c)
    return out, 14, 28
fr, fps, col = globals()[which]()
if test: img(np.concatenate([fr[0], fr[len(fr) // 3], fr[len(fr) * 2 // 3]], 1)).save(f't-{which}.png')
else: gif(fr, f'poster-{which}.gif', fps, col)
