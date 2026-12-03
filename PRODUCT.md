# PRODUCT

**Nom** : KALLAX ou KOUDOUGOU
**Type** : jeu web de devinette binaire, 10 manches, mobile-first.
**Format** : un nom s'affiche, deux boutons, on devine si c'est un produit du catalogue IKEA ou un toponyme africain réel. Révélation immédiate avec la fiche (type de meuble + prix, ou pays + population).

## Qui / où / quand
Elo, sur son téléphone, le soir, souvent une main, dans les transports ou au lit. Une manche doit se jouer en moins de 5 secondes de décision. Tout doit tenir dans un pouce : deux boutons pleine largeur en bas, nom au centre.

## Vérité produit
- Les noms sont **réels** : catalogue IKEA US (juillet 2025, 30 511 produits, 2 511 noms uniques) et GeoNames (villes africaines ≥ 15 000 hab. + reliefs/régions).
- La sélection est data-driven : noms IKEA dont le plus proche voisin africain est à forte similarité orthographique, et villes africaines proches d'un nom IKEA. Les pièges (EKET ≈ Eket au Nigeria, TUNNIS ≈ Tunis, BISSA ≈ Bissau) sont le cœur du jeu.
- Après chaque réponse, la fiche révélée est une information vraie, pas une vanne : c'est ce qui fait la blague.
- Images : photo produit IKEA, sinon photo Wikipédia vérifiée par proximité géographique (25 km), sinon photo Commons géolocalisée, sinon vue satellite muette avec pastille. Aucun blason, drapeau ni carte légendée (pas de script local à l'écran).
- Statut de la réponse : pastille pleine verte « Juste » / rouge « Raté » en haut de la révélation, plus la barre de progression colorée. On ne peut pas se tromper sur ce qu'on vient de faire.

## Modes
- Rapide : 10 manches, 5 IKEA / 5 Afrique en alternance stricte, 2 faciles puis moyennes et pièges mélangés.
- Infini : une seule erreur arrête la série ; le tirage devient plus piégeux à mesure que la série monte, record gardé en localStorage.
- Reveal : le camp gagnant inonde l'écran, la fiche monte.
- Résultat : score, meilleure série, récap manche par manche, rejouer.

## Hors périmètre (POC)
Pas de compte, pas de classement en ligne, pas de partage. 100 % statique, hébergé sur GitHub Pages.

Assumptions (brief du 3/12/2026) : titre choisi par moi, règles déduites du format « LinkedIn ou Interpol ». Le pool est passé à 430 entrées, difficulté calculée par terciles de similarité.
