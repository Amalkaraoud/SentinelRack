from PIL import Image, ImageDraw
import math

S = 2  # supersample
W, H = 1000 * S, 900 * S
CREAM = (255, 241, 208); NAVY = (20, 40, 75)
LAYERS = [  # name, colour
    ("capteurs", (63, 224, 181)),
    ("decision", (255, 200, 87)),
    ("sorties", (255, 111, 89)),
    ("reseau", (110, 193, 255)),
]

def shade(c, f): return tuple(max(0, min(255, int(v * f))) for v in c)

def iso(x, y, z, ox, oy):
    # x right-down, y left-down, z up
    return (ox + (x - y) * 0.866 * S, oy + (x + y) * 0.5 * S - z * S)

def slab(d, ox, oy, w, dd, th, col, z):
    p = lambda x, y, zz: iso(x, y, zz, ox, oy)
    top = [p(0, 0, z + th), p(w, 0, z + th), p(w, dd, z + th), p(0, dd, z + th)]
    left = [p(0, dd, z + th), p(w, dd, z + th), p(w, dd, z), p(0, dd, z)]
    right = [p(w, 0, z + th), p(w, dd, z + th), p(w, dd, z), p(w, 0, z)]
    d.polygon(left, fill=shade(col, 0.72)); d.polygon(right, fill=shade(col, 0.55)); d.polygon(top, fill=col)
    d.line(top + [top[0]], fill=CREAM, width=3 * S)
    return p

def chip(d, p, x, y, w, dd, z, col):
    top = [p(x, y, z + 14), p(x + w, y, z + 14), p(x + w, y + dd, z + 14), p(x, y + dd, z + 14)]
    side = [p(x, y + dd, z + 14), p(x + w, y + dd, z + 14), p(x + w, y + dd, z), p(x, y + dd, z)]
    side2 = [p(x + w, y, z + 14), p(x + w, y + dd, z + 14), p(x + w, y + dd, z), p(x + w, y, z)]
    d.polygon(side, fill=shade(col, 0.55)); d.polygon(side2, fill=shade(col, 0.4)); d.polygon(top, fill=NAVY)
    d.line(top + [top[0]], fill=CREAM, width=2 * S)

def build(explode=1.0, name="arch_3d.png"):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ox, oy = 500 * S, 70 * S
    gap = 190 * explode
    # draw bottom to top so upper layers overlap correctly (higher z drawn later)
    order = list(range(len(LAYERS)))[::-1]
    pts = {}
    for i in order:
        z = (len(LAYERS) - 1 - i) * gap
        # slab origin shifted up on screen: use oy offset
        pts[i] = (ox, (220 + 3 * gap - z) * S)
    # connectors
    for i in range(len(LAYERS) - 1):
        a = pts[i]; b = pts[i + 1]
        for dx in (-120, 0, 120):
            x0 = a[0] + dx * S; y0 = a[1] + 20 * S
            x1 = b[0] + dx * S; y1 = b[1] - 70 * S
            d.line([(x0, y0), (x1, y1 - 20 * S)], fill=CREAM, width=3 * S)
            d.polygon([(x1, y1), (x1 - 10 * S, y1 - 22 * S), (x1 + 10 * S, y1 - 22 * S)], fill=CREAM)
    for i in order:
        col = LAYERS[i][1]
        x, y = pts[i]
        p = slab(d, x, y - 150 * S, 230, 230, 22, col, 0)
        if i == 0:
            for cx in (30, 100, 170): chip(d, p, cx, 40, 36, 36, 22, col)
        elif i == 1:
            chip(d, p, 60, 60, 110, 110, 22, col)
        elif i == 2:
            for cx in (20, 85, 150): chip(d, p, cx, 80, 40, 40, 22, col)
        else:
            chip(d, p, 40, 50, 150, 60, 22, col); chip(d, p, 60, 140, 110, 50, 22, col)
    im = im.resize((W // S, H // S), Image.LANCZOS)
    im.save("/home/claude/work/" + name)

build()
print("ok")
