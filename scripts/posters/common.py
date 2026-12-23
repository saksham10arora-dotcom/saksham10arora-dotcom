"""Shared bits for the README posters: fonts, noise, cut-outs, GIF writing. Needs av.png and saksham-arora.png (the photos) with their -m.png cut-out masks beside it; macOS fonts."""
import os, subprocess, tempfile, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__)); SUP = '/System/Library/Fonts/Supplemental/'; SYS = '/System/Library/Fonts/'
TAU = 2 * np.pi
def font(name, size, index=0): return ImageFont.truetype(name, size, index=index)
def arr(im): return np.asarray(im, np.float32) / 255
def img(a): return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
def blur(a, r):
    k = np.exp(-.5 * (np.arange(-int(3 * r) - 1, int(3 * r) + 2) / r) ** 2); k /= k.sum(); p = len(k) // 2
    for ax in (0, 1): a = np.apply_along_axis(lambda v: np.convolve(np.pad(v, p, 'edge'), k, 'valid'), ax, a)
    return a.astype(np.float32)
def noise(h, w, r, seed=0):
    n = np.random.default_rng(seed).standard_normal((h, w)); n = blur(n, r) if r else n; return ((n - n.mean()) / n.std()).astype(np.float32)
def ss(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def cut(name): return Image.open(f'{HERE}/{name}.png').convert('RGB'), Image.open(f'{HERE}/{name}-m.png').convert('L').resize(Image.open(f'{HERE}/{name}.png').size)
def over(base, top, m): m = m[..., None] if m.ndim == 2 else m; return base * (1 - m) + top * m
def text_mask(w, h, items, ss_=2):
    """items: (text, font path, size, index, x, y, anchor, angle)"""
    out = Image.new('L', (w * ss_, h * ss_))
    for t, f, s, i, x, y, a, ang in items:
        L = Image.new('L', out.size); ImageDraw.Draw(L).text((x * ss_, y * ss_), t, font=font(f, int(s * ss_), i), fill=255, anchor=a)
        if ang: L = L.rotate(ang, center=(x * ss_, y * ss_), resample=Image.BICUBIC)
        out = Image.fromarray(np.maximum(np.asarray(out), np.asarray(L)))
    return arr(out.resize((w, h), Image.LANCZOS))
def ramp(v, stops):
    v = np.clip(v, 0, 1); x = [s[0] for s in stops]; c = np.array([[int(s[1][i:i + 2], 16) / 255 for i in (1, 3, 5)] for s in stops]); return np.stack([np.interp(v, x, c[:, k]) for k in range(3)], -1).astype(np.float32)
def hexc(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)
def gif(frames, out, fps, colors=32, dither='none'):
    d = tempfile.mkdtemp()
    for i, f in enumerate(frames): img(f).save(f'{d}/{i:03d}.png')
    subprocess.run(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-framerate', str(fps), '-i', d + '/%03d.png', '-filter_complex', f'split[a][b];[a]palettegen=max_colors={colors}:stats_mode=full:reserve_transparent=0[p];[b][p]paletteuse=dither={dither}:diff_mode=rectangle', '-loop', '0', out], check=True); print(out, len(frames), round(os.path.getsize(out) / 1e6, 2), 'MB')
def map_xy(a, x, y):
    h, w = a.shape[:2]; return a[np.clip(y, 0, h - 1).astype(int), np.clip(x, 0, w - 1).astype(int)]
