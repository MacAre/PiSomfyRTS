# Preparation du Raspberry Pi 3 et du CC1101

Ce guide prepare une passerelle Somfy RTS dediee. Home Assistant reste sur
son installation existante : le Pi 3 execute uniquement PiSomfyRTS et dialogue
avec Home Assistant par l'API locale ou MQTT.

## Etat du support avec un seul module

Le code amont sait utiliser un CC1101 comme emetteur et sait utiliser un
CC1101 comme recepteur, mais ces deux chemins ont ete developpes comme deux
montages independants :

- l'emetteur utilise le SPI materiel (`/dev/spidev0.0`) et GDO0 sur GPIO4 ;
- le recepteur utilise un SPI logiciel sur GPIO21/20/19/16 et GDO0 sur GPIO26.

Il ne faut donc pas activer simultanement les deux fonctions avec un seul
module dans l'etat actuel du code. Le premier essai materiel sera uniquement
un test d'identification, puis un test d'emission autorise. Le partage fiable
du module entre TX et RX demandera un backend unifie qui restaure le mode RX
apres chaque emission.

## Cablage initial : CC1101 emetteur sur SPI0

Le module doit etre cable Pi eteint et alimente exclusivement en 3,3 V.

| CC1101 | Signal | GPIO BCM | Broche physique Pi 3 |
|---|---|---:|---:|
| GND | masse | - | 6 |
| VCC | 3,3 V | - | 17 |
| GDO0 | donnees asynchrones | GPIO4 | 7 |
| CSN | SPI0 CE0 | GPIO8 | 24 |
| SCK | SPI0 SCLK | GPIO11 | 23 |
| MOSI / SI | SPI0 MOSI | GPIO10 | 19 |
| MISO / SO / GDO1 | SPI0 MISO | GPIO9 | 21 |
| GDO2 | non connecte pour le premier test | - | - |

Utiliser l'antenne SMA 433 MHz fournie. Ne jamais connecter VCC ou une broche
logique au 5 V.

## Avant l'arrivee du module

Le prediagnostic est strictement en lecture seule :

```sh
python3 tools/cc1101_preflight.py
python3 tools/cc1101_preflight.py --json
```

Il verifie le modele du Pi, Python, l'activation declaree de SPI, la presence
de `/dev/spidev*` et les modules Python. Il n'ouvre pas le bus SPI et ne peut
donc pas emettre.

## Activation future de SPI

Cette etape modifie la configuration du Pi et peut demander un redemarrage.
Elle ne doit etre executee qu'avec l'accord de l'administrateur :

```sh
sudo raspi-config nonint do_spi 0
```

Apres le redemarrage autorise :

```sh
ls -l /dev/spidev0.0 /dev/spidev0.1
python3 tools/cc1101_preflight.py
```

## Configuration initiale sure

Tant que le module n'a pas ete valide, conserver :

```ini
RFBackend = raw_433
```

Le passage a `RFBackend = cc1101`, l'appairage et toute commande de volet ne
seront faits qu'apres validation de l'identification du composant et accord
explicite. Sauvegarder `operateShutters.conf` avant le premier appairage : ce
fichier contient les adresses et les rolling codes RTS.

## Strategie Home Assistant

Ne pas installer Home Assistant sur ce Pi 3. Pour la premiere version :

1. PiSomfyRTS fonctionne comme service systemd sur le Pi 3.
2. Home Assistant utilise le composant personnalise via l'API locale.
3. MQTT reste disponible pour les diagnostics et MQTT Discovery si souhaite.
4. Les sauvegardes incluent au minimum `operateShutters.conf` et son historique.
