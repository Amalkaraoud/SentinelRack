import numpy as np
from PIL import Image, ImageDraw, ImageFilter

def sphere(rgb, size=400, name="sphere.png", pearl=False):
    n = size
    y, x = np.mgrid[0:n, 0:n].astype(float)
    cx = cy = (n - 1) / 2; r = n / 2 - 3
    nx = (x - cx) / r; ny = (y - cy) / r
    d2 = nx ** 2 + ny ** 2
    inside = d2 <= 1
    nz = np.sqrt(np.clip(1 - d2, 0, 1))
    L = np.array([-0.45, -0.6, 0.66]); L /= np.linalg.norm(L)
    diff = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
    base = np.array(rgb, float)
    if pearl: base = np.array([236, 236, 250], float)
    amb = 0.32
    col = base[None, None, :] * (amb + 0.85 * diff[..., None])
    # bounce light from below-right (gives volume)
    bounce = np.clip(nx * 0.5 + ny * 0.6, 0, 1) * (1 - nz) ** 1.5
    col += (np.array([120, 160, 255]) if pearl else base * 0.9)[None, None, :] * bounce[..., None] * 0.35
    # specular
    Hh = L + np.array([0, 0, 1.0]); Hh /= np.linalg.norm(Hh)
    spec = np.clip(nx * Hh[0] + ny * Hh[1] + nz * Hh[2], 0, 1) ** 60
    col += 255 * spec[..., None] * 0.95
    # rim
    rim = (1 - nz) ** 3
    col += (base * 0.5 + 60)[None, None, :] * rim[..., None] * 0.25
    col = np.clip(col, 0, 255)
    edge = np.clip((1 - np.sqrt(d2)) * r / 1.5, 0, 1)
    a = (edge * 255 * inside).astype(np.uint8)
    img = np.dstack([col.astype(np.uint8), a])
    Image.fromarray(img, "RGBA").save("assets_" + name)

def shadow(w, h, name="shadow.png", alpha=110):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([w * 0.1, h * 0.25, w * 0.9, h * 0.75], fill=(12, 10, 50, alpha))
    im = im.filter(ImageFilter.GaussianBlur(h * 0.12))
    im.save("assets_" + name)

COL = {"coral": (255, 98, 70), "gold": (255, 190, 60), "mint": (40, 210, 170), "sky": (80, 150, 255), "violet": (150, 110, 255)}
for k, v in COL.items(): sphere(v, 400, "s_%s.png" % k)
sphere((0, 0, 0), 400, "s_pearl.png", pearl=True)
shadow(500, 200, "shadow.png")

def hero():
    W, H = 1500, 1300
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ring = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ring)
    cx, cy = W // 2, H // 2
    specs = [(640, 300, (255, 98, 70)), (470, 215, (40, 210, 170)), (320, 140, (80, 150, 255))]
    for rx, ry, c in specs:
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=c + (46,), outline=c + (255,), width=7)
    ring = ring.rotate(18, resample=Image.BICUBIC, center=(cx, cy))
    ring = ring.filter(ImageFilter.GaussianBlur(0.8))
    im.alpha_composite(ring)
    def place(name, x, y, size, sh=True):
        s = Image.open("assets_" + name).resize((size, size), Image.LANCZOS)
        if sh:
            shd = Image.open("assets_shadow.png").resize((int(size * 1.5), int(size * 0.6)), Image.LANCZOS)
            im.alpha_composite(shd, (int(x - size * 0.25), int(y + size * 0.78)))
        im.alpha_composite(s, (int(x - size / 2), int(y - size / 2)))
    import math
    def onring(rx, ry, ang, rot=18):
        t = math.radians(ang); px = rx * math.cos(t); py = ry * math.sin(t)
        r = math.radians(-rot); return cx + px * math.cos(r) - py * math.sin(r), cy + px * math.sin(r) + py * math.cos(r)
    p = onring(640, 300, 215); place("s_coral.png", p[0], p[1], 250)
    p = onring(470, 215, 40); place("s_mint.png", p[0], p[1], 190)
    p = onring(320, 140, 150); place("s_sky.png", p[0], p[1], 150)
    p = onring(470, 215, 285); place("s_gold.png", p[0], p[1], 150)
    place("s_pearl.png", cx + 20, cy - 10, 430)
    im.save("./hero_3d.png")

hero()
print("ok")
