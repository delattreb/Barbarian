# Flamme « Arcade », choisie par Bruno le 2026-12-25
Pour la salle du trône et l'arène. `flamme.bin` : WebP sans perte, à charger comme les autres images de lieu. `flamme.png` : la même image, pour la voir.

- Planche de 400 x 136 px : 16 images de 50 x 68, 8 par ligne, en boucle, 12 images par seconde. Un pixel de la planche est un gros pixel de la flamme.
- Pied de la flamme : milieu de la case, à 64 px du haut. Il se pose à `feux[i].y + 5 * z`.
- Taille d'un gros pixel, en unités de la scène : 4,2 pour les deux grands braseros du trône (z = 1,28), 2,8 pour les deux petits (z = 0,83) et pour l'arène. Cela fait 3 et 2 px dans l'image de 1600 x 900.
- Filtre au plus proche obligatoire (`TEXTURE_FILTER_NEAREST` sur un CanvasItem à part), sans compression BC7 : sinon les pixels bavent.
- Une flamme sur deux est retournée (gauche-droite). Décalage de départ : image `floor(time * 12 + i * 16 * 0.37) % 16`.
- Étincelles : 6 petits carrés par feu, alignés sur une grille de 4,2, sans rotation, `#ffd050` puis `#f0641a`. Calcul dans `sparks()` de `../page/index.html`.
- La lueur derrière la flamme (`_halo`) est gardée, centrée 50 * z au-dessus du brasero.
- Remplace `_flame` et `_tongue` de `place.gd`.
- La planche est produite par `../feu.py`. Aperçu : https://claude.ai/artifact/6czmtARzugK99NL9zMBY39 (bouton « 2. Arcade »).
