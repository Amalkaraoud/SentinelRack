import os, subprocess, textwrap
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
SH = "/home/claude/work/shots"
OUT = "/home/claude/work/vid"
os.makedirs(OUT, exist_ok=True)
BG1, BG2 = (20, 40, 75), (34, 64, 120)
CREAM, CORAL, MINT, GOLD, SKY = (255, 241, 208), (255, 111, 89), (63, 224, 181), (255, 200, 87), (110, 193, 255)
F = "/usr/share/fonts/opentype/inter/"
def font(sz, w="Bold"): return ImageFont.truetype(F + "Inter-%s.otf" % w, sz)
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

def bg():
    im = Image.new("RGB", (W, H), BG1)
    px = Image.linear_gradient("L").resize((W, H))
    grad = Image.new("RGB", (W, H), BG2)
    return Image.composite(grad, im, px.rotate(180))

def tag(d, txt, x, y, col):
    f = font(30, "SemiBold"); w = d.textlength(txt, font=f)
    d.rounded_rectangle([x, y, x + w + 40, y + 52], 26, fill=col)
    d.text((x + 20, y + 8), txt, font=f, fill=BG1)

def wrap(d, txt, f, width):
    lines = []
    for para in txt.split("\n"):
        cur = ""
        for w_ in para.split():
            t = (cur + " " + w_).strip()
            if d.textlength(t, font=f) <= width: cur = t
            else: lines.append(cur); cur = w_
        lines.append(cur)
    return lines

def scene(name, img, title, bullets, label, crop=None, accent=MINT, ts="") :
    im = bg(); d = ImageDraw.Draw(im)
    d.text((60, 36), title, font=font(54, "ExtraBold"), fill=CREAM)
    tag(d, label, 60, 110, accent)
    if ts: d.text((W - 60 - d.textlength(ts, font=font(28, "Regular")), 52), ts, font=font(28, "Regular"), fill=SKY)
    shot = Image.open(img).convert("RGB")
    big = shot.resize((900, int(900 * shot.height / shot.width)), Image.LANCZOS)
    d.rounded_rectangle([54, 184, 54 + 912, 184 + big.height + 12], 14, fill=accent)
    im.paste(big, (60, 190))
    if crop:
        c = shot.crop(crop); cw = 900; ch = int(cw * c.height / c.width)
        c = c.resize((cw, ch), Image.LANCZOS)
        y = 190 + big.height + 30
        d.rounded_rectangle([54, y - 6, 54 + 912, y + ch + 6], 14, fill=GOLD)
        im.paste(c, (60, y))
        d.text((60, y + ch + 14), "Zoom ciblé sur la console série (capture réelle)", font=font(26, "Regular"), fill=SKY)
    y = 200
    for b in bullets:
        f = font(40, "SemiBold")
        ls = wrap(d, b, f, 800)
        d.ellipse([1020, y + 14, 1044, y + 38], fill=accent)
        for l in ls:
            d.text((1065, y), l, font=f, fill=CREAM); y += 54
        y += 26
    im.save("%s/%s.png" % (OUT, name))

def card(name, title, sub, lines=None, colour=CORAL, mono=None):
    im = bg(); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 40, H], fill=colour)
    d.text((140, 330), title, font=font(110, "ExtraBold"), fill=CREAM)
    d.text((144, 470), sub, font=font(48, "Regular"), fill=SKY)
    y = 600
    for l in (lines or []):
        d.text((144, y), l, font=font(44, "SemiBold"), fill=GOLD); y += 66
    im.save("%s/%s.png" % (OUT, name))

def terminal(name, title, text, label, accent=MINT):
    im = bg(); d = ImageDraw.Draw(im)
    d.text((60, 36), title, font=font(54, "ExtraBold"), fill=CREAM)
    tag(d, label, 60, 110, accent)
    d.rounded_rectangle([60, 200, 1860, 960], 20, fill=(14, 30, 58), outline=accent, width=4)
    f = ImageFont.truetype(MONO, 38)
    y = 230
    for l in text.split("\n"):
        d.text((100, y), l, font=f, fill=CREAM if "passed" not in l else MINT); y += 52
    im.save("%s/%s.png" % (OUT, name))

CONSOLE = (386, 312, 772, 434)
card("00_title", "SentinelRack", "Surveillance d'un local technique : démonstration",
     ["Amal Karaoud  ·  Mahdi Ghozzi", "Simulation Wokwi (ESP32, MicroPython) – commit bec7da3"])
