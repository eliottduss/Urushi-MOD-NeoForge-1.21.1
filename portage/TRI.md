# Portage d'Urushi : tri entre la décoration et le reste

Relevé du 3 décembre 2026 sur le code d'Urushi 6.7.0 (Forge 1.20.1), décisions d'Eliott du même jour.
La liste complète, entrée par entrée, est dans `tri.csv` : identifiant, famille, classe Java, décision.
`python portage/trier.py` la régénère depuis le registre du mod.

## Ce qu'on garde

Le mod enregistre 1 470 blocs et objets. Le portage en garde 1 108 :

| Gardé | Entrées |
|---|---:|
| Construction : enduits, bois lissés, tuiles, toits, shōji, fusuma, lanternes, rouleaux suspendus, futons, coussins, meubles de rangement | 980 |
| Nature et bois : cinq essences (cerisier, abricotier du Japon, cyprès, cèdre du Japon, arbre à laque), feuilles, pousses, bambou, hortensias | 75 |
| Déco de Kakuriyo, sans la dimension : pierre de Yomi, jadéite, lycoris, susuki, lanternes végétales, quartz | 36 |
| Outils de construction : eau chaude de l'onsen et son seau, boutons, leviers et plaques invisibles, faux murs traversables | 17 |

Les comptes ci-dessus incluent les objets qui vont avec chaque bloc.

## Ce qu'on retire

| Retiré | Pourquoi |
|---|---|
| Recettes, machines de la déco et ingrédients (laque, écorces, soie, tuiles crues, papier de verre, réservoir d'eau de pluie, élevage de vers à soie) | La déco s'obtient en créatif et en boutique. Les recettes restent dans le code de l'auteur si on les veut un jour. |
| Magie (éléments, talismans, magatama, sanctuaires élémentaires, énigmes) | Hors sujet pour Ukiyo. |
| Cuisine, cultures et 44 plats posables | 115 fichiers de code pour les plats seuls. À reprendre plus tard si les restaurants manquent de décor. |
| Dimension Kakuriyo, son portail, ses minerais et ses villages | Un portail ferait sortir les joueurs de la zone d'extraction. |
| Génération des arbres, du sable ferreux et des hortensias dans le monde | La carte est faite à la main. Les pousses gardées font toujours pousser leur arbre une fois plantées. |
| Créatures, forge du fer, katana, corde d'escalade, sacoche, entonnoirs, établis automatiques, pièces et coffre à monnaie | Gameplay qui toucherait au PvP ou à l'économie. |
| Livre-guide Patchouli | Patchouli n'est pas dans le modpack. |

## Points relevés pendant le tri

1. **Le code de magie touche quelques blocs gardés.** La porte tournante en enduit et les vitres encadrées
   appelaient du code de magie : ces branches sont retirées sans changer l'aspect des blocs.
2. **Les futons sont des lits.** Comme un lit normal, ils fixent le point de réapparition. Le serveur devra de
   toute façon renvoyer au lobby après une mort, lits de base compris : à vérifier au même moment.
3. **Modifications du jeu de base.** On garde celle des barreaux, qui raccorde les shōji entre eux. On retire
   celles du ciel et de la météo de Kakuriyo, l'écran d'alerte de mémoire au lancement et le refroidissement
   des lames jetées à l'eau.
4. **Faux murs traversables.** Ils sont gardés à la demande d'Eliott. En PvP, quelqu'un qui connaît leur
   emplacement peut s'en servir pour fuir ou tendre une embuscade : à placer avec soin.
5. **Taille du code.** Le code retiré est le plus lourd (créatures, plats, machines, magie, dimension). Il
   reste à porter environ un tiers des 49 000 lignes de Java du mod.

## Ce que le retrait change pour les blocs gardés

Le retrait est fait par `portage/retirer_declarations.py` (registre) et `portage/retirer_ressources.py`
(modèles, textures, traductions, butins, tags), puis à la main pour le reste du code.

- **Eau chaude de l'onsen :** elle fume toujours mais ne soigne plus (l'original donnait Régénération II à
  chaque bain). Décision d'Eliott du 3 décembre : l'onsen est un lieu de la zone jouable.
- **Bois :** écorcer une bûche à la hache ne donne plus d'écorce. La bûche d'arbre à laque ne s'entaille plus
  (c'était la récolte de la laque) : c'est une bûche ordinaire.
- **Fruits :** les mandarines poussent toujours sur leurs feuilles, mais ne se cueillent plus. Les feuilles
  d'abricotier et de mandarinier ne lâchent plus de fruits.
- **Feuilles mortes :** elles se posent toujours sur l'herbe normale ; l'herbe de Kakuriyo n'existe plus.
- **Onglets du mode créatif :** trois (principal, enduits, bois) au lieu de cinq. Un seul rouleau suspendu y
  figure, comme dans l'original : les autres s'obtiennent en le faisant tourner une fois posé.
- **JEI et Jade :** le code de compatibilité de l'auteur ne montrait que les recettes des machines et les
  éléments de la magie ; il est retiré. JEI liste quand même tous les blocs, Jade affiche leur nom.
- **Effets sur le jeu retirés :** pas de vitesse de marche modifiée (option de l'original), plus d'annulation
  des dégâts de chute sur les feuilles, plus d'objets du mod dans les coffres de Minecraft ni à la pêche, plus
  de compostage des plantes du mod, plus d'avis de nouvelle version à la connexion.
- **Textes :** les furigana (lecture des kanji dans les noms japonais) et les aides des objets retirés partent.
