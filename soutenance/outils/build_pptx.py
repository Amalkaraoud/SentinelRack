# -*- coding: utf-8 -*-
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from content import *

BG=RGBColor(26,54,100); CREAM=RGBColor(255,241,208); CORAL=RGBColor(255,111,89); MINT=RGBColor(63,224,181)
GOLD=RGBColor(255,200,87); SKY=RGBColor(110,193,255); PANEL=RGBColor(38,76,138); DARK=RGBColor(18,38,76)
FONT="Arial"
prs=Presentation(); prs.slide_width=Inches(13.333); prs.slide_height=Inches(7.5)
blank=prs.slide_layouts[6]

def new(n):
    s=prs.slides.add_slide(blank)
    s.background.fill.solid(); s.background.fill.fore_color.rgb=BG
    bar=s.shapes.add_shape(MSO_SHAPE.RECTANGLE,0,0,Inches(0.18),prs.slide_height); bar.fill.solid(); bar.fill.fore_color.rgb=[MINT,CORAL][SPEAKER[n]=="Mahdi"]; bar.line.fill.background(); bar.name="Barre"
    return s

def tb(s,x,y,w,h,text,size=20,color=CREAM,bold=False,align=PP_ALIGN.LEFT,anchor=MSO_ANCHOR.TOP,name=None):
    t=s.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h)); tf=t.text_frame; tf.word_wrap=True; tf.vertical_anchor=anchor
    lines=text if isinstance(text,list) else [text]
    for i,l in enumerate(lines):
        p=tf.paragraphs[0] if i==0 else tf.add_paragraph()
        r=p.add_run(); r.text=l; r.font.size=Pt(size); r.font.color.rgb=color; r.font.bold=bold; r.font.name=FONT; p.alignment=align
    if name: t.name=name
    return t

def title(s,n,sub=None):
    tb(s,0.6,0.35,12,0.9,TITLES[n],34,CREAM,True,name="Titre")
    who="Amal Karaoud" if SPEAKER[n]=="Amal" else "Mahdi Ghozzi"
    tb(s,10.3,7.0,2.8,0.35,"%s · %d/13"%(who,n),12,SKY,align=PP_ALIGN.RIGHT,name="Pied")
    if sub: tb(s,0.6,1.15,12,0.5,sub,18,GOLD,name="Sous-titre")

def card(s,x,y,w,h,head,body,col,hs=22,bs=16,name=None):
    r=s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,Inches(x),Inches(y),Inches(w),Inches(h)); r.fill.solid(); r.fill.fore_color.rgb=PANEL
    r.line.color.rgb=col; r.line.width=Pt(3); r.adjustments[0]=0.08; r.name=(name or head)+" (carte)"
    tb(s,x+0.2,y+0.12,w-0.4,0.6,head,hs,col,True,name=(name or head)+" (titre)")
    tb(s,x+0.2,y+0.75,w-0.4,h-0.85,body,bs,CREAM,name=(name or head)+" (texte)")

def notes(s,n):
    t,r=SCRIPT[n]
    s.notes_slide.notes_text_frame.text="TEXTE ORAL (%s)\n%s\n\nRÉFÉRENCES (commit %s)\n%s"%(SPEAKER[n],t,COMMIT,r)

def table(s,x,y,w,h,rows,colw,hdrcol,fs=15):
    gt=s.shapes.add_table(len(rows),len(rows[0]),Inches(x),Inches(y),Inches(w),Inches(h)); t=gt.table
    for j,cw in enumerate(colw): t.columns[j].width=Inches(cw)
    for i,row in enumerate(rows):
        for j,val in enumerate(row):
            c=t.cell(i,j); c.fill.solid(); c.fill.fore_color.rgb=hdrcol if i==0 else (PANEL if i%2 else RGBColor(46,90,160))
            tf=c.text_frame; tf.word_wrap=True; p=tf.paragraphs[0]; r=p.add_run(); r.text=val
            r.font.size=Pt(fs+ (1 if i==0 else 0)); r.font.bold=(i==0); r.font.name=FONT; r.font.color.rgb=DARK if i==0 else CREAM
            c.margin_left=c.margin_right=Inches(0.12)
    gt.name="Tableau"; return gt

