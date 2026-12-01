# -*- coding: utf-8 -*-
import re
from content import *
WPM=130
def words(t): return len(re.sub(r"\[.*?\]","",t).split())
A=[i for i in SPEAKER if SPEAKER[i]=="Amal"]; M=[i for i in SPEAKER if SPEAKER[i]=="Mahdi"]
wa=sum(words(SCRIPT[i][0]) for i in A); wm=sum(words(SCRIPT[i][0]) for i in M)
ta=wa/WPM*60; tm=wm/WPM*60
VID=166.6; TR=12*3+10+5   # 12 changements de diapo x 3 s + lancement video 10 s + passage de parole 5 s
total=ta+tm+VID+TR
fmt=lambda s:"%d min %02d s"%(s//60,round(s%60))
stats=dict(wa=wa,wm=wm,ta=ta,tm=tm,VID=VID,TR=TR,total=total)
if __name__=="__main__":
    L=[]
    L.append("# SentinelRack : script oral de soutenance\n")
    L.append("**Auteurs : Amal Karaoud et Mahdi Ghozzi** · Commit de référence : `%s` · Public : jury d'examen en systèmes, réseaux et cybersécurité\n"%COMMIT)
    L.append("## Répartition et durées\n")
    L.append("| Bloc | Diapositives | Mots | Temps parlé (130 mots/min, estimé) |\n|---|---|---|---|")
    L.append("| Amal Karaoud | 1 à 7 | %d | %s |"%(wa,fmt(ta)))
    L.append("| Mahdi Ghozzi | 8 à 13 | %d | %s |"%(wm,fmt(tm)))
    L.append("| Vidéo de démonstration (diapositive 9) | 9 | MP4 mesuré : 166,6 s | %s |"%fmt(VID))
    L.append("| Transitions, passage de parole, lancement vidéo (estimé) | 12 changements × 3 s + 10 s + 5 s | | %s |"%fmt(TR))
    L.append("| **Total prévu devant le jury** | | | **%s** |\n"%fmt(total))
    L.append("Le débit de 130 mots par minute est une hypothèse de lecture posée, avec pauses ; le texte n'a pas été chronométré à voix haute. À chronométrer une fois avant le passage.\n")
    L.append("Le temps de transition (51 s) est une estimation, pas une mesure. La durée du MP4 est mesurée avec ffprobe.\n")
    L.append("## Texte oral\n")
    for i in range(1,14):
        t,r=SCRIPT[i]
        if i==1: L.append("### Bloc d'Amal Karaoud : diapositives 1 à 7 (parlé : %s)\n"%fmt(ta))
        if i==8: L.append("### Bloc de Mahdi Ghozzi : diapositives 8 à 13 (parlé : %s, hors vidéo)\n"%fmt(tm))
        L.append("**Diapositive %d · %s · %s**\n"%(i,TITLES[i],SPEAKER[i]))
        if i==7:
            L.append("> *Phrase de passage (dernière phrase d'Amal) : « Mahdi, je te passe la parole pour la démonstration. »*\n")
        if i==9:
            L.append("> *Introduction à la vidéo, puis lancer le MP4 intégré. Lecture de secours : ouvrir `SentinelRack_demo.mp4`.*\n")
        if i==10:
            L.append("> *Phrase de reprise après la diffusion : « Reprenons ce que l'on a vu. »*\n")
        L.append(t+"\n")
        L.append("*Références (présentateur) :* "+r+"\n")
    L.append("## Effets 3D et mouvement non intégrés dans les fichiers\n")
    L.append("Le PPTX livré contient un visuel 3D isométrique fixe (diapositives 1 et 4) et aucune animation ni transition Morphose. Les effets ci-dessous restent à ajouter, dans PowerPoint ou Canva, pour la version animée.\n")
    L.append("| Diapo | Objets à animer | Déclenchement | Ordre et durée | État final |\n|---|---|---|---|---|")
    L.append("| 1 | Visuel 3D (4 couches) | Automatique, à l'ouverture | Les couches arrivent du haut vers le bas, 0,6 s chacune, décalage 0,3 s | Pile complète visible |")
    L.append("| 4 | Visuel 3D, puis 4 libellés | Au clic, 1 clic par couche | Éclatement vertical 0,8 s, puis chaque libellé en fondu 0,4 s dans l'ordre capteurs, décision, sorties, réseau | Quatre libellés visibles, couche 2 mise en avant |")
    L.append("| 5 | 5 cartes et 4 flèches | Au clic, synchronisé avec la parole | Carte 1, flèche, carte 2 … en fondu 0,4 s | Chaîne complète visible |")
    L.append("| 8 | 4 cartes et 3 flèches | Au clic | Déclencheur, donnée, parcours, résultat, fondu 0,4 s | Les quatre étapes visibles |")
    L.append("| 4 → 5 | Transition Morphose | Automatique | 1 s | Voir diapositive 5 |\n")
    L.append("Pour la diapositive 4, le visuel est une image unique : pour animer chaque couche séparément, il faut le redécouper en quatre images.\n")
    open("SCRIPT_ORAL.md","w",encoding="utf-8").write("\n".join(L))
    print(stats, fmt(total))
