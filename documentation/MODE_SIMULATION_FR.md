# Tester Pi-Somfy sans émettre en radio

Le backend `simulation` permet d'installer et de tester Pi-Somfy sur le
Raspberry Pi 3 avant l'arrivée du CC1101. Il n'accède ni au GPIO, ni au SPI,
ni à la radio. Il ne modifie pas les rolling codes enregistrés.

## Configuration

Créer une configuration de test séparée afin de ne pas mélanger les volets de
production et les essais :

```sh
cp defaultConfig.conf operateShutters-simulation.conf
nano operateShutters-simulation.conf
```

Définir au minimum :

```ini
[General]
RFBackend = simulation
HTTPPort = 8080
```

Laisser `RXGPIO` commenté. S'il est présent, il est volontairement ignoré en
simulation. Le port 8080 permet un lancement sans `sudo`.

## Lancement de l'interface web

Depuis le répertoire du projet et son environnement virtuel :

```sh
.venv/bin/python operateShutters.py -c operateShutters-simulation.conf -a
```

Ouvrir ensuite `http://ADRESSE_DU_PI3:8080/`. Un bandeau jaune confirme le
mode simulation. Les commandes de l'interface sont traitées et l'état simulé
évolue, mais aucune trame RF n'est émise.

L'ajout d'un volet permet de tester l'interface et l'API, mais la commande
`program` simulée ne peut évidemment pas appairer un volet réel.

## Test avec Home Assistant

Le composant personnalisé Home Assistant peut pointer vers
`http://ADRESSE_DU_PI3:8080`. Cela permet de vérifier la découverte des volets,
les commandes et le suivi de position par l'API locale sans matériel radio.

MQTT peut aussi être essayé en lançant avec `-a -m`, après avoir renseigné une
configuration MQTT de test. Ne publier aucun mot de passe dans Git.

## Passage ultérieur au CC1101

Conserver la configuration de simulation pour les futurs diagnostics. Après le
câblage et le prédiagnostic, créer une copie dédiée à la production, puis y
choisir `RFBackend = cc1101`. Ne jamais inventer ou réinitialiser les rolling
codes d'une télécommande déjà appairée.
