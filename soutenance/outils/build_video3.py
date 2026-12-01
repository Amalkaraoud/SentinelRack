"""Video v3 : scenario "surchauffe de nuit". Images = captures reelles du prototype Wokwi
(shots3/), animees (zooms, surlignages, sous-titres). Son du buzzer reconstitue d'apres
le firmware (2 kHz, 500 ms on / 500 ms off en CRITIQUE)."""
import sys, os, math, subprocess, wave, struct
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from multiprocessing import Pool

W, H, FPS = 1920, 1080, 25
SH = "shots3/"
CREAM, CORAL, MINT, GOLD, SKY = (255, 241, 208), (255, 111, 89), (63, 224, 181), (255, 200, 87), (130, 205, 255)
INDIGO, INDIGO2 = (30, 36, 110), (62, 44, 146)
NAVY = (24, 20, 84); SUBC = (80, 76, 140); BLUE = (36, 72, 214)
P0, P1 = (232, 224, 252), (206, 240, 232)
DARK = {GOLD: (140, 86, 0), SKY: (36, 72, 214), CORAL: (190, 52, 26), MINT: (0, 112, 90), CREAM: NAVY}
def dk(c): return DARK.get(tuple(c), tuple(c))
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
def fserif(sz): return ImageFont.truetype(SERIF, sz)
F = "/usr/share/fonts/opentype/inter/"
def font(sz, w="Bold"): return ImageFont.truetype(F + "Inter-%s.otf" % w, sz)

CROP = (0, 112, 629, 626)       # zone du prototype dans la capture
PW = 1322                       # largeur de la zone prototype a l'ecran
PX = PW / 629.0

IMGS = {}
def img(name):
    if name not in IMGS:
        IMGS[name] = Image.open(SH + name + ".jpg").convert("RGB").crop(CROP)
    return IMGS[name]

def ease(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)

def window(z, cx, cy):
    """fenetre source (x0,y0,x1,y1) en coordonnees capture, zoom z centre sur (cx,cy)."""
    w = 629.0 / z; h = w * H / PW
    x0 = min(max(cx - w / 2, 0), 629 - w); y0 = min(max(cy - 112 - h / 2, 0), 514 - h)
    return x0, y0, x0 + w, y0 + h

def wrap(d, text, f, maxw):
    text = text.replace(" °C", "\u00a0°C")
    out, cur = [], ""
    for w in text.split(" "):
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: out.append(cur); cur = w
    out.append(cur); return out