# 1 cover
s=new(1); notes(s,1)
tb(s,0.8,1.5,7,1.4,"SentinelRack",66,CREAM,True,name="Titre")
tb(s,0.8,2.9,7,1.0,"Le gardien de nuit d'un local technique",28,GOLD,name="Sous-titre")
tb(s,0.8,3.9,7,0.6,"Soutenance · Systèmes, réseaux et cybersécurité",20,SKY,name="Contexte")
tb(s,0.8,5.0,7,1.2,["Amal Karaoud","Mahdi Ghozzi"],30,MINT,True,name="Auteurs")
s.shapes.add_picture("arch_3d.png",Inches(7.4),Inches(0.3),height=Inches(6.9)).name="Visuel 3D (couches)"
# 2 enjeu
s=new(2); notes(s,2); title(s,2,"Un local technique concentre des équipements critiques : une dégradation physique devient une indisponibilité.")
items=[("Chaleur","Attention ≥ 28 °C\nCritique ≥ 35 °C\nCapteur DHT22",CORAL),("Fumée / gaz","Pré-alerte > 1500\nCritique > 2000\nCapteur MQ-2",GOLD),
       ("Intrusion","Mouvement détecté\nNiveau attention\nCapteur PIR",MINT),("Perte de suivi","Wi-Fi perdu ou\npasserelle muette\nSonde TCP",SKY)]
for i,(h,b,c) in enumerate(items): card(s,0.6+i*3.1,2.2,2.9,3.6,h,b.split("\n"),c,22,22)
tb(s,0.6,6.2,12,0.6,"Seuils de température et d'humidité : choix du projet, pas une norme appliquée.",16,SKY,name="Précision")
# 3 question
s=new(3); notes(s,3); title(s,3)
tb(s,0.8,1.6,11.8,2.2,"Un ESP32, trois capteurs et du code testable suffisent-ils à détecter, qualifier et signaler une dégradation physique d'un local technique ?",32,GOLD,True,name="Question")
for i,(h,b,c) in enumerate([("27 tests","pytest sur PC, tous réussis (commit bec7da3)",MINT),("Simulation","Wokwi : ESP32 + MicroPython",SKY),("3 niveaux","OK · ATTENTION · CRITIQUE",CORAL)]):
    card(s,0.8+i*4.0,4.3,3.7,2.1,h,[b],c,26,20)
tb(s,0.8,6.6,11,0.4,"Fil de la preuve : déclencheur → décision → alerte",18,CREAM,name="Fil")
# 4 archi
s=new(4); notes(s,4); title(s,4)
s.shapes.add_picture("arch_3d.png",Inches(0.4),Inches(1.1),height=Inches(5.9)).name="Visuel 3D (couches)"
layers=[("1 · Capteurs",MINT,"DHT22 (GPIO 15) · MQ-2 (GPIO 34) · PIR (GPIO 14)"),("2 · Décision",GOLD,"monitor.py : evaluate() → niveau + causes, sans matériel"),
        ("3 · Sorties",CORAL,"OLED SSD1306 · LED verte/jaune/rouge · buzzer"),("4 · Réseau et alertes",SKY,"Wi-Fi · NTP · e-mail SMTP · repli local")]
for i,(h,c,b) in enumerate(layers):
    y=1.4+i*1.2
    tb(s,6.0,y,6.8,0.45,h,24,c,True,name=h+" (titre)"); tb(s,6.0,y+0.45,6.8,0.7,b,19,CREAM,name=h+" (texte)")
tb(s,6.0,6.3,6.8,0.8,"Seule la couche 2 ne touche pas au matériel : elle se teste sur PC.",18,GOLD,True,name="Conséquence")
# 5 parcours
s=new(5); notes(s,5); title(s,5,"De la mesure à l'alerte : cinq étapes")
steps=[("Mesure","gaz : moyenne de 5 lectures\nDHT22 : toutes les 2 s",MINT),("evaluate()","niveau global\n+ liste des causes",GOLD),("Sorties","LED · buzzer · OLED\nà chaque tour (0,5 s)",CORAL),
       ("Alertes","1 e-mail par cause\nPuis ≤ 1 / 120 s",SKY),("notify","SMTP, sinon repli local\n(OLED + console)",MINT)]