scene("01_boot", SH + "/w1_boot.jpg", "1. Démarrage", [
    "Le micrologiciel démarre dans Wokwi (ESP32, MicroPython).",
    "Wi-Fi connecté : IP 10.10.0.2, passerelle 10.0.0.1.",
    "Heure NTP synchronisée : l'horodatage des alertes est fiable."],
    "Capture réelle · Wokwi · t = 10,9 s", CONSOLE, MINT, "01/12/2026")
scene("02_gaz", SH + "/w2_gaz.jpg", "2. Un seuil franchi sans action", [
    "Sans rien toucher : GAZ = 2207, soit plus que le seuil 2000.",
    "État CRITIQUE avec la cause GAZ.",
    "Limite connue : le MQ-2 simulé oscille autour de 2000."],
    "Capture réelle · Wokwi · t = 21,9 s", CONSOLE, CORAL, "01/12/2026")
scene("03_t34", SH + "/w4_temp34.jpg", "4. Retour à 34,1 °C : ATTENTION", [
    "On ramène le DHT22 à 34,1 °C (curseur Wokwi).",
    "28 °C ≤ T < 35 °C : cause TEMP au niveau ATTENTION.",
    "Le gaz simulé oscille encore : l'état bascule ATTENTION/CRITIQUE."],
    "Capture réelle · Wokwi · t = 51,4 s", CONSOLE, GOLD, "01/12/2026")
scene("04_t80", SH + "/w3_temp80.jpg", "3. Déclencheur : 80 °C, CRITIQUE", [
    "T = 80,0 °C ≥ 35 °C : TEMP passe à CRITIQUE.",
    "Le moniteur tente l'e-mail, mais mail_config.py est absent.",
    "Repli local : MAIL> LOCAL pas de mail_config.py."],
    "Capture réelle · Wokwi · t = 39,8 s", CONSOLE, CORAL, "01/12/2026")
scene("05_pir", SH + "/w5_pir.jpg", "5. Intrusion simulée (PIR)", [
    "Bouton « Simulate motion » du capteur PIR.",
    "Le journal montre pir=1 et « Presence : OUI ».",
    "Alerte [ATTENTION] émise, e-mail en repli local."],
    "Capture réelle · Wokwi · t = 1 min 07 s", CONSOLE, SKY, "01/12/2026")
terminal("06_tests", "6. Vérification sur PC : 27 tests",
    "$ git rev-parse --short HEAD\nbec7da3\n$ python3 -m pytest -q tests\n...........................   [100%]\n27 passed in 0.16s\n\nLa logique de décision (monitor.py) est testée\nsans matériel, puis exécutée à l'identique sur l'ESP32.",
    "Sortie réelle · pytest · commit bec7da3", MINT)
terminal("07_bilan", "7. Ce que l'essai prouve, et ce qu'il ne prouve pas",
    "OBSERVÉ (Wokwi, 01/12/2026) :\n  - démarrage, Wi-Fi, NTP\n  - TEMP : ATTENTION à 34,1 °C, CRITIQUE à 80 °C\n  - PIR : détection et alerte [ATTENTION]\n  - repli local quand l'e-mail n'est pas configuré\nNON OBSERVÉ :\n  - envoi réel d'un e-mail authentifié\n  - efficacité sur un vrai local (capteurs simulés)\n  - stabilité du MQ-2 simulé autour de 2000",
    "Bilan honnête", GOLD)
card("08_credits", "Merci", "SentinelRack – soutenance cybersécurité",
     ["Amal Karaoud", "Mahdi Ghozzi", "Code : github.com/Amalkaraoud/SentinelRack"], MINT)

scenes = [("00_title", 6), ("01_boot", 24), ("02_gaz", 22), ("04_t80", 24), ("03_t34", 24), ("05_pir", 24),
          ("06_tests", 16), ("07_bilan", 18), ("08_credits", 8)]
X = 0.6
clips = []
for n, dur in scenes:
    out = "%s/%s.mp4" % (OUT, n)
    frames = int((dur + X) * 25)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", "%s/%s.png" % (OUT, n),
        "-vf", "zoompan=z='1+0.00004*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=%d:s=1920x1080:fps=25,format=yuv420p" % frames,
        "-t", str(dur + X), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", out], check=True)
    clips.append((out, dur))
# xfade chain
inputs = [];
for c, _ in clips: inputs += ["-i", c]
fc = ""; prev = "[0:v]"; off = 0
for i in range(1, len(clips)):
    off += clips[i - 1][1]
    fc += "%s[%d:v]xfade=transition=fade:duration=%.1f:offset=%.1f[v%d];" % (prev, i, X, off, i)
    prev = "[v%d]" % i
fc = fc.rstrip(";")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + inputs + ["-filter_complex", fc, "-map", prev,
    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
    "/home/claude/work/SentinelRack_demo.mp4"], check=True)
print("done")