# ----------------------------------------------------------------- scenes
# lines: (etiquette, texte, couleur, t_apparition)
SC = [
 dict(n="s0", fs=33, dur=14, img="a_over", z=(1.9, 1.0), f=(446, 258), chip="LE PROBLÈME", title="SentinelRack",
      sub="Que se passe-t-il quand la salle technique surchauffe ?", acc=GOLD,
      lines=[("SITUATION", "Salle technique, la nuit. Personne sur place.", CREAM, 1.5),
             ("RISQUE", "Chaleur, gaz ou intrusion passent inaperçus.", CREAM, 4.5),
             ("SOLUTION", "SentinelRack mesure, décide et alerte : écran, LED, buzzer, e-mail.", CREAM, 7.5),
             ("DANS CETTE VIDÉO", "Le vrai prototype simulé : on fait monter la température et on lit l'alerte.", GOLD, 10.5)]),
 dict(n="s1", dur=18, img="a_over", z=(1.0, 1.06), f=(314, 355), chip="ÉTAPE 1 · DÉPART", title="Situation de départ",
      acc=SKY, lines=[("CE QU'ON VOIT", "Prototype ESP32 simulé sur Wokwi. Salle à 22,5 °C.", CREAM, 0.8),
                      ("DÉCIDER", "Capteurs : température, gaz, présence.", CREAM, 5),
                      ("ALERTER", "Sorties : écran OLED, 3 LED, buzzer.", CREAM, 8)],
      keep=("À retenir", "Tout se lit sur l'OLED et les LED.", 12),
      boxes=[((410, 226, 482, 290), GOLD, "OLED : état + causes", (338, 196), 3),
             ((516, 358, 562, 447), CORAL, "3 LED", (520, 330), 8.5),
             ((424, 466, 474, 522), MINT, "Buzzer", (426, 536), 9.5),
             ((170, 230, 220, 302), SKY, "DHT22 : °C", (160, 205), 5.5),
             ((95, 344, 182, 392), SKY, "MQ-2 : gaz", (100, 322), 6.5),
             ((144, 460, 214, 520), SKY, "PIR : présence", (130, 534), 7.5)]),
 dict(n="s2a", dur=10, img="a_view_crit", z=(1.0, 1.0), f=(314, 355), chip="DÉPART · LIRE L'ÉCRAN", title="Référence à froid",
      acc=SKY, lines=[("ÉCRAN", "La dernière ligne de l'OLED liste les causes actives.", CREAM, 0.8),
                      ("OBSERVÉ", "À 22,5 °C : seule la cause « GAZ » apparaît. Pas de « TEMP ».", CREAM, 3.5)],
      keep=("À retenir", "Pas de cause TEMP à froid : c'est notre référence.", 6.5),
      boxes=[((143, 224, 262, 244), GOLD, "Causes : !GAZ", (270, 226), 3.5), ((368, 536, 452, 596), CORAL, "LED rouge", (340, 604), 5)],
      cap="Simulation Wokwi · 22,5 °C"),
 dict(n="s2b", dur=12, img="a_view_att", z=(1.0, 1.0), f=(314, 355), chip="LIMITE DU SIMULATEUR", title="Le gaz oscille",
      acc=CORAL, lines=[("OBSERVÉ", "Le MQ-2 simulé varie entre 1800 et 2400 : l'état alterne ATTENTION ↔ CRITIQUE, même à froid.", CREAM, 0.8),
                        ("TESTÉ", "Le curseur ppm du MQ-2 réglé à 0,1 ppm ne change pas cette oscillation.", CREAM, 5)],
      keep=("À retenir", "L'alerte de gaz est du bruit de simulation : on la met de côté.", 8),
      boxes=[((368, 462, 452, 520), GOLD, "LED jaune : ATTENTION", (225, 438), 3)],
      cap="Même température, 2 s plus tard : ATTENTION"),
 dict(n="s3", dur=16, img="a_panel", img2="b_panel80", sw=5.0, z=(1.0, 1.0), f=(314, 355), chip="ÉTAPE 2 · ACTION", title="La salle chauffe",
      acc=GOLD, lines=[("ACTION", "On règle le capteur DHT22 : 22,5 °C → 80 °C.", CREAM, 0.8),
                       ("RÉACTION ATTENDUE", "Seuils du firmware : > 28 °C attention, > 35 °C critique.", CREAM, 6)],
      keep=("À retenir", "Seule la température change. Le reste est inchangé.", 10),
      boxes=[((8, 158, 622, 242), GOLD, "Curseur du simulateur", (330, 250), 1)], cap="Curseur DHT22"),
 dict(n="s4a", dur=18, img="b_oled", z=(1.0, 1.06), f=(314, 340), chip="ÉTAPE 3 · RÉSULTAT", title="Réaction : l'écran",
      acc=MINT, lines=[("RÉACTION", "T : 80.0 C. La ligne des causes devient !TEMP,GAZ.", CREAM, 0.8),
                       ("COMPARER", "TEMP était absente à 22,5 °C : elle apparaît avec la chaleur.", CREAM, 5.5)],
      keep=("Ce que prouve la démo", "La hausse de température déclenche sa propre cause, lisible sur l'écran.", 11),
      boxes=[((166, 288, 412, 310), GOLD, "Mesure : 80 °C", (420, 290), 1.5), ((168, 366, 338, 390), CORAL, "Cause TEMP ajoutée", (350, 368), 5.5)],
      cap="Simulation Wokwi · 80 °C"),
 dict(n="s4b", dur=14, img="b_led", z=(1.0, 1.04), f=(314, 355), chip="RÉSULTAT · LED", title="LED rouge : CRITIQUE",
      acc=CORAL, lines=[("RÉACTION", "La LED rouge est allumée : gravité maximale.", CREAM, 0.8),
                        ("NOTE", "L'état était déjà instable à cause du gaz : on lit donc la cause TEMP sur l'OLED, pas la couleur seule.", CREAM, 5)],
      keep=("À retenir", "LED = gravité. OLED = cause.", 10),
      boxes=[((312, 454, 418, 562), CORAL, "CRITIQUE", (430, 500), 1.5)], beep=True),
 dict(n="s5", dur=16, img="b_buzzer", z=(1.0, 1.06), f=(330, 390), chip="RÉSULTAT · BUZZER", title="Le buzzer sonne",
      acc=MINT, lines=[("RÉACTION", "Wokwi affiche une note de musique : le buzzer est actif.", CREAM, 0.8),
                       ("MOTIF FIRMWARE", "CRITIQUE : bips rapides (500 ms, 2 kHz). ATTENTION : un bip bref toutes les 5 s.", CREAM, 4.5)],
      keep=("À retenir", "Alerte sonore pour quelqu'un qui n'a pas l'œil sur l'écran.", 9.5),
      boxes=[((236, 296, 424, 487), MINT, "Buzzer", (300, 520), 1)], beep=True,
      cap="Son reconstitué d'après le firmware"),
 dict(n="s6", fs=33, dur=24, img="b_over", z=(1.0, 1.0), f=(314, 355), chip="ÉTAPE 4 · DÉCISION", title="Lire l'alerte, décider",
      acc=GOLD, lines=[("LIRE", "LED = gravité. Ligne « ! » = cause. Chiffres = mesures.", CREAM, 0.8),
                       ("VERT", "Rien à faire.", MINT, 6),
                       ("JAUNE", "Surveiller et vérifier la cause.", GOLD, 8),
                       ("ROUGE", "Intervenir : climatisation, ventilation, accès.", CORAL, 10),
                       ("E-MAIL", "Simulation : « MAIL LOCAL » (pas de mail_config.py).", SKY, 14)],
      keep=("Décision proposée", "Ici : température critique → vérifier la climatisation.", 18.5),
      boxes=[((410, 226, 482, 290), GOLD, "Cause + mesure", (360, 196), 3), ((516, 358, 562, 447), CORAL, "Gravité", (520, 330), 4.5)]),
 dict(n="s7", fs=33, dur=20, img="c_pir", z=(1.0, 1.03), f=(314, 355), chip="ÉTAPE 5 · MOUVEMENT", title="Détection de présence",
      acc=SKY, lines=[("ACTION", "On clique « Simulate motion » sur le capteur PIR.", CREAM, 0.8),
                      ("RÉACTION", "L'OLED affiche PIR:OUI et !TEMP,GAZ,PIR.", CREAM, 4.5),
                      ("RÔLE DU PIR", "Signaler une présence : qui est entré pendant l'alerte ?", CREAM, 9)],
      keep=("Limite", "L'état était déjà CRITIQUE : ici, le PIR ajoute une cause, il ne change pas le niveau.", 14),
      boxes=[((345, 281, 444, 302), GOLD, "PIR:OUI", (452, 276), 4.5), ((190, 330, 395, 352), CORAL, "Cause PIR", (452, 330), 6)]),
]
BILAN = dict(n="s8", dur=15)
T_OVER = 0.6

