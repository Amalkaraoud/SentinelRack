# Soutenance SentinelRack (cybersécurité)

**Auteurs : Amal Karaoud et Mahdi Ghozzi**

SentinelRack surveille un local technique : température, gaz et fumée, intrusion, Wi-Fi. Il classe l'état en trois niveaux (OK, ATTENTION, CRITIQUE), l'affiche (écran OLED, LED, buzzer) et alerte par e-mail, avec un repli local si l'envoi échoue. La logique de décision (`firmware/monitor.py`) ne touche pas au matériel : elle est testée sur PC.

## Livrables publics

| Livrable | Où le trouver |
|---|---|
| Présentation PowerPoint (13 diapositives, fond pastel et visuels 3D, animations, vidéo intégrée, notes avec références au code) | [`presentation/SentinelRack_Soutenance.pptx`](presentation/SentinelRack_Soutenance.pptx) |
| Vidéo de démonstration (2 min 57, MP4, sous-titrée, son du buzzer reconstitué) | [`video/SentinelRack_demo.mp4`](video/SentinelRack_demo.mp4) |
| Captures réelles du simulateur utilisées par la vidéo | [`video/captures/`](video/captures/) |
| Scripts qui ont produit les visuels et la vidéo | [`outils/`](outils/) |

La vidéo montre uniquement l'interface du prototype (circuit Wokwi), pour le scénario « surchauffe de nuit dans la salle technique » : situation de départ à 22,5 °C, action (température portée à 80 °C), résultat (écran OLED, LED rouge, buzzer), lecture de l'alerte et décision, puis détection de mouvement. Ce sont des captures réelles du 01/12/2026, animées avec des zooms, des surlignages et des sous-titres : ce n'est pas un enregistrement continu de l'écran. Le simulateur Wokwi n'est pas capturé en audio : le son du buzzer est reconstitué d'après le firmware (`buzzer_on` : 2 kHz, bips de 500 ms en CRITIQUE) et placé sur les moments où l'alerte est visible à l'écran.

## Lancer le projet

1. **Simulation** : ouvrir <https://wokwi.com/projects/480883995310326785> et cliquer sur Play. Le curseur du DHT22 règle la température, le capteur PIR a un bouton « Simulate motion ». Pour recréer le projet, voir la section « Run it » du [README principal](../README.md).
2. **Tests** : `python3 -m pytest -q tests` (27 tests, réussis sur le commit `bec7da3`).
3. **E-mail** : copier `firmware/mail_config_example.py` en `mail_config.py` et renseigner ses propres identifiants (fichier ignoré par Git). Sans lui, les alertes restent sur l'écran et la console.

## Ce qui est observé, et ce qui ne l'est pas

Observé dans Wokwi le 01/12/2026 : démarrage ; à 22,5 °C, l'écran ne liste que la cause GAZ ; à 80 °C, la ligne des causes devient « !TEMP,GAZ », la LED rouge est allumée et l'e-mail bascule en repli local ; avec « Simulate motion », l'écran affiche PIR:OUI et ajoute la cause PIR.

Non observé : envoi d'un e-mail authentifié, comportement sur matériel réel, stabilité du MQ-2 simulé. Le MQ-2 simulé oscille entre 1800 et 2400 même à froid, et même avec le curseur du capteur à 0,1 ppm : l'état alterne donc ATTENTION et CRITIQUE avec la cause GAZ. La démonstration ne s'appuie donc pas sur la couleur seule, mais sur l'apparition de la cause TEMP. L'état CRITIQUE à 80 °C était déjà atteint par le gaz : la vidéo ne prétend pas que la température seule l'a provoqué.

Les sources utilisées pour la démonstration sont au commit `bec7da3` de `main`.
