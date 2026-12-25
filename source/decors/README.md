# Décors

Python 3.13, `pip install bpy==5.3.1 numpy scipy pillow OpenEXR`. Lancer depuis ce dossier.

Forêt :
- `FW=2560 TALL=1 python scene.py far 1`, puis `mid 1.25`
- `FW=1600 TALL=1 python scene.py front 1.25`
- `python scene.py ferns 1.5 N` (N de 0 à 3)
- serpents : `python scene.py snake 1.5 L 0,48` et `R 0,48`

Col enneigé : mêmes plans avec `neige.py far 1`, `mid 1.25`, `front 1.25`, `plante 1.5 N`. `python neige.py serpent` recolore les serpents de la forêt.

Feuilles d'images : `python pack.py foret`, `python pack.py neige` (dans `site/`).

`geo.py` : formes. `rend.py` : caméra, encrage, brume, couleurs de lumière.

Repères de scène : images de 2560 px de large, plus 90 de débord sur les côtés et 483 au-dessus ; sol à y = 772 ; 272 px par mètre.
Vue fixe : les 2240 px du milieu, réduits à 1600 x 900. Combattants entre x = 400 et x = 2160.
Ordre d'affichage : fond, sol et arbres, combattants, troncs, serpents, plantes.

Temple en ruine : `temple.py far 1`, `mid 1.25`, `front 1.25`, `plante 1.5 N`, puis `serpent 1.5 L 0,48` et `R 0,48` (serpents recalculés pour les colonnes, environ 5 min).

Arène souterraine : `arene.py mid 1.25` (environ 9 min), `front 1.25`, `public 1.5 0` et `1` (spectateurs), `plante 1.5 N`, puis `arene.py serpent` (recolore les serpents du temple). Pas de plan `far`. `pack.py arene` assombrit les images ; les flammes sont dessinées par la page aux positions de `feux.json`.

## Spectateurs de l'arène (refaits)
`spectateurs/figures.py 0|1` (sorcier, femme) : corps MakeHuman posé avec le squelette du barbare, cape simulée (`cloak0/1.npy` en cache, à effacer pour la recalculer), cheveux, écrit `fig0/1.npz`. Il faut makehuman 1.3.2 et makehuman-data 0.0.2 : voir `../README.md`.
Puis, à côté de `arene.py` : `TALL=1 FW=2560 python3 arene.py public 3 N 0,25` (25 orientations de la tête) et `python3 pack.py arene`. La page choisit l'image selon la position du combat (`crowd`).

## Salle du trône
`spectateurs/heads.py 0..5` écrit les têtes `headN.npz` (même corps MakeHuman que les spectateurs), à placer à côté de `trone.py`. Puis `TALL=1 FW=2560 python3 trone.py mid 1.3` (environ 8 min), `TALL=1 FW=1600 python3 trone.py front 1.3`, `FW=1600 python3 trone.py plante 1.3 N` (N de 0 à 3), `python3 trone.py serpent` (recolore les images de `out-temple/`), et `python3 pack.py trone`. La pénombre se règle dans `pack.py` (masque `m`), sans refaire le rendu.
