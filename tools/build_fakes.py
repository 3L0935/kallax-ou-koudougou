"""Génère data/fakes.json : les noms inventés du mode Ultra.

Les faux noms sont maintenant des mutations d'un seul cran de vrais toponymes
du deck (voyelle, consonne proche, parfois deux retouches). Ils ont donc la
même morphologie, la même longueur et le même accent qu'un lieu réel : c'est
exactement ce qui rend le mode Ultra retors.

Garde-fous :
- aucun accent ni espace (le nom s'affiche en capitales, comme le deck) ;
- rejeté s'il existe dans GeoNames, monde entier, toutes classes de features
  et tous les noms alternatifs ;
- rejeté s'il est identique à un nom du deck ou à un produit IKEA ;
- génération déterministe (graine fixe), sortie stable.

Sources : data/deck.json, ~/.hermes/cache/scratch/ikea-africa/{cities15000.txt,
allCountries.zip, ikea_names.json}
Sortie : ../data/fakes.json (tableau de noms en majuscules ASCII).
"""
import json, os, random, re, unicodedata, zipfile

RAW = os.path.expanduser('~/.hermes/cache/scratch/ikea-africa')
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'data', 'fakes.json')
COUNT = 500
SEED = 20261204

VOWELS = 'AEIOU'
# lieux trop célèbres : ni graines ni voisins d'un faux (CERTHAGE à côté de
# Carthage se grille tout seul)
FAMOUS_EXTRA = '''CARTHAGE POMPEII BABYLON TROY SPARTA ATHENS ROME MEMPHIS THEBES
  OLYMPIA DELPHI NAZARETH BETHLEHEM JERICHO JERUSALEM DAMASCUS ALEPPO MOSUL
  NINEVEH PETRA PALMYRA HATTUSA TIKAL MACHU CHICHEN TEOTIHUACAN STONEHENGE
  ATLANTIS CAPITOL'''.split()
BAD_FAKES = {'CERTHAGE', 'ATLANTAS', 'ATLENTIS', 'CAPITOLU', 'LOPORT', 'DAPONT'}
SIBLINGS = {
    'B': 'PVF', 'P': 'BVF', 'V': 'BFW', 'F': 'BPV',
    'D': 'TSZ', 'T': 'DSZ', 'S': 'DTZC', 'Z': 'SDX',
    'K': 'GCQ', 'G': 'KCQ', 'C': 'KGQS', 'Q': 'KGC',
    'L': 'R', 'R': 'L', 'M': 'N', 'N': 'M',
    'J': 'XY', 'X': 'JKS', 'H': 'WY', 'W': 'HVY', 'Y': 'HWI',
}


def norm(s):
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^A-Z]', '', s.upper())


def plausible(n):
    if not (5 <= len(n) <= 13):
        return False
    if not re.fullmatch(r'[A-Z]+', n):
        return False
    if re.search(r'(.)\1\1', n):
        return False
    if re.search(r'(.{2})\1', n):                    # KAKATU, TUTU : trop bébé
        return False
    if re.search(r'[AEIOU]{4}', n):
        return False
    if len(re.findall(r'[AEIOU]', n)) < 2:
        return False
    return True


def mutate(n, rnd):
    """Une ou deux retouches, jamais au tout premier caractère."""
    out = list(n)
    pos = [i for i in range(1, len(out)) if out[i] in VOWELS]
    cons = [i for i in range(1, len(out)) if out[i] not in VOWELS and out[i] in SIBLINGS]
    picks = []
    if pos:
        i = rnd.choice(pos)
        v = rnd.choice([x for x in VOWELS if x != out[i]])
        m = out[:]
        m[i] = v
        picks.append(''.join(m))
    if cons:
        i = rnd.choice(cons)
        c = rnd.choice(SIBLINGS[out[i]])
        m = out[:]
        m[i] = c
        picks.append(''.join(m))
    if pos and cons and rnd.random() < 0.35:
        i, j = rnd.choice(pos), rnd.choice(cons)
        m = out[:]
        m[i] = rnd.choice([x for x in VOWELS if x != m[i]])
        m[j] = rnd.choice(SIBLINGS[m[j]])
        picks.append(''.join(m))
    return picks


