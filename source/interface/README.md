# Habillage de l'interface et du titre (25/12/2026)
Python 3.13, `pip install numpy scipy pillow`. Lancer depuis ce dossier.
- `relief.py` : moteur de relief 2D (hauteurs, matières, lumière par paliers, encrage). `Sheet(...).image()` donne un PNG transparent.
- `python hud.py acier|os|bronze foret,neige,...` : barres de vie `hud-STYLE-LIEU.png` (1920x230, transparent). Vie affichée : dernier argument de l'appel final (0,82 et 0,46).
- `python title.py acier|os|bronze` : écran de titre 1920x1080.
- `bg/` : images du jeu qui servent de fond ; `spr.py` y extrait les combattants.
- Polices : toutes sous licence OFL (Fontsource).
- `parts.py` : images séparées pour le jeu, dans `parts/` (à créer). `menus.py NOM` et `menus2.py NOM` : les menus. Ils reprennent des images de `parts/`, présentes dans `godot/ui/`.
- `portraits/` : personnages et épée rendus par Blender, utilisés dans les menus.
