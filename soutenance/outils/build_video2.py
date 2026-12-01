import os, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1920, 1080
SH = "captures"
OUT = "vid"
os.makedirs(OUT, exist_ok=True)
CREAM, CORAL, MINT, GOLD, SKY = (255, 241, 208), (255, 111, 89), (63, 224, 181), (255, 200, 87), (110, 193, 255)
INDIGO = (30, 36, 110)
F = "/usr/share/fonts/opentype/inter/"
def font(sz, w="Bold"): return ImageFont.truetype(F + "Inter-%s.otf" % w, sz)
CROP = (0, 160, 772, 594)
S = W / 772.0

def tx(x, y): return (x * S, (y - 160) * S)

def base(img, boxes):
    im = Image.open(img).convert("RGB").crop(CROP).resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 90, 2))
    d = ImageDraw.Draw(im)
    for (x0, y0, x1, y1), col in boxes:
        a = tx(x0, y0); b = tx(x1, y1)
        d.rounded_rectangle([a[0], a[1], b[0], b[1]], 18, outline=col, width=8)
    return im

def overlay(name, title, caption, accent):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    d.rounded_rectangle([40, 36, 40 + d.textlength(title, font=font(60, "ExtraBold")) + 70, 140], 28, fill=INDIGO + (235,))
    d.rectangle([40, 36, 56, 140], fill=accent)
    d.text((80, 50), title, font=font(60, "ExtraBold"), fill=CREAM)
    if caption:
        f = font(44, "SemiBold"); w = d.textlength(caption, font=f)
        d.rounded_rectangle([40, H - 150, 40 + w + 70, H - 50], 26, fill=INDIGO + (235,))
        d.rectangle([40, H - 150, 56, H - 50], fill=accent)
        d.text((80, H - 138), caption, font=f, fill=GOLD)
    ov.save("%s/%s_ov.png" % (OUT, name))

def card(name, title, sub, lines, colour):
    im = Image.new("RGB", (W, H), (26, 54, 100)); d = ImageDraw.Draw(im)
    g = Image.linear_gradient("L").resize((W, H)).rotate(180)
    im = Image.composite(Image.new("RGB", (W, H), (54, 40, 130)), im, g); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 40, H], fill=colour)
    d.text((140, 330), title, font=font(110, "ExtraBold"), fill=CREAM)
    d.text((144, 480), sub, font=font(48, "Regular"), fill=SKY)
    y = 610
    for l in lines:
        d.text((144, y), l, font=font(46, "SemiBold"), fill=GOLD); y += 70
    im.save("%s/%s.png" % (OUT, name))

OLED = ((503, 266, 612, 356), GOLD)
LEDS = ((566, 405, 706, 563), CORAL)
scenes = [
 ("s0", None, 6, "card"),
 ("s1", dict(img="a0_idle.jpg", boxes=[], title="Le prototype", cap="ESP32 · DHT22 · MQ-2 · PIR · OLED · 3 LED · buzzer", acc=SKY, z=1.0), 14, "scene"),
 ("s2", dict(img="a1_boot.jpg", boxes=[(OLED[0], GOLD)], title="1. Démarrage", cap="L'écran OLED affiche « Demarrage… Wi-Fi… »", acc=MINT, z=1.45), 16, "scene"),
 ("s3", dict(img="a2_normal.jpg", boxes=[(OLED[0], GOLD), (LEDS[0], CORAL)], title="2. Surveillance en continu", cap="Gaz simulé instable : l'état oscille (limite connue)", acc=GOLD, z=1.45), 18, "scene"),
 ("s4", dict(img="a3_t80.jpg", boxes=[(OLED[0], GOLD), (LEDS[0], CORAL)], title="3. Déclencheur : 80 °C", cap="LED rouge allumée : niveau CRITIQUE", acc=CORAL, z=1.0), 22, "scene"),
 ("s5", dict(img="a4_t35.jpg", boxes=[(OLED[0], GOLD), (LEDS[0], CORAL)], title="4. Seuil franchi : 35,2 °C", cap="Seuil du code : T ≥ 35 °C donne CRITIQUE", acc=CORAL, z=1.45), 18, "scene"),
 ("s6", dict(img="a5_pir.jpg", boxes=[(OLED[0], GOLD)], title="5. Intrusion : capteur PIR", cap="L'écran OLED affiche PIR:OUI ; alerte ATTENTION de cause PIR", acc=MINT, z=1.45), 20, "scene"),
 ("s7", None, 8, "credits"),
]
card("s0", "SentinelRack", "Le prototype en fonctionnement (simulateur Wokwi)", ["Amal Karaoud  ·  Mahdi Ghozzi", "Captures réelles du 01/12/2026"], MINT)
card("s7", "Merci", "SentinelRack – soutenance cybersécurité", ["Amal Karaoud", "Mahdi Ghozzi", "github.com/Amalkaraoud/SentinelRack"], MINT)
X = 0.6
clips = []
for name, cfg, dur, kind in scenes:
    out = "%s/%s.mp4" % (OUT, name); frames = int((dur + X) * 25)
    if kind != "scene":
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", "%s/%s.png" % (OUT, name), "-t", str(dur + X),
            "-vf", "fps=25,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", out], check=True)
    else:
        base(os.path.join(SH, cfg["img"]), cfg["boxes"]).save("%s/%s.png" % (OUT, name))
        overlay(name, cfg["title"], cfg["cap"], cfg["acc"])
        zmax = cfg["z"]
        if zmax > 1:
            zexp = "min(1+%.2f*on/%d,%.2f)" % (zmax - 1, int(frames * 0.45), zmax)
            vf = ("zoompan=z='%s':x='(iw-iw/zoom)*0.85':y='(ih-ih/zoom)*0.62':d=%d:s=1920x1080:fps=25[v];[v][1:v]overlay=format=auto,format=yuv420p" % (zexp, frames))
        else:
            vf = "zoompan=z='1+0.00005*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=%d:s=1920x1080:fps=25[v];[v][1:v]overlay=format=auto,format=yuv420p" % frames
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", "%s/%s.png" % (OUT, name), "-loop", "1", "-i", "%s/%s_ov.png" % (OUT, name),
            "-filter_complex", vf, "-t", str(dur + X), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", out], check=True)
    clips.append((out, dur))
inputs = []
for c, _ in clips: inputs += ["-i", c]
fc = ""; prev = "[0:v]"; off = 0
for i in range(1, len(clips)):
    off += clips[i - 1][1]
    fc += "%s[%d:v]xfade=transition=fade:duration=%.1f:offset=%.1f[v%d];" % (prev, i, X, off, i); prev = "[v%d]" % i
subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + inputs + ["-filter_complex", fc.rstrip(";"), "-map", prev, "-an",
    "-c:v", "libx264", "-preset", "medium", "-crf", "24", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
    "-metadata", "title=SentinelRack - demonstration", "-metadata", "artist=Amal Karaoud; Mahdi Ghozzi",
    "./SentinelRack_demo_v2.mp4"], check=True)
print("done")
