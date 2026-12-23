"""assets/title-*.png (cut-out letters) and assets/sticker-*.png (links)."""
from common import *; import random
F = [(SUP + 'Impact.ttf', 0), (SUP + 'Bodoni 72.ttc', 2), (SYS + 'HelveticaNeue.ttc', 1), (SUP + 'Rockwell.ttc', 2), (SUP + 'AmericanTypewriter.ttc', 1), (SUP + 'Futura.ttc', 2), (SUP + 'BigCaslon.ttf', 0)]
C = [('#2438c9', '#f3ead2'), ('#eaf56b', '#0b0b10'), ('#ff3a1f', '#fff1d0'), ('#f4f0e4', '#12131c'), ('#ff6fae', '#14131f'), ('#5b34c9', '#ffffff'), ('#0c6b34', '#eaf56b'), ('#ffb300', '#120a0c'), ('#c79bff', '#14131f')]
def shadow(im, r=7, dy=6):
    a = im.split()[3].filter(ImageFilter.GaussianBlur(r)).point(lambda p: int(p * .42)); s = Image.new('RGBA', im.size); s.putalpha(a); o = Image.new('RGBA', im.size); o.alpha_composite(s, (0, dy)); o.alpha_composite(im); return o
def title(word, seed):
    R = random.Random(seed); H = 210; canvas = Image.new('RGBA', (150 * len(word) + 80, H)); X = 20; last = None
    for ch in word:
        f, i = R.choice(F); c = R.choice([c for c in C if c != last]); last = c; size = R.randint(104, 128); ch = ch.upper() if R.random() < .35 else ch; ft = font(f, size, i); l, t, r, b = ft.getbbox(ch); w, h = int(r - l) + R.randint(34, 50), int(b - t) + R.randint(36, 54); h = max(h, 116); w = max(w, 66)
        T = Image.new('RGBA', (w + 40, h + 40)); d = ImageDraw.Draw(T); j = lambda: R.randint(-6, 6); d.polygon([(20 + j(), 20 + j()), (20 + w + j(), 20 + j()), (20 + w + j(), 20 + h + j()), (20 + j(), 20 + h + j())], fill=c[0]); d.text((20 + w / 2 - (l + r) / 2, 20 + h / 2 - (t + b) / 2), ch, font=ft, fill=c[1])
        T = T.rotate(R.uniform(-8, 8), resample=Image.BICUBIC, expand=True); canvas.alpha_composite(T, (X, (H - T.height) // 2 + R.randint(-7, 7))); X += w - 2
    canvas = shadow(canvas); canvas.crop(canvas.getbbox()).save(f'title-{word}.png', optimize=True)
def sticker(name, text, f, size, bg, fg, shape, ang):
    ft = font(*f[:1], size, f[1]); l, t, r, b = ft.getbbox(text); w, h = int(r - l), int(b - t); S = 520; im = Image.new('L', (S, S)); d = ImageDraw.Draw(im); cx = cy = S // 2
    if shape == 'burst':
        R1 = w / 2 + 46; d.polygon([(cx + (R1 if i % 2 else R1 * .84) * np.cos(np.pi * i / 16), cy + (R1 if i % 2 else R1 * .84) * np.sin(np.pi * i / 16)) for i in range(32)], fill=255)
    elif shape == 'disc': R1 = w / 2 + 44; d.ellipse((cx - R1, cy - R1, cx + R1, cy + R1), fill=255)
    elif shape == 'oval': d.ellipse((cx - w / 2 - 52, cy - h / 2 - 58, cx + w / 2 + 52, cy + h / 2 + 58), fill=255)
    elif shape == 'stamp':
        x0, y0, x1, y1 = cx - w // 2 - 36, cy - h // 2 - 48, cx + w // 2 + 36, cy + h // 2 + 48; d.rectangle((x0, y0, x1, y1), fill=255)
        for q in range(x0, x1 + 1, 20): [d.ellipse((q - 6, z - 6, q + 6, z + 6), fill=0) for z in (y0, y1)]
        for q in range(y0, y1 + 1, 20): [d.ellipse((z - 6, q - 6, z + 6, q + 6), fill=0) for z in (x0, x1)]
    else: d.polygon([(cx - w / 2 - 34, cy - h / 2 - 34), (cx + w / 2 + 40, cy - h / 2 - 42), (cx + w / 2 + 32, cy + h / 2 + 38), (cx - w / 2 - 40, cy + h / 2 + 34)], fill=255)
    o = Image.new('RGBA', (S, S)); border = im.filter(ImageFilter.MaxFilter(17)).filter(ImageFilter.GaussianBlur(1)); o.paste((255, 255, 255, 255), (0, 0), border); o.paste(Image.new('RGBA', (S, S), bg), (0, 0), im); ImageDraw.Draw(o).text((cx - (l + r) / 2, cy - (t + b) / 2), text, font=ft, fill=fg)
    o = shadow(o.rotate(ang, resample=Image.BICUBIC), 6, 5); o = o.crop(o.getbbox()); h2 = 200; o = o.resize((int(o.width * h2 / o.height), h2), Image.LANCZOS) if o.height > h2 else o; o.save(f'sticker-{name}.png', optimize=True)
for w, s in (('about', 11), ('terminal', 4), ('contributions', 23)): title(w, s)
I, B, N_, Q = F[0], F[1], F[2], F[2]
sticker('portfolio', 'portfolio', I, 74, '#eaf56b', '#0b0b10', 'burst', -9); sticker('blog', 'the blog', B, 74, '#ff6fae', '#14131f', 'oval', 6); sticker('linkedin', 'linkedin', N_, 66, '#2438c9', '#ffffff', 'tape', -4); sticker('x', 'X', I, 120, '#12131c', '#ffffff', 'disc', 8); sticker('email', 'mail me', Q, 66, '#ff3a1f', '#fff1d0', 'stamp', -6)
