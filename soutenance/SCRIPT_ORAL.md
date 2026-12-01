# SentinelRack : script oral de soutenance

**Auteurs : Amal Karaoud et Mahdi Ghozzi** · Commit de référence : `bec7da3` · Public : jury d'examen en systèmes, réseaux et cybersécurité

## Répartition et durées

| Bloc | Diapositives | Mots | Temps parlé (130 mots/min, estimé) |
|---|---|---|---|
| Amal Karaoud | 1 à 7 | 567 | 4 min 22 s |
| Mahdi Ghozzi | 8 à 13 | 434 | 3 min 20 s |
| Vidéo de démonstration (diapositive 9) | 9 | MP4 mesuré : 166,6 s | 2 min 47 s |
| Transitions, passage de parole, lancement vidéo (estimé) | 12 changements × 3 s + 10 s + 5 s | | 0 min 51 s |
| **Total prévu devant le jury** | | | **11 min 20 s** |

Le débit de 130 mots par minute est une hypothèse de lecture posée, avec pauses ; le texte n'a pas été chronométré à voix haute. À chronométrer une fois avant le passage.

Le temps de transition (51 s) est une estimation, pas une mesure. La durée du MP4 est mesurée avec ffprobe.

## Texte oral

### Bloc d'Amal Karaoud : diapositives 1 à 7 (parlé : 4 min 22 s)

**Diapositive 1 · SentinelRack · Amal**

Bonjour à toutes et à tous. Je suis Amal Karaoud, et voici Mahdi Ghozzi. Nous vous présentons SentinelRack, un gardien de nuit pour un local technique. Notre question est simple : peut-on détecter une dégradation physique du local, la qualifier, puis la signaler, avec un ESP32, trois capteurs et un code que l'on peut tester ? Je pose le problème et l'architecture. Mahdi vous montrera ensuite la preuve.

*Références (présentateur) :* Dépôt : github.com/Amalkaraoud/SentinelRack, commit de référence bec7da3 (branche main). Projet simulé dans Wokwi (ESP32, MicroPython). Visuel 3D : quatre couches, du capteur à l'alerte.

**Diapositive 2 · L'enjeu : protéger la disponibilité du local · Amal**

Un local technique concentre les équipements dont dépendent les services. Quatre dégradations physiques nous intéressent. La chaleur : le projet passe en attention à 28 degrés et en critique à 35. La fumée ou le gaz : un capteur MQ-2, critique au-dessus de 2000 sur l'échelle du convertisseur. L'intrusion : un capteur de mouvement. Et la perte de supervision : si le Wi-Fi ou la passerelle tombent, on ne voit plus rien. Ce sont d'abord des risques de disponibilité.

*Références (présentateur) :* Seuils : firmware/config.py lignes 22 à 25 (GAS_CRIT=2000, GAS_WARN=1500, TEMP_WARN=28.0, TEMP_CRIT=35.0). Humidité : HUM_LOW_WARN=20, HUM_HIGH_WARN=60, HUM_HIGH_CRIT=80. Le choix des seuils de température et d'humidité est celui du projet, pas une norme appliquée (commentaire de config.py).

**Diapositive 3 · La question posée au jury · Amal**

Voici la question à laquelle nous répondons. Un ESP32, trois capteurs et du code testable suffisent-ils à détecter, qualifier et signaler une dégradation physique ? La preuve attendue suit un fil : un déclencheur, une décision, une alerte. Nous avons trois éléments : vingt-sept tests automatiques, une simulation Wokwi, et une alerte à trois niveaux.

*Références (présentateur) :* 27 tests : commande python3 -m pytest -q tests, résultat observé « 27 passed in 0.16s » sur le commit bec7da3 (tests/test_monitor.py, tests/test_net_mail.py). Niveaux : monitor.py, constantes OK, WARN, CRIT (ligne 9).

**Diapositive 4 · Architecture : quatre couches · Amal**

