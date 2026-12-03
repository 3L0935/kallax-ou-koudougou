# KALLAX ou KOUDOUGOU

Un nom, deux mondes. Dix manches : c'est un produit du catalogue IKEA ou un toponyme africain ?

## Lancer
```
python3 -m http.server 8899 --bind 0.0.0.0
```
Puis http://192.168.1.36:8899 (WireGuard) ou http://100.100.236.39:8899 (Tailscale).

## Données
- `data/deck.json` : 176 entrées, générées par `tools/build_deck.py` à partir de
  - catalogue IKEA US juillet 2025 (30 511 produits, 2 511 noms uniques),
  - GeoNames `cities15000` + `allCountries` filtrés sur l'Afrique.
- `tools/score.py` : classement par similarité orthographique IKEA <-> Afrique, sert à choisir les pièges.
- `tools/build_deck.py` : jointure données réelles + libellés FR, écrit le deck. À relancer après édition des listes.

## Contenu du deck
176 entrées, 3 niveaux de difficulté (1 facile, 2 moyen, 3 piège). Une manche = 10 cartes,
5 IKEA / 5 Afrique, courbe 2-5-3. Meilleur score et série en localStorage.