def timeline():
    t = 0.0; out = []
    for s in SC + [BILAN]:
        out.append((t, s)); t += s["dur"]
    return out, t
TL, TOTAL = timeline()

# --------------------------------------------------------------- dessin
PAN_CACHE = {}
LASTY = {}
def panel_base():
    g = Image.linear_gradient("L").resize((W - PW, H))
    im = Image.composite(Image.new("RGB", (W - PW, H), P1), Image.new("RGB", (W - PW, H), P0), g)
    return im

def draw_panel(s, t):
    im = panel_base().convert("RGBA"); lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    pw = W - PW; x0 = 40; maxw = pw - 76
    d.rectangle([0, 0, 14, H], fill=s["acc"] + (255,))
    # puce + titre
    chip = s["chip"]; f = font(24, "Bold"); cw = d.textlength(chip, font=f)
    d.rounded_rectangle([x0, 46, x0 + cw + 36, 90], 22, fill=s["acc"] + (255,)); d.text((x0 + 18, 54), chip, font=f, fill=INDIGO)
    y = 118
    ft = fserif(46 if len(s["title"]) < 20 else 40)
    for l in wrap(d, s["title"], ft, maxw):
        d.text((x0, y), l, font=ft, fill=NAVY); y += 62
    if s.get("sub"):
        for l in wrap(d, s["sub"], font(34, "SemiBold"), maxw):
            d.text((x0, y + 6), l, font=font(34, "SemiBold"), fill=BLUE); y += 44
    y += 16
    for lab, txt, col, ta in s["lines"]:
        a = ease((t - ta) / 0.6)
        if a <= 0: continue
        off = int((1 - a) * 18)
        lay2 = Image.new("RGBA", im.size, (0, 0, 0, 0)); d2 = ImageDraw.Draw(lay2)
        d2.text((x0, y + off), lab, font=font(20, "ExtraBold"), fill=dk(s["acc"]) + (255,))
        yy = y + 26 + off; fb = font(s.get("fs", 38), "SemiBold")
        for l in wrap(d2, txt, fb, maxw):
            d2.text((x0, yy), l, font=fb, fill=dk(col) + (255,)); yy += int(s.get('fs', 38) * 1.28)
        lay2.putalpha(lay2.getchannel("A").point(lambda v: int(v * a)))
        lay = Image.alpha_composite(lay, lay2); d = ImageDraw.Draw(lay)
        y = yy + 14
        LASTY[s['n']] = y
    k = s.get("keep")
    if k and t >= k[2]:
        a = ease((t - k[2]) / 0.6)
        lay2 = Image.new("RGBA", im.size, (0, 0, 0, 0)); d2 = ImageDraw.Draw(lay2)
        fb = font(32, "Bold"); ls = wrap(d2, k[1], fb, maxw - 44)
        hh = 54 + 42 * len(ls) + 16; ty = H - 110 - hh
        if LASTY.get(s['n'], 0) > ty: print('OVERFLOW', s['n'], LASTY[s['n']], ty)
        d2.rounded_rectangle([x0 - 8, ty, x0 + maxw + 8, ty + hh], 22, fill=GOLD + (255,))
        d2.text((x0 + 14, ty + 14), k[0].upper(), font=font(20, "ExtraBold"), fill=INDIGO)
        yy = ty + 46
        for l in ls: d2.text((x0 + 14, yy), l, font=fb, fill=INDIGO); yy += int(s.get('fs', 38) * 1.28)
        lay2.putalpha(lay2.getchannel("A").point(lambda v: int(v * a)))
        lay = Image.alpha_composite(lay, lay2); d = ImageDraw.Draw(lay)
    d.text((x0, H - 82), "SentinelRack · Amal Karaoud · Mahdi Ghozzi", font=font(22, "SemiBold"), fill=SUBC + (255,))
    # progression
    idx = [i for i, (_, sc) in enumerate(TL) if sc["n"] == s["n"]][0]
    bw = (pw - 88); d.rounded_rectangle([x0, H - 44, x0 + bw, H - 34], 5, fill=(150, 140, 200, 90))
    d.rounded_rectangle([x0, H - 44, x0 + bw * (idx + ease(t / s["dur"])) / len(TL), H - 34], 5, fill=s["acc"] + (255,))
    return Image.alpha_composite(im, lay).convert("RGB")