L'architecture tient en quatre couches. En haut, les capteurs : un DHT22 pour la température et l'humidité, un MQ-2 pour le gaz et la fumée, un capteur PIR pour le mouvement. Ensuite la décision, dans le fichier monitor.py : c'est le cerveau, et il ne touche jamais au matériel. Puis les sorties : écran OLED, trois LED, un buzzer. Enfin le réseau : Wi-Fi, heure NTP, e-mail SMTP, avec un repli local si l'envoi échoue. Ce découpage a une conséquence directe : la décision est testable sur un simple PC.

*Références (présentateur) :* Broches : firmware/config.py (PIR GPIO14, MQ-2 GPIO34, DHT22 GPIO15, LED 12/4/2, buzzer 25, I2C 21/22). monitor.py ligne 1 : « Logique METIER pure du moniteur (aucun acces materiel) ». Câblage et capteurs : wokwi/diagram.json. Observé à l'exécution : le circuit s'affiche dans Wokwi (OLED, ESP32, trois LED, buzzer, DHT22, MQ-2, PIR).

**Diapositive 5 · Parcours d'une donnée · Amal**

Suivons une donnée. La boucle tourne toutes les 500 millisecondes. Le DHT22 est lu toutes les 2 secondes, car il ne supporte pas mieux. Le gaz est la moyenne de cinq lectures, pour filtrer le bruit. La fonction evaluate transforme ces mesures en un niveau global et une liste de causes. Le niveau pilote les LED, le buzzer et l'écran. Un gestionnaire d'alertes décide ensuite s'il faut envoyer un e-mail, et la fonction d'envoi tente le SMTP, ou bascule en local.

*Références (présentateur) :* main.py : read_gas (l.50, moyenne de GAS_SAMPLES=5), read_dht (l.58), set_outputs (l.68), boucle principale (alerts.due l.162, notify.send_alert l.165). monitor.py : evaluate (l.38), AlertManager.due (l.93). Cadence : TICK_MS=500, DHT_PERIOD_MS=2000, NET_PERIOD_MS=10000 (config.py l.31 à 33).

**Diapositive 6 · Choix techniques (1/2) : décider avec rigueur · Amal**

Premier choix : la décision est une fonction pure. Ce choix protège l'actif le plus précieux, la fiabilité du verdict : on le teste sans matériel. Deuxième choix : le seuil de gaz est strict. Au-dessus de 2000, critique. À 2000 exactement, seulement attention. Un test le verrouille. Une pré-alerte à 1500 laisse du temps avant le seuil. Troisième choix : dix secondes de préchauffage du MQ-2, pendant lesquelles on ignore le gaz. Le compromis est clair : on accepte une fenêtre aveugle de dix secondes au démarrage, pour éviter une fausse alarme.

*Références (présentateur) :* monitor.py gas_level (l.29) et test_gas_threshold_is_strictly_greater_than_2000 (tests/test_monitor.py). Préchauffage : config.py WARMUP_S=10 (l.35) et monitor.evaluate (gaz ignoré si warm), test_gas_ignored_during_warmup. Pré-alerte 1500 : choix du projet (75 % du seuil), config.py l.23.

**Diapositive 7 · Choix techniques (2/2) : alerter sans se piéger · Amal**