def close_to(name, pool):
    """Vrai si name est à une seule retouche d'un nom du pool (confusion)."""
    for d in pool:
        if abs(len(name) - len(d)) > 1:
            continue
        if len(name) == len(d):
            if sum(1 for i in range(len(name)) if name[i] != d[i]) <= 1:
                return True
        else:
            short, long_ = (name, d) if len(name) < len(d) else (d, name)
            i = j = 0
            skipped = False
            while i < len(short) and j < len(long_):
                if short[i] == long_[j]:
                    i += 1; j += 1
                elif skipped:
                    return False
                else:
                    skipped = True; j += 1
            return True
    return False


def main():
    deck = json.load(open(os.path.join(HERE, '..', 'data', 'deck.json')))
    ikea_rows = json.load(open(os.path.join(RAW, 'ikea_names.json')))
    ikea = {norm(r['name']) for r in ikea_rows}
    deck_norms = {norm(x['n']) for x in deck}

    # les noms célèbres ne servent pas de graines : un faux KUNSHASA à côté de
    # Kinshasa se grille tout seul.
    famous = set()
    with open(os.path.join(RAW, 'cities15000.txt'), encoding='utf-8') as f:
        for line in f:
            c = line.rstrip('\n').split('\t')
            if len(c) > 14 and c[1].isascii() and (c[7] == 'PPLC' or int(c[14] or 0) >= 100000):
                famous.add(norm(c[1]))
    seeds = sorted({norm(x['n']) for x in deck
                    if x['a'] == 'africa' and re.fullmatch(r'[A-Z]{5,13}', norm(x['n']))
                    and norm(x['n']) not in famous})
    famous = sorted(n for n in famous if n)
    famous = list(set(famous) | {norm(x) for x in FAMOUS_EXTRA})

    rnd = random.Random(SEED)
    rnd.shuffle(seeds)
    seen, cands, per_seed = set(), [], {}
    for _ in range(6):
        for s in seeds:
            if len(cands) >= 8000:
                break
            if per_seed.get(s, 0) >= 2:
                continue
            for m in mutate(s, rnd):
                if m in seen or not plausible(m):
                    continue
                if m in deck_norms or m in ikea:
                    continue
                if close_to(m, famous):
                    continue
                seen.add(m)
                cands.append(m)
                per_seed[s] = per_seed.get(s, 0) + 1
                break
        if len(cands) >= 8000:
            break
    print('candidats :', len(cands))

    alive = set(cands)

    def scan(name, extra=''):
        n = norm(name)
        if n in alive:
            alive.discard(n)
        for alt in extra.split(','):
            a = norm(alt)
            if a in alive:
                alive.discard(a)

    with open(os.path.join(RAW, 'cities15000.txt'), encoding='utf-8') as f:
        for line in f:
            c = line.split('\t')
            if len(c) > 3:
                scan(c[1], c[3])
    with open(os.path.join(RAW, 'cities5000.txt'), encoding='utf-8') as f:
        for line in f:
            c = line.split('\t')
            if len(c) > 3:
                scan(c[1], c[3])
    print('après villes :', len(alive))

    zf = zipfile.ZipFile(os.path.join(RAW, 'allCountries.zip'))
    with zf.open('allCountries.txt') as f:
        for k, raw in enumerate(f):
            c = raw.decode('utf-8').split('\t')
            if len(c) > 3:
                scan(c[1], c[3])
            if k and k % 2000000 == 0:
                print('  ', k, 'features ·', len(alive), 'restants', flush=True)
    print('après allCountries :', len(alive))

    pool = sorted(alive)
    pool = [n for n in pool if n not in BAD_FAKES]
    rnd.shuffle(pool)
    fakes = pool[:COUNT]
    json.dump(fakes, open(OUT, 'w'), ensure_ascii=False, indent=0)
    print('écrit', OUT, ':', len(fakes), 'noms')
    print(' '.join(fakes[:40]))


if __name__ == '__main__':
    main()
