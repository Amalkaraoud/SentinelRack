import numpy as np, math
from PIL import Image, ImageDraw, ImageFilter
import make_3d as M   # reuse drawing helpers (also rebuilds arch_3d.png)

# ---- layers separes (meme cadre, memes positions) pour la vue eclatee animee
def layer(i, name):
    S = M.S; W, H = M.W, M.H
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    gap = 190; ox = 500 * S
    z = (len(M.LAYERS) - 1 - i) * gap
    x, y = ox, (220 + 3 * gap - z) * S
    col = M.LAYERS[i][1]
    p = M.slab(d, x, y - 150 * S, 230, 230, 22, col, 0)
    if i == 0:
        for cx in (30, 100, 170): M.chip(d, p, cx, 40, 36, 36, 22, col)
    elif i == 1: M.chip(d, p, 60, 60, 110, 110, 22, col)
    elif i == 2:
        for cx in (20, 85, 150): M.chip(d, p, cx, 80, 40, 40, 22, col)
    else:
        M.chip(d, p, 40, 50, 150, 60, 22, col); M.chip(d, p, 60, 140, 110, 50, 22, col)
    im.resize((W // S, H // S), Image.LANCZOS).save("layer_%d.png" % name)
for i in range(4): layer(i, i + 1)

# ---- fonds pastel (lilas -> peche -> menthe), halos doux pour la profondeur
def bg(k, path):
    W, H = 2000, 1125
    y, x = np.mgrid[0:H, 0:W].astype(float); t = (x / W * 0.55 + y / H * 0.45)
    c0, c1, c2 = np.array([230, 222, 252.]), np.array([255, 234, 224.]), np.array([206, 240, 232.])
    a = np.clip(t * 2, 0, 1)[..., None]; b = np.clip(t * 2 - 1, 0, 1)[..., None]
    img = c0 * (1 - a) + c1 * a; img = img * (1 - b) + c2 * b
    spots = [[(0.15, 0.1, 0.35, (255, 255, 255), .55), (0.95, 0.9, 0.4, (180, 235, 220), .5), (0.8, 0.1, 0.3, (190, 205, 255), .5)],
             [(0.1, 0.85, 0.35, (255, 220, 205), .6), (0.9, 0.2, 0.4, (205, 190, 255), .5), (0.5, 0.0, 0.3, (255, 255, 255), .5)],
             [(0.9, 0.9, 0.4, (255, 215, 200), .55), (0.05, 0.3, 0.35, (200, 235, 255), .5), (0.6, 0.5, 0.25, (255, 255, 255), .35)]][k]
    for cx, cy, r, col, al in spots:
        d = np.sqrt(((x / W - cx) * 1.0) ** 2 + ((y / H - cy) * 0.6) ** 2); m = np.clip(1 - d / r, 0, 1) ** 1.6 * al
        img = img * (1 - m[..., None]) + np.array(col, float) * m[..., None]
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(path, quality=92)
for k in range(3): bg(k, "bg_%d.jpg" % (k + 1))

# ---- decor : anneaux + sphere, a poser dans un coin
def deco(path, flip=False):
    W, H = 900, 600; im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ring = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ring)
    cx, cy = 560, 330
    for rx, ry, c in [(430, 200, (240, 90, 50)), (320, 150, (20, 160, 130)), (210, 100, (60, 100, 255))]:
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=c + (34,), outline=c + (200,), width=5)
    ring = ring.rotate(16, resample=Image.BICUBIC, center=(cx, cy)).filter(ImageFilter.GaussianBlur(0.7)); im.alpha_composite(ring)
    for name, px, py, sz in [("s_coral.png", 150, 420, 130), ("s_sky.png", 700, 160, 80), ("s_mint.png", 520, 470, 100)]:
        s = Image.open("assets_" + name).resize((sz, sz), Image.LANCZOS)
        sh = Image.open("assets_shadow.png").resize((int(sz * 1.5), int(sz * .6)), Image.LANCZOS)
        im.alpha_composite(sh, (int(px - sz * .75), int(py + sz * .4))); im.alpha_composite(s, (px - sz // 2, py - sz // 2))
    im.save(path)
deco("deco.png")
print("ok")
