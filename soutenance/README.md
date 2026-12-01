# Soutenance SentinelRack (cybersécurité)

**Auteurs : Amal Karaoud et Mahdi Ghozzi**

SentinelRack surveille un local technique : température, gaz et fumée, intrusion, Wi-Fi. Il classe l'état en trois niveaux (OK, ATTENTION, CRITIQUE), l'affiche (écran OLED, LED, buzzer) et alerte par e-mail, avec un repli local si l'envoi échoue. La logique de décision (`firmware/monitor.py`) ne touche pas au matériel : elle est testée sur PC.

## Livrables publics

| Livrable | Où le trouver |
|---|---|
| Présentation PowerPoint (13 diapositives, animations, vidéo intégrée, notes avec références au code) | [`presentation/SentinelRack_Soutenance.pptx`](presentation/SentinelRack_Soutenance.pptx) |
| Vidéo de démonstration (2 min 03, MP4) | [`video/SentinelRack_demo.mp4`](video/SentinelRack_demo.mp4) |
| Captures réelles du simulateur utilisées par la vidéo | [`video/captures/`](video/captures/) |
| Scripts qui ont produit les visuels et la vidéo | [`outils/`](outils/) |

La vidéo montre uniquement l'interface du prototype (circuit Wokwi). Ce sont des captures réelles du 01/12/2026, animées avec des zooms et des annotations : ce n'est pas un enregistrement continu de l'écran.

## Lancer le projet

1. **Simulation** : ouvrir <https://wokwi.com/projects/480883995310326785> et cliquer sur Play. Le curseur du DHT22 règle la température, le capteur PIR a un bouton « Simulate motion ». Pour recréer le projet, voir la section « Run it » du [README principal](../README.md).
2. **Tests** : `python3 -m pytest -q tests` (27 tests, réussis sur le commit `bec7da3`).
3. **E-mail** : copier `firmware/mail_config_example.py` en `mail_config.py` et renseigner ses propres identifiants (fichier ignoré par Git). Sans lui, les alertes restent sur l'écran et la console.

## Ce qui est observé, et ce qui ne l'est pas

Observé dans Wokwi : démarrage, température à 80 °C et 35,2 °C (LED rouge, état CRITIQUE), mouvement PIR (présence OUI, alerte ATTENTION), repli local de l'e-mail.

Non observé : envoi d'un e-mail authentifié, comportement sur matériel réel, stabilité du MQ-2 simulé (il oscille autour du seuil 2000).

Les sources utilisées pour la démonstration sont au commit `bec7da3` de `main`.