for i,(h,b,c) in enumerate(steps):
    x=0.5+i*2.5
    card(s,x,2.4,2.2,3.0,h,b.split("\n"),c,18,18)
    if i<4:
        a=s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW,Inches(x+2.22),Inches(3.5),Inches(0.26),Inches(0.4)); a.fill.solid(); a.fill.fore_color.rgb=CREAM; a.line.fill.background(); a.name="Flèche %d"%(i+1)
tb(s,0.5,5.9,12.3,0.5,"Cadence : boucle 500 ms · DHT22 2 s · test réseau 10 s",18,SKY,name="Cadence")
# 6 choix 1
s=new(6); notes(s,6); title(s,6)
rows=[["Choix","Ce qu'il protège","Compromis accepté"],
      ["Décision = fonction pure (monitor.py)","Fiabilité du verdict, testable sans matériel","Un fichier de plus à maintenir"],
      ["Gaz critique strictement > 2000","Alignement avec le TP, test qui verrouille le seuil","Valeur de 2000 exacte = attention seulement"],
      ["Pré-alerte à 1500 (75 %)","Marge de réaction avant le critique","Plus d'alertes de niveau attention"],
      ["Préchauffage MQ-2 : 10 s ignorées","Pas de fausse alarme au démarrage","Fenêtre aveugle de 10 s"]]
table(s,0.6,1.6,12.1,4.6,rows,[4.0,4.4,3.7],GOLD,19)
# 7 choix 2
s=new(7); notes(s,7); title(s,7)
cs=[("Anti-spam","1 e-mail par cause, puis ≤ 1 / 120 s ; réessai après 30 s si échec.\nCompromis : moins de bruit, information moins fréquente.",CORAL),
    ("Pas d'e-mail réseau","Pas d'e-mail pour WIFI ni GW : le canal est celui qui est tombé.\nL'alerte reste sur l'OLED.",SKY),
    ("Sonde TCP (port 53)","ICMP indisponible : une connexion acceptée ou refusée prouve que la passerelle répond.",GOLD),
    ("Secrets hors dépôt","mail_config.py est ignoré par Git ; un modèle d'exemple est fourni.",MINT)]
