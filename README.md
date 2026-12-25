# Barbarian

![Le Héros face au Colosse, dans la salle du trône](docs/combat.webp)

Jeu de duel à l'épée en 2D, vu de côté, dans l'esprit de *Barbarian* (Palace Software, 1987). Les personnages sont modélisés et animés en 3D par des scripts Blender, puis rendus en images fixes. Le jeu tourne sous Godot 4.8.

Version actuelle : **2.3**

- Onze adversaires dans cinq lieux : la forêt, le col enneigé, le temple, l'arène et la salle du trône, où attend Le Colosse.
- Tournoi avec trois sauvegardes, combat libre, deux joueurs (clavier ou manettes), trois niveaux de difficulté.
- Décapitations, et un petit troll qui vient ramasser les corps. Le sang peut être coupé dans les options.

## Commandes par défaut

| Action | Joueur 1 | Joueur 2 | Manette |
|---|---|---|---|
| Se déplacer | Q, D | Gauche, Droite | Croix ou stick |
| Sauter, se baisser | Z, S | Haut, Bas | Croix ou stick |
| Frapper | Espace | Entrée | X |
| Parer (maintenu : garde tournoyante) | J | Ctrl | RB |
| Coup de pied | K | M | B |
| Roulade | L | Retour arrière | A |

Reculer + Frapper lance le coup qui décapite. Tous les coups sont décrits dans le menu du jeu, et les commandes se changent dans les options.

## Ouvrir le jeu dans Godot

1. Installer [Godot 4.8](https://godotengine.org/download), version standard.
2. Importer `godot/project.godot`. La première ouverture importe les images et les sons.
3. Lancer avec F5.

Tests des règles, depuis `godot/` :

```
godot --headless --path . --script res://tests.gd
```

## Fabriquer l'exécutable

1. Dans Godot, installer les modèles d'exportation (Éditeur, Gérer les modèles d'exportation).
2. Créer le dossier `godot/jeu/`.
3. Projet, Exporter, préréglage « Windows », Exporter le projet. Ou, depuis `godot/` :

```
godot --headless --path . --export-release "Windows" jeu/Barbarian.exe
```

L'exécutable (environ 500 Mo) n'est pas dans le dépôt.

## Contenu

- `godot/` : le projet du jeu, complet. Les fichiers `.bin` de `sprites/` et `lieux/` sont des images WebP, renommées pour que Godot ne les importe pas.
- `source/` : les scripts qui fabriquent les images, les règles et les sons. Voir [source/README.md](source/README.md).
- [LICENCES.md](LICENCES.md) : origine et licence des sons, des polices et du corps 3D de base.

Ne sont pas dans le dépôt : l'exécutable, les images calculées une par une avant leur assemblage en planches, les prototypes et les banques de sons d'origine.
