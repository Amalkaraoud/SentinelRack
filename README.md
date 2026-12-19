<div align="center">

<p><img src="assets/logo-fss.png" alt="Logo de la Faculté des Sciences de Sfax" width="96"></p>

# SentinelRack

ESP32 monitoring prototype for telecom equipment rooms, with local alerts, SMTP notification and host-side tests.

<img src="assets/banner.svg" alt="SentinelRack" width="100%">

**Le gardien de nuit de la salle technique télécom.**
Température · gaz et fumée · intrusion · Wi-Fi : surveillés en continu, avec alertes lumineuse, sonore et par e-mail.

![MicroPython](https://img.shields.io/badge/MicroPython-1.21-334155?logo=micropython&logoColor=white)
![ESP32](https://img.shields.io/badge/ESP32-simulé%20sur%20Wokwi-334155)
![Tests](https://img.shields.io/badge/tests-27%20réussis-334155)

**[LANCER LA SIMULATION (Wokwi)](https://wokwi.com/projects/480883995310326785)**

**[Full Report (PDF)](Full_Report/Rapport_surveillance_local_technique.pdf) &nbsp;·&nbsp; [Présentation finale (PowerPoint)](Presentation/SentinelRack_Soutenance.pptx)**

</div>

## Portfolio overview

**Problem.** A telecom equipment room needs local alerting when environmental conditions or motion require attention.

**Implementation.** An ESP32 reads temperature, gas and movement sensors. A separate MicroPython decision module drives local indicators and email alerts, with local fallback when email fails.

**Evidence and scope.** The repository includes Wokwi simulation and host tests for decision logic and network/email behavior. Field performance and sensor calibration require physical validation.

---

## Documents

| Document | Accès |
|---|---|
| **Full Report** : contexte, objectifs, architecture, fonctionnement, traçabilité, tests, limites | [PDF](Full_Report/Rapport_surveillance_local_technique.pdf) · [Word](Full_Report/Rapport_surveillance_local_technique.docx) |
| **Présentation finale** : 13 diapositives animées, vidéo de démonstration intégrée (2 min 57), notes avec références au code | [PowerPoint (.pptx)](Presentation/SentinelRack_Soutenance.pptx) |

Sur GitHub, ouvrir un `.pptx` ou un `.docx` le télécharge : utiliser le bouton « Download raw file » ou le PDF du rapport pour le lire dans le navigateur. La vidéo est jouée dans PowerPoint, en mode diaporama, à la diapositive 9 (son du buzzer reconstitué d'après le firmware).

## Le projet en bref

SentinelRack surveille un local technique avec un ESP32 (MicroPython) : un DHT22 (température, humidité), un MQ-2 (gaz et fumée) et un capteur PIR (mouvement). Il classe l'état en trois niveaux, l'affiche (écran OLED, trois LED, buzzer) et envoie une alerte par e-mail, avec un repli local si l'envoi échoue. La logique de décision (`firmware/monitor.py`) ne touche pas au matériel : elle est testée sur PC.

```mermaid
flowchart LR
  A[DHT22<br/>température · humidité] --> E
  B[MQ-2<br/>gaz · fumée] --> E
  C[PIR<br/>mouvement] --> E
  E{{ESP32 · MicroPython<br/>monitor.py décide}} --> O[OLED 7 lignes]
  E --> L[LED verte · jaune · rouge]
  E --> Z[Buzzer]
  E -- Wi-Fi --> M[E-mail SMTP]
  E -. repli .-> F[OLED + console série]
```

| Niveau | Exemples de déclencheurs | Sortie |
|---|---|---|
| NORMAL | toutes les valeurs dans la plage | LED verte |
| ATTENTION | T ≥ 28 °C · gaz > 1500 · humidité hors 20–60 % · mouvement · Wi-Fi ou passerelle perdus | LED jaune, bip bref toutes les 5 s |
| CRITIQUE | T ≥ 35 °C · gaz > 2000 · humidité > 80 % | LED rouge, bips rapides, e-mail |

## Lancer le projet

1. **Simulation en ligne (le plus simple)** : ouvrir <https://wokwi.com/projects/480883995310326785> et cliquer sur Play. Le curseur du DHT22 règle la température ; le capteur PIR a un bouton « Simulate motion ».
2. **Recréer le projet dans Wokwi** : nouveau projet ESP32 MicroPython, remplacer `diagram.json`, ajouter les fichiers de `wokwi/`, puis lancer. Commandes de la console série : `n` simule une coupure réseau, `m` teste l'e-mail, `s` affiche l'état, `g` le diagnostic réseau.
3. **Tests sur PC** : `python3 -m pytest -q tests` (27 tests, réussis sur ce code).
4. **E-mail (facultatif)** : copier `firmware/mail_config_example.py` en `mail_config.py` et renseigner ses propres paramètres SMTP (Gmail demande un mot de passe d'application). Ce fichier est ignoré par Git : ne jamais le publier. Sans lui, les alertes restent sur l'écran et la console.

## Captures

| Normal | Gaz critique | Wi-Fi perdu | 36 °C + intrusion |
|---|---|---|---|
| <img src="assets/oled_normal.png" width="200"> | <img src="assets/oled_gaz.png" width="200"> | <img src="assets/oled_wifi.png" width="200"> | <img src="assets/oled_temp.png" width="200"> |

<p align="center">
  <img src="assets/wokwi_run_real.jpg" alt="Exécution réelle dans Wokwi" width="70%">
</p>

Les vues OLED sont reconstruites avec la vraie fonction d'affichage ; la dernière image est une capture réelle du simulateur.

## Fonctions

- **Capteurs :** DHT22, MQ-2 (seuil critique 2000, préchauffage de 10 s ignoré), PIR.
- **Décision :** NORMAL / ATTENTION / CRITIQUE avec la liste des causes actives (`TEMP`, `HUM`, `GAZ`, `PIR`, `WIFI`, `GW`, `DHT`).
- **Sorties :** écran OLED SSD1306 en I2C, LED verte, jaune et rouge, buzzer.
- **Réseau :** Wi-Fi, heure NTP, test de la passerelle par connexion TCP (le ping n'est pas disponible), e-mail SMTP avec limitation (une alerte par cause, puis au plus une toutes les 120 s) et repli local.

## Organisation du dépôt

| Dossier | Contenu |
|---|---|
| `firmware/` | code MicroPython : `main`, `monitor`, `net`, `notify`, `umail`, `ssd1306`, `config` |
| `wokwi/` | `diagram.json`, `wokwi.toml` et une copie à plat du firmware pour le simulateur |
| `tests/` | tests pytest et faux serveur SMTP local |
| `docs/` | matrice de traçabilité cours / TP, résultats des tests et des scénarios |
| `tools/` | générateurs de figures, de scénarios et du rapport |
| `Full_Report/` | le rapport complet (PDF et Word) |
| `Presentation/` | la présentation finale (PowerPoint) |

## Vérifié et non vérifié

- **Vérifié dans Wokwi :** démarrage, Wi-Fi (IP 10.10.0.2, passerelle 10.0.0.1), heure NTP, passerelle joignable sur le port TCP 53, repli local de l'e-mail. À 22,5 °C, l'écran ne liste que la cause GAZ ; à 80 °C, la ligne des causes devient « !TEMP,GAZ » avec la LED rouge ; « Simulate motion » affiche PIR:OUI et ajoute la cause PIR.
- **Non vérifié :** l'envoi d'un e-mail authentifié, le comportement sur matériel réel. Le MQ-2 simulé oscille entre 1800 et 2400 quelle que soit son réglage en ppm : l'état alterne donc ATTENTION et CRITIQUE autour du seuil 2000, même à froid.

## Licence

Copyright 2026 Amal Karaoud. SentinelRack est distribué sous [licence Apache 2.0](LICENSE).
Voir [NOTICE](NOTICE) pour les mentions relatives aux éléments tiers.
