# Audit CC1101 avant deploiement sur Raspberry Pi 3

Date de l'audit : 2026-12-22.

## Conclusion

La base est utilisable pour un prototype d'emission CC1101 sur Raspberry Pi 3,
mais elle n'est pas encore prete pour utiliser simultanement un module unique
en emission et reception. Aucun code ne doit etre deploye en production avant
le test du module et la validation des points marques bloquants.

## Points positifs

- generation de trames RTS et gestion des rolling codes deja presentes ;
- backend CC1101 d'emission separe du backend historique `raw_433` ;
- decodeur RTS de reception couvert par des tests de vecteurs, bruit et jitter ;
- suivi des telecommandes physiques et position estimee ;
- ecriture atomique du fichier de configuration ;
- interface Web, MQTT Discovery et composant Home Assistant ;
- service systemd et environnement virtuel documentes.

## Bloqueurs avant utilisation d'un seul CC1101

### B1 — Deux architectures radio independantes

L'emetteur ouvre le SPI materiel avec le paquet Python `cc1101` et utilise
GPIO4 pour GDO0. Le recepteur configure le CC1101 par SPI logiciel pigpio sur
GPIO21/20/19/16 et lit GDO0 sur GPIO26. Les deux chemins supposent donc deux
montages differents.

### B2 — Aucun retour automatique garanti en reception

Apres une emission, le backend emetteur ne reconfigure pas explicitement le
CC1101 avec les registres de reception de `receiver.py`. Le simple drapeau
`transmitting` empeche le decodeur de lire ses propres trames, mais ne commute
pas le transceiver entre TX et RX.

### B3 — Direction de GDO0

En emission, GDO0 est pilote par le Pi. En reception, GDO0 est pilote par le
CC1101. Un backend partage doit changer la direction GPIO sous verrou et
garantir qu'il n'y a jamais deux sorties actives en meme temps.

## Risques importants a corriger avant production

1. Le rolling code est incremente dans le fichier avant de savoir si
   l'emission radio a reussi. Cette strategie evite la reutilisation d'un code,
   mais plusieurs echecs consecutifs peuvent creer un ecart important.
2. Le service et l'application exigent actuellement root. Une reduction des
   privileges devra etre etudiee apres validation materielle.
3. Les identifiants MQTT sont stockes en clair dans `operateShutters.conf`.
   Les permissions du fichier devront etre limitees et aucun secret ne devra
   etre versionne.
4. Les dependances Python ne sont pas figees. Il faut produire un ensemble
   teste pour Debian 13 / Python 3.13 avant installation sur le Pi.
5. L'interface HTTP n'a pas de mot de passe par defaut. Elle doit rester sur le
   reseau local et recevoir une configuration explicite avant mise en service.

## Etat des tests pendant l'audit

Les tests du nouveau prediagnostic, de configuration RF et de service passent.
La suite complete amont contient des tests sautes faute de Flask/GPIO dans
l'environnement Windows et plusieurs erreurs d'isolation autour du faux module
`cc1101`. Ces erreurs ne prouvent pas une panne materielle, mais la suite devra
etre stabilisee avant d'etre utilisee comme garde-fou CI.

## Plan de validation

1. Executer `tools/cc1101_preflight.py` sur le Pi sans module.
2. Avec accord, activer SPI puis redemarrer le Pi.
3. Pi eteint, cabler le module selon le guide francais.
4. Lire l'identifiant PARTNUM/VERSION sans passer en emission.
5. Valider les registres et la frequence 433,42 MHz sur table.
6. Avec accord explicite, faire une premiere emission vers un seul volet test.
7. Sauvegarder adresse et rolling code apres chaque etape.
8. Concevoir puis tester le backend TX/RX partage avant d'activer l'ecoute des
   telecommandes physiques avec ce meme module.