for i,(h,b,c) in enumerate(cs): card(s,0.6+(i%2)*6.2,1.5+(i//2)*2.75,5.9,2.5,h,b.split("\n"),c,24,20)
# 8 scénario
s=new(8); notes(s,8); title(s,8,"Scénario défensif, en environnement de test (simulateur Wokwi, données non sensibles)")
st=[("Déclencheur","Curseur DHT22\nBouton « Simulate motion »",CORAL),("Entrée","T = 80 °C puis 34,1 °C\npir = 1",GOLD),("Parcours","read_dht → evaluate()\n→ sorties + notify",SKY),("Résultat","Console série :\nétat, causes, MAIL> LOCAL",MINT)]
for i,(h,b,c) in enumerate(st):
    x=0.5+i*3.15; card(s,x,2.1,2.85,2.7,h,b.split("\n"),c,18,19)
    if i<3:
        a=s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW,Inches(x+2.88),Inches(3.2),Inches(0.25),Inches(0.4)); a.fill.solid(); a.fill.fore_color.rgb=CREAM; a.line.fill.background(); a.name="Flèche %d"%(i+1)
tb(s,0.6,5.2,12,1.5,["Décision permise : intervenir, vérifier ou ignorer, selon le niveau et la cause.","Conditions : capteurs simulés ; aucun compte e-mail configuré ; réseau de simulation ouvert."],18,CREAM,name="Décision et conditions")
# 9 vidéo
s=new(9); notes(s,9); title(s,9,"Captures réelles du simulateur Wokwi, animées (montage du 01/12/2026)")
mv=s.shapes.add_movie("SentinelRack_demo.mp4",Inches(1.9),Inches(1.75),Inches(9.5),Inches(5.34),poster_frame_image="poster.png",mime_type="video/mp4"); mv.name="Vidéo de démonstration"
# 10 résultat
s=new(10); notes(s,10); title(s,10)
rows=[["Entrée","Sortie observée","Décision pour l'opérateur"],
      ["T = 80,0 °C","TEMP CRITIQUE · MAIL> LOCAL (pas de mail_config.py)","Intervenir sur la climatisation"],
      ["T = 34,1 °C","TEMP ATTENTION","Vérifier la ventilation"],
      ["pir = 1","« Presence : OUI » · alerte [ATTENTION]","Contrôler l'accès (badge, caméra)"],
      ["Gaz = 2207 (sans action)","GAZ CRITIQUE (valeur simulée instable)","Ne pas conclure : oscillation du MQ-2 simulé"]]
table(s,0.6,1.5,12.1,3.9,rows,[3.0,5.1,4.0],CORAL,19)
tb(s,0.6,5.7,12.1,1.2,["Observé à l'exécution (Wokwi). Les décisions sont une interprétation à valider avec les procédures du site.","Le gaz oscille autour de 2000 : le seuil n'est pas prouvé stable."],16,SKY,name="Réserves")
# 11 limites
s=new(11); notes(s,11); title(s,11)
cols=[("Observé",MINT,["Démarrage, Wi-Fi, NTP","TEMP 34,1 °C et 80 °C","PIR et alerte","Repli local sans e-mail"]),
      ("Étayé par le code",GOLD,["Commandes série n, m, s, g sans authentification","Wi-Fi de simulation ouvert","TLS : pas de validation explicite du certificat (chemin MicroPython)"]),
      ("À vérifier",CORAL,["Envoi d'e-mail authentifié","Certificat TLS sur matériel réel","Stabilité du MQ-2","Comportement sur vrai local"])]
for i,(h,c,b) in enumerate(cols): card(s,0.6+i*4.15,1.6,3.95,4.9,h,b,c,24,20)
# 12 indicateurs
s=new(12); notes(s,12); title(s,12,"Quatre indicateurs que le binôme peut expliquer au jury")
ks=[("Délai événement → alerte","Borne déduite du code : quelques secondes.\nNon mesurée : à chronométrer.",CORAL),("Fausses alertes / jour","Essentiel avec le MQ-2.\nÀ compter sur une durée longue.",GOLD),
    ("Livraison des e-mails","Envoyés / tentés, par cause.\nNon mesuré : e-mail non testé.",SKY),("Couverture des scénarios","10 scénarios sur PC ; 4 types rejoués dans Wokwi.",MINT)]
for i,(h,b,c) in enumerate(ks): card(s,0.6+(i%2)*6.2,1.8+(i//2)*2.6,5.9,2.4,h,b.split("\n"),c,24,20)
# 13 conclusion
s=new(13); notes(s,13); title(s,13)
for i,(h,b,c) in enumerate([("Apport","Une chaîne complète, du capteur à l'alerte, avec repli local.",MINT),("Limites","Capteurs simulés · e-mail non validé · commandes non authentifiées.",GOLD),("Suite","Mesurer délai d'alerte et fausses alertes sur du matériel réel.",CORAL)]):
    card(s,0.6+i*4.15,1.7,3.95,3.2,h,[b],c,28,24)
tb(s,0.6,5.4,12,0.6,"Merci. Questions ?",36,CREAM,True,name="Merci")
tb(s,0.6,6.2,12,0.5,"github.com/Amalkaraoud/SentinelRack · Amal Karaoud · Mahdi Ghozzi",16,SKY,name="Références")
cp=prs.core_properties; cp.author="Amal Karaoud; Mahdi Ghozzi"; cp.last_modified_by="Amal Karaoud"; cp.title="SentinelRack : soutenance"; cp.comments=""
prs.save("SentinelRack_Soutenance.pptx"); print("saved")