def src_to_out(x, y, win):
    x0, y0, x1, y1 = win
    return (x - x0) * PW / (x1 - x0), (y - 112 - y0) * H / (y1 - y0)

def draw_proto(s, t):
    p = min(1.0, t / s["dur"]); z = s["z"][0] + (s["z"][1] - s["z"][0]) * ease(p)
    if s["n"] == "s0": z = s["z"][0] + (s["z"][1] - s["z"][0]) * ease(t / 8.0)
    win = window(z, *s["f"])
    def render(name):
        return img(name).resize((PW, H), Image.BICUBIC, box=win)
    base = render(s["img"])
    if s.get("img2") and t > s["sw"]:
        base = Image.blend(base, render(s["img2"]), ease((t - s["sw"]) / 0.8))
    base = base.convert("RGBA"); ov = Image.new("RGBA", base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for (box, col, lab, lp, ta) in s.get("boxes", []):
        a = ease((t - ta) / 0.5)
        if a <= 0: continue
        pulse = 0.65 + 0.35 * math.sin((t - ta) * 5)
        (ax, ay), (bx, by) = src_to_out(box[0], box[1], win), src_to_out(box[2], box[3], win)
        grow = (1 - a) * 30
        d.rounded_rectangle([ax - grow, ay - grow, bx + grow, by + grow], 14, outline=col + (int(255 * a * pulse),), width=7)
        f = font(30, "ExtraBold"); lx, ly = src_to_out(lp[0], lp[1], win); tw = d.textlength(lab, font=f)
        d.rounded_rectangle([lx, ly, lx + tw + 30, ly + 52], 14, fill=INDIGO + (int(235 * a),))
        d.rectangle([lx, ly, lx + 8, ly + 52], fill=col + (int(255 * a),))
        d.text((lx + 20, ly + 6), lab, font=f, fill=CREAM + (int(255 * a),))
    if s.get("beep") and s["n"] in ("s5",):
        bx, by = src_to_out(330, 391, win)
        ph = (t % 1.0)
        if ph < 0.5:
            r = 70 + ph * 260
            d.ellipse([bx - r, by - r, bx + r, by + r], outline=MINT + (int(255 * (1 - ph * 2)),), width=9)
    if s.get("cap"):
        f = font(30, "SemiBold"); tw = d.textlength(s["cap"], font=f)
        d.rounded_rectangle([24, 22, 24 + tw + 40, 78], 16, fill=INDIGO + (225,)); d.text((44, 30), s["cap"], font=f, fill=GOLD)
    return Image.alpha_composite(base, ov).convert("RGB")

def draw_bilan(t):
    g = Image.linear_gradient("L").resize((W, H))
    im = Image.composite(Image.new("RGB", (W, H), P1), Image.new("RGB", (W, H), P0), g)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rectangle([0, 0, 18, H], fill=GOLD)
    d.text((110, 90), "Ce que la démonstration a prouvé", font=fserif(64), fill=NAVY)
    items = [(MINT, "1", "SentinelRack lit température, gaz et présence, puis décide d'un niveau."),
             (GOLD, "2", "À 80 °C, la cause TEMP apparaît sur l'OLED ; à 22,5 °C, elle n'y est pas."),
             (CORAL, "3", "L'alerte est visible (LED, écran) et prévue pour être entendue (buzzer)."),
             (SKY, "4", "Utile : la LED donne la gravité, l'écran la cause : on sait quoi vérifier.")]
    y = 230
    for i, (c, n, txt) in enumerate(items):
        a = ease((t - 0.8 - i * 1.6) / 0.6)
        if a <= 0: y += 124; continue
        l2 = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d2 = ImageDraw.Draw(l2)
        d2.ellipse([110, y, 180, y + 70], fill=c + (255,)); d2.text((133, y + 10), n, font=font(44, "ExtraBold"), fill=INDIGO)
        ls = wrap(d2, txt, font(42, "SemiBold"), 1600)
        for k, l in enumerate(ls): d2.text((220, y + 4 + 52 * k), l, font=font(42, "SemiBold"), fill=NAVY)
        l2.putalpha(l2.getchannel("A").point(lambda v: int(v * a))); lay = Image.alpha_composite(lay, l2); y += 124 + 52 * (len(ls) - 1)
    d = ImageDraw.Draw(lay)
    a = ease((t - 9) / 0.8)
    l2 = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d2 = ImageDraw.Draw(l2)
    d2.rounded_rectangle([110, 880, 1810, 1000], 30, fill=GOLD + (255,))
    d2.text((150, 896), "Limites : simulation Wokwi, MQ-2 simulé instable, e-mail en mode local, son reconstitué.", font=font(34, "SemiBold"), fill=INDIGO)
    d2.text((150, 944), "Amal Karaoud  ·  Mahdi Ghozzi", font=font(40, "ExtraBold"), fill=INDIGO)
    l2.putalpha(l2.getchannel("A").point(lambda v: int(v * a))); lay = Image.alpha_composite(lay, l2)
    return Image.alpha_composite(im.convert("RGBA"), lay).convert("RGB")

def scene_frame(s, t):
    if s["n"] == "s8": return draw_bilan(t)
    f = Image.new("RGB", (W, H)); f.paste(draw_proto(s, t), (0, 0)); f.paste(draw_panel(s, t), (PW, 0)); return f

def frame(i):
    T = i / FPS; cur = None; prev = None
    for k, (t0, s) in enumerate(TL):
        if t0 <= T < t0 + s["dur"] + (0 if k == len(TL) - 1 else 0):
            cur = (k, t0, s)
    if cur is None: cur = (len(TL) - 1, TL[-1][0], TL[-1][1])
    k, t0, s = cur
    fr = scene_frame(s, T - t0)
    if k > 0 and T - t0 < T_OVER:
        pt0, ps = TL[k - 1]
        fr = Image.blend(scene_frame(ps, min(T - pt0, ps["dur"])), fr, ease((T - t0) / T_OVER))
    return np.asarray(fr).tobytes()

# --------------------------------------------------------------- audio
def make_audio(path):
    sr = 44100; n = int(TOTAL * sr); a = np.zeros(n, dtype=np.float32)
    def beeps(t0, t1):
        t = t0
        while t < t1:   # CRITIQUE : un pas = 500 ms, bip un pas sur deux
            i0 = int(t * sr); L = int(0.5 * sr); tt = np.arange(L) / sr
            sq = np.sign(np.sin(2 * np.pi * 2000 * tt)) * 0.18
            env = np.minimum(1, np.minimum(tt / 0.005, (0.5 - tt) / 0.01))
            a[i0:i0 + L] += (sq * env).astype(np.float32)[:max(0, min(L, n - i0))]
            t += 1.0
    t = {s["n"]: t0 for t0, s in TL}
    beeps(t["s4a"] + 2.0, t["s4a"] + 18); beeps(t["s4b"], t["s4b"] + 14); beeps(t["s5"], t["s5"] + 16)
    beeps(t["s6"], t["s6"] + 8); beeps(t["s7"], t["s7"] + 6)
    a = np.clip(a, -1, 1); pcm = (a * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "vid3/demo_v3.mp4"
    os.makedirs(os.path.dirname(out), exist_ok=True)
    wav = os.path.dirname(out) + "/buzzer.wav"; make_audio(wav)
    n = int(TOTAL * FPS)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(FPS), "-i", "-",
           "-i", wav, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
           "-shortest", "-metadata", "title=SentinelRack - demonstration", "-metadata", "artist=Amal Karaoud; Mahdi Ghozzi", "-movflags", "+faststart", out]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(2) as pool:
        for k, b in enumerate(pool.imap(frame, range(n), chunksize=4)):
            pr.stdin.write(b)
    pr.stdin.close(); pr.wait(); print("OK", TOTAL, out)
