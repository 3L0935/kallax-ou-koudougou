# KALLAX ou KOUDOUGOU

**En ligne : https://3l0935.github.io/kallax-ou-koudougou/** (GitHub Pages, repo public)

Un nom s'affiche. C'est un produit du catalogue IKEA ou un toponyme africain ?
Les deux existent pour de vrai, c'est tout le problème.

10 manches, 5 IKEA / 5 Afrique, difficulté croissante. À la révélation : fiche
vérifiée + photo (produit, ville ou carte muette avec pastille).

## Mettre à jour
```
./publish.sh "ce que j'ai changé"        # commit + push, rebuild Pages en ~40 s
REBUILD=1 ./publish.sh "nouveau deck"    # régénère données + images avant de publier
```
Le fichier à toucher pour le contenu : `tools/build_deck.py` (les libellés FR),
puis `python3 tools/build_deck.py`. La difficulté se recalcule toute seule.

## Lancer en local
```
python3 -m http.server 8899 --bind 0.0.0.0
```
- http://192.168.1.36:8899 (WireGuard Freebox)
- http://100.100.236.39:8899 (Tailscale)

## Données
`data/deck.json` : 430 cartes, générées par `tools/build_deck.py`.

- **IKEA** : catalogue IKEA US juillet 2025 (30 511 produits -> 2 511 noms uniques),
  type de produit et prix réels.
- **Afrique** : GeoNames `cities15000` + `allCountries` filtrés sur l'Afrique
  (4 053 villes >= 15 000 hab., 212 832 reliefs, cours d'eau, parcs, régions).
- `tools/select_pool.py` rapproche les deux mondes par trigrammes + SequenceMatcher
  et garde les voisins les plus proches : ce sont les pièges (EKET / Eket, TUNNIS / Tunis,
  BISSA / Bissau, SMARRA / Asmara...).
- La difficulté sort du score de similarité (terciles), jamais d'une appréciation à la main.
- `tools/fetch_images.py` télécharge les vignettes : photo produit IKEA, sinon article
  Wikipédia (fr puis en), sinon photo Commons géolocalisée, sinon carte Carto sans
  libellés avec pastille sur les coordonnées GeoNames. Drapeaux, blasons et cartes sont
  écartés par le nom de fichier puis par le nombre de couleurs.

## Structure
- `index.html` : mono-fichier, aucune dépendance. Écrans accueil / jeu / révélation / score.
- `assets/fonts` : Instrument Serif + Archivo, auto-hébergées.
- `assets/img` : une vignette webp par carte.
- Meilleur score et série en localStorage.

## Régénérer
```
cd tools
python3 select_pool.py     # pools + scores (nécessite les données brutes)
python3 build_deck.py      # data/deck.json
python3 fetch_images.py    # assets/img (reprenable)
```
