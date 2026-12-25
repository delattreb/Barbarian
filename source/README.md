# Fabrication des images, des règles et des sons

Python 3.13. Pour tout ce qui passe par Blender :

```
pip install bpy==5.3.1 numpy scipy pillow OpenEXR
```

## Données MakeHuman
Les personnages partent du corps de MakeHuman, à placer dans `source/makehuman/` (ou ailleurs, avec la variable `MAKEHUMAN`) :
- `makehuman` 1.3.2 (PyPI) : `pip download --no-deps makehuman==1.3.2`, puis dézipper le `.whl` dans `makehuman/mh/` ;
- `makehuman-data` 0.0.2 (npm) : `npm pack makehuman-data@0.0.2`, puis extraire le `.tgz` dans `makehuman/md/`.

## Personnages : `combattants/`
À lancer depuis ce dossier. Prévoir quatre processus Blender au plus : au-delà, la mémoire manque. La variable `PY` choisit l'interpréteur Python.

- `rend3.py QUI SORTIE GESTES PAS` : les images d'un combattant. `CUT=body` ou `CUT=head` pour le corps ou la tête seuls, `SPP` pour la qualité. Exemple rapide : `SPP=2 python rend3.py hero essai idle 500`.
- `bash full.sh QUI` : tous les gestes d'un combattant dans `F2/QUI/`, environ 40 minutes, reprend où il s'est arrêté. QUI : hero, bandit, pirate, barbare, berserker, pretre, sicaire, gladiateur, legionnaire, mercenaire, noble.
- Le héros a aussi les gestes de la défaite spéciale : `python rend3.py hero F2/hero kn,kl,kd 4`.
- Le Colosse : `bash bossrun.sh`, puis `python rend3.py colosse B2/b ex,kk,li,la 4`, puis `bash bossfull.sh`.
- Le troll : `python trollrun.py F2/troll gk,gs,tl,tw,tk,tg,td 1`.
- `drag.sh QUI` recalcule seulement le corps traîné.

`hero2.py`, `foes.py`, `snow.py`, `temple.py`, `arena.py`, `throne.py`, `colossus.py` et `troll.py` décrivent les personnages ; `anim.py`, `moves2.py` et `boss.py` les gestes ; `blades.py` les épées. Les `meta*.json` conservés donnent les durées et les points de contact lus à l'étape suivante.

## Planches et règles : `planches/`
À lancer depuis ce dossier ; écrit dans `godot/`.
- `packrules2.py` : `rules.json`, durées, déplacements et portées communs.
- `bossrules.py` : `regles-colosse.json`, et rassemble les images du Colosse dans `combattants/F2/colosse/`. À lancer avant `packs.py colosse`.
- `packs.py QUI ../combattants/F2/QUI` : les planches et la table des images.
- `music.py` : les musiques.

## Décors : `decors/`
Voir [decors/README.md](decors/README.md). Dans le jeu, les images de `site/LIEU/` vont dans `godot/lieux/LIEU/`, avec l'extension `.bin`.

## Interface : `interface/`
Voir [interface/README.md](interface/README.md). Les images finies sont dans `godot/ui/`.

## Sons : `sons/`
`build.py` monte les sons à partir des banques d'origine (liens dans `godot/sons/SOURCES.md`), qui ne sont pas dans le dépôt.