> *Phrase de passage (dernière phrase d'Amal) : « Mahdi, je te passe la parole pour la démonstration. »*

Alerter demande aussi de ne pas se piéger. Le gestionnaire envoie un e-mail une fois par cause, puis au plus toutes les deux minutes, et réessaie après trente secondes en cas d'échec. Le compromis : moins de bruit pour l'opérateur, mais une information moins fréquente. Il n'envoie pas d'e-mail pour une panne de réseau, puisque ce canal est justement celui qui est tombé : l'alerte reste sur l'écran. La passerelle est testée par connexion TCP, car le ping n'existe pas ici. Enfin, les identifiants SMTP vivent dans un fichier ignoré par Git. Mahdi, je te passe la parole pour la démonstration.

*Références (présentateur) :* monitor.py AlertManager (l.83) et due (l.93, exclusion de WIFI et GW l.101) ; config.py MAIL_COOLDOWN_S=120, MAIL_RETRY_S=30 (l.47 à 48). net.py gateway_probe (l.37) : connexion acceptée ou refusée = passerelle vivante. Repli : notify.py send_alert (l.18). .gitignore : firmware/mail_config.py et wokwi/mail_config.py ; modèle : firmware/mail_config_example.py.

### Bloc de Mahdi Ghozzi : diapositives 8 à 13 (parlé : 3 min 20 s, hors vidéo)

**Diapositive 8 · Le scénario de démonstration · Mahdi**

Merci Amal. Notre scénario est défensif et simple. Le déclencheur : dans le simulateur Wokwi, nous réglons le capteur de température, puis nous simulons un mouvement. La donnée d'entrée : 80 degrés, puis 34,1 degrés, puis un mouvement détecté. Elle traverse la lecture du capteur, la fonction evaluate, puis les sorties et la tentative d'e-mail. Le résultat observable, c'est la console série, qui date chaque changement d'état. Condition à retenir : les capteurs sont simulés, et aucun compte e-mail n'est configuré.

*Références (présentateur) :* Procédure exécutée le 01/12/2026 : ouvrir wokwi.com/projects/480883995310326785, bouton Play, curseur DHT22, bouton « Simulate motion » du PIR. Commit des sources : bec7da3 (le projet Wokwi est une copie de wokwi/). Résultats observés : voir la vidéo, captures à 10,9 s, 21,9 s, 39,8 s, 51,4 s et 1 min 07 s du simulateur.

**Diapositive 9 · Démonstration (2 min 47) · Mahdi**

> *Introduction à la vidéo, puis lancer le MP4 intégré. Lecture de secours : ouvrir `SentinelRack_demo.mp4`.*

Voici la démonstration, deux minutes quarante-sept. Regardez trois choses : la ligne de journal qui change d'état, la cause affichée, et le message MAIL LOCAL. [Lancer la vidéo.]

*Références (présentateur) :* Vidéo : SentinelRack_demo.mp4, 166,6 s, intégrée à cette diapositive. Lecture de secours : le MP4 séparé (dépôt, dossier soutenance). Ce sont des captures réelles du simulateur, animées ; ce n'est pas un enregistrement continu de l'écran.

**Diapositive 10 · Résultat observé et décision · Mahdi**

> *Phrase de reprise après la diffusion : « Reprenons ce que l'on a vu. »*

Reprenons ce que l'on a vu. À 80 degrés, la cause TEMP passe en critique, et l'e-mail bascule en repli local, faute de configuration : c'est exactement le comportement prévu. À 34,1 degrés, on est en attention. Avec le capteur de mouvement, le journal affiche présence oui, et une alerte attention. Chaque état renvoie à une décision pour l'opérateur : intervenir sur la climatisation, vérifier la ventilation, contrôler l'accès. Attention : le gaz simulé oscille autour de 2000, donc ce résultat-là ne prouve pas la stabilité du seuil.

*Références (présentateur) :* Observé à l'exécution : TEMP CRITIQUE à T=80,0 °C avec « MAIL> LOCAL pas de mail_config.py » ; TEMP ATTENTION à T=34,1 °C ; pir=1, « Presence : OUI », « ALERTE> [ATTENTION] Local technique : TEMP » ; GAZ=2207 > 2000 classé CRITIQUE sans action. Étayé par le code : monitor.py temp_level, evaluate, notify.send_alert (l.24). Les décisions d'opérateur sont une interprétation, à valider avec les procédures du site. docs/TESTS.md signale l'oscillation du MQ-2 simulé (1900 à 2100).

**Diapositive 11 · Limites : observé, étayé, à vérifier · Mahdi**

Soyons honnêtes sur les limites, en trois colonnes. Ce que nous avons observé : le démarrage, la température, le mouvement, le repli local. Ce que le code montre sans que nous l'ayons testé : les commandes série n, m, s et g n'ont aucune authentification, et le réseau de la simulation est ouvert. Ce qu'il reste à vérifier : un envoi d'e-mail authentifié, la validation du certificat TLS sur matériel réel, et la stabilité du MQ-2. Sur un vrai site, ce sont ces trois points qui conditionnent la confiance.

*Références (présentateur) :* Commandes série : main.py command (l.97). Réseau ouvert : config.py WIFI_SSID="Wokwi-GUEST", mot de passe vide (l.39 à 40). TLS : umail.py l.31 à 32, wrap_socket sans validation de certificat explicite dans le chemin MicroPython : étayé par le code, non testé. E-mail authentifié : README « Verified vs. not verified » : non vérifié dans Wokwi. Le MQ-2 simulé oscille : docs/TESTS.md.

**Diapositive 12 · Comment mesurer l'efficacité · Mahdi**

Comment dire que le contrôle est efficace ? Nous proposons quatre indicateurs. Le délai entre l'événement et l'alerte : le code laisse prévoir quelques secondes, mais nous ne l'avons pas mesuré. Le nombre de fausses alertes par jour, indispensable à cause du capteur de gaz. Le taux de livraison des e-mails. Et la couverture des scénarios rejoués sur le simulateur, aujourd'hui partielle : les dix scénarios sont couverts sur PC, quatre types seulement ont été rejoués dans Wokwi.

*Références (présentateur) :* Délai : borne déduite du code (DHT toutes les 2 s, boucle 0,5 s) ; non mesurée. Scénarios : docs/resultats_scenarios.json (S1 à S10, calculés sur PC par tools/run_scenarios.py). Rejoués dans Wokwi le 01/12/2026 : démarrage, TEMP 34,1 et 80 °C, PIR, GAZ > 2000.

**Diapositive 13 · Conclusion · Mahdi**

Pour conclure. SentinelRack montre qu'une décision de sécurité physique peut être simple, graduée et testable. Son apport : une chaîne complète, du capteur à l'alerte, avec un repli quand le réseau ou l'e-mail échouent. Ses limites sont connues : capteurs simulés, e-mail non validé, commandes non authentifiées. La suite logique : mesurer le délai d'alerte et les fausses alertes sur du matériel réel. Merci de votre attention, nous sommes prêts pour vos questions.

*Références (présentateur) :* Dépôt et release : voir SOUTENANCE.md dans le dépôt (commit de démonstration bec7da3). Crédits : Amal Karaoud, Mahdi Ghozzi.

## Effets 3D et mouvement non intégrés dans les fichiers

Le PPTX livré contient un visuel 3D isométrique fixe (diapositives 1 et 4) et aucune animation ni transition Morphose. Les effets ci-dessous restent à ajouter, dans PowerPoint ou Canva, pour la version animée.

| Diapo | Objets à animer | Déclenchement | Ordre et durée | État final |
|---|---|---|---|---|
| 1 | Visuel 3D (4 couches) | Automatique, à l'ouverture | Les couches arrivent du haut vers le bas, 0,6 s chacune, décalage 0,3 s | Pile complète visible |
| 4 | Visuel 3D, puis 4 libellés | Au clic, 1 clic par couche | Éclatement vertical 0,8 s, puis chaque libellé en fondu 0,4 s dans l'ordre capteurs, décision, sorties, réseau | Quatre libellés visibles, couche 2 mise en avant |
| 5 | 5 cartes et 4 flèches | Au clic, synchronisé avec la parole | Carte 1, flèche, carte 2 … en fondu 0,4 s | Chaîne complète visible |
| 8 | 4 cartes et 3 flèches | Au clic | Déclencheur, donnée, parcours, résultat, fondu 0,4 s | Les quatre étapes visibles |
| 4 → 5 | Transition Morphose | Automatique | 1 s | Voir diapositive 5 |

Pour la diapositive 4, le visuel est une image unique : pour animer chaque couche séparément, il faut le redécouper en quatre images.
