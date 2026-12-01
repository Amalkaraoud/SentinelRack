# Soutenance SentinelRack

**Auteurs : Amal Karaoud et Mahdi Ghozzi**

Les sources du projet utilisées pour la démonstration sont au commit `bec7da3` de la branche `main`. Les fichiers de soutenance sont ajoutés par la branche `soutenance-cybersecurite`.

| Fichier | Contenu |
|---|---|
| [`SentinelRack_Soutenance.pptx`](SentinelRack_Soutenance.pptx) | Présentation 16:9 de 13 diapositives, éditable, avec la vidéo intégrée et des notes de présentateur (texte oral et références au code) |
| [`SentinelRack_demo.mp4`](SentinelRack_demo.mp4) | Vidéo de démonstration de 2 min 47 s (166,6 s), à lancer séparément si la lecture intégrée échoue |
| [`SCRIPT_ORAL.md`](SCRIPT_ORAL.md) / [`SCRIPT_ORAL.docx`](SCRIPT_ORAL.docx) | Script oral réparti entre Amal (diapositives 1 à 7) et Mahdi (8 à 13), durées, références, effets à ajouter |
| [`captures_wokwi/`](captures_wokwi/) | Captures d'écran réelles du simulateur Wokwi, prises le 01/12/2026, source de la vidéo |
| [`outils/`](outils/) | Scripts qui ont produit la vidéo, le deck et le script (les chemins d'entrée sont à adapter) |

## Ce que la vidéo montre réellement

La vidéo est un montage de captures réelles du simulateur Wokwi (images fixes animées), et non un enregistrement continu de l'écran. Elle montre le démarrage, un gaz simulé au-dessus de 2000, la température à 80 °C puis 34,1 °C, un mouvement PIR, et la sortie réelle de `pytest` (27 tests réussis).

Non observé : l'envoi d'un e-mail authentifié, le comportement sur matériel réel, la stabilité du MQ-2 simulé.
