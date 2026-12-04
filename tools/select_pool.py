"""Sélection data-driven du pool élargi : noms IKEA et villes africaines,
notés par similarité orthographique croisée (le score devient la difficulté).
Sort un JSON de travail + la liste des libellés anglais à traduire.
"""
import json, re, unicodedata, collections, difflib, os

RAW = os.path.expanduser('~/.hermes/cache/scratch/ikea-africa')

def norm(s):
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^A-Z]', '', s.upper())

def tri(s):
    return {s[i:i+3] for i in range(len(s)-2)} or {s}

ike = json.load(open(os.path.join(RAW, 'ikea_names.json')))
raw = json.load(open(os.path.join(RAW, 'africa_raw.json')))

# --- pools -------------------------------------------------------------
# accents réellement attestés dans les toponymes africains (Å, Ä, Ö, Ø, Æ : jamais)
AFR_CHARS = set()
for c in raw['cities']:
    AFR_CHARS |= {ch for ch in c['name'] if ord(ch) > 127}
ALLOWED = AFR_CHARS | set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ-'")


# morceaux de toponymie suédoise, ou mots suédois courants : ils se lisent
# immédiatement comme du catalogue, pas comme un lieu.
BLOCK = ('BERG HOLM LUND STAD TORP BACKA FORS KVARN HULT HAGA TUNA RYD SKOG SJO '
         'SUND GARD SATER VIK MAXIMERA NUMRERAD INBAKAD MAGASIN KOSINGEN ANTAGEN '
         'TRONES HANSOLLE DALHOLEN MOSSLANDA LANDBANA BUSENKEL').split()


def looks_african(name):
    # aucun accent côté IKEA : un Å, un É ou un Ü cramerait la réponse
    if not name.isascii():
        return False
    up = name.upper()
    return not any(p in up for p in BLOCK)


IKEA = {}
for r in ike:
    n = norm(r['name'])
    if 4 <= len(n) <= 12 and ' ' not in r['name']:
        IKEA.setdefault(n, r)

CITY = {}
for c in raw['cities']:
    n = norm(c['name'])
    if not c['name'].isascii():
        continue                      # symétrie : pas d'accent non plus côté Afrique
    if not (4 <= len(n) <= 13):
        continue
    if n not in CITY or c['pop'] > CITY[n]['pop']:
        CITY[n] = c

FEAT = {}
for f in raw['features']:
    n = norm(f['name'])
    if 4 <= len(n) <= 12 and n not in CITY and n not in FEAT:
        FEAT[n] = f

def index(pool):
    idx = collections.defaultdict(list)
    for n in pool:
        for t in tri(n):
            idx[t].append(n)
    return idx

CITY_IDX, FEAT_IDX, IKEA_IDX = index(CITY), index(FEAT), index(IKEA)

def best(n, idx, top=3):
    cand = collections.Counter()
    for t in tri(n):
        for x in idx.get(t, ()):
            cand[x] += 1
    out = []
    for x, c in cand.items():
        if c < 2 or abs(len(x) - len(n)) > 3:
            continue
        r = 1.0 if x == n else difflib.SequenceMatcher(None, n, x).ratio()
        out.append((r, x))
    out.sort(key=lambda z: -z[0])
    return out[:top]

# --- familles connues (faciles, d=1) -----------------------------------
FAMOUS_IKEA = """BILLY KALLAX PAX MALM POÄNG HEMNES LACK MAMMUT RÅSKOG FJÄLLBO
TROFAST SNIGLAR VITTSJÖ GLADOM BILLY BESTÅ KOMPLEMENT KULLEN NORDLI
SÖDERHAMN EKTORP VIMLE FRIHETEN STRANDMON JÄRVFJÄLLET MARKUS JÄRVFJÄLLET
ALEX MICKE LISABO ODGER TEODORES FANBYN NISSE FJANTIG SKUBB VARIERA
KUGGIS SAMLA DRÖNA GURLI FRAKTA DIMPA SNUDDA""".split()

FAMOUS_AFRICA = """Ouagadougou Timbuktu Zanzibar Kigali Bamako N'Djamena Bobo-Dioulasso
Antananarivo Windhoek Gaborone Maseru Mbabane Bujumbura Lubumbashi Kisangani
Harare Bulawayo Ndola Lilongwe Blantyre Maputo Beira Huambo Kisumu Nakuru
Mombasa Arusha Dodoma Mogadishu Khartoum Djibouti Nouakchott Niamey Lomé
Kampala Juba Gitega Accra Dakar Casablanca Marrakech Kinshasa Luanda Abuja
Abidjan Conakry Freetown Monrovia Banjul Praia Bangui Yaoundé Douala
Libreville Brazzaville Pointe-Noire Cotonou Porto-Novo Malabo Libreville
Asmara Addis Ababa Nairobi Dar es Salaam Lusaka Blantyre Kigali
Kumasi Ibadan Kano Kaduna Onitsha Aba Enugu Sokoto Zaria""".split()

def pick_ikea():
    rows = []
    for n, r in IKEA.items():
        if not looks_african(r['name']):
            continue                       # Å/Ä/Ö trahissent le catalogue suédois
        bc = best(n, CITY_IDX, 1)
        bf = best(n, FEAT_IDX, 1)
        c = bc[0] if bc else (0.0, None)
        f = bf[0] if bf else (0.0, None)
        # on privilégie un voisin qui est une vraie ville (plus crédible à révéler)
        if c[1] and (not f[1] or c[0] >= f[0] - 0.03):
            s, match, kind = c[0], CITY[c[1]], 'ville'
        elif f[1]:
            s, match, kind = f[0], FEAT[f[1]], 'feature'
        else:
            s, match, kind = 0.0, None, ''
        rows.append(dict(name=r['name'], norm=n, type=r['type'], price=r['price'],
                         cat=r['cat'], img=(r['image_urls'] or [None])[0],
                         s=round(s, 3), mname=match['name'] if match else '',
                         mcc=match['cc'] if match else '', mkind=kind,
                         mpop=match['pop'] if match else 0,
                         source_url=r['source_url']))
    rows.sort(key=lambda x: -x['s'])
    return rows

def pick_africa():
    rows = []
    fam = {norm(x): x for x in FAMOUS_AFRICA}
    for n, c in CITY.items():
        b = best(n, IKEA_IDX, 1)
        s = b[0][0] if b else 0
        rows.append(dict(name=c['name'], norm=n, cc=c['cc'], pop=c['pop'],
                         fcode=c['fcode'], admin1=c['admin1'], lat=c['lat'], lon=c['lon'],
                         s=round(s, 3), match=(IKEA[b[0][1]]['name'] if b else ''),
                         fam=bool(fam.get(n))))
    rows.sort(key=lambda x: -x['s'])
    return rows

I, A = pick_ikea(), pick_africa()
json.dump(dict(ikea=I, africa=A), open(os.path.join(RAW, 'pool_full.json'), 'w'), ensure_ascii=False)

TARGET = 360          # même nombre de cartes par camp

SEL_I = [r for r in I if r['s'] >= 0.72][:TARGET]
# les noms célèbres (BILLY, KALLAX, PAX…) sont trop reconnaissables : on ne les
# injecte plus d'office, seuls les candidats data-driven (score >= 0.72) restent.

# Afrique : capitales et villes connues d'abord, puis les meilleurs pièges,
# jusqu'au même total que l'IKEA.
SEL_A, sel_a = [], set()


def add_a(r):
    if r['norm'] not in sel_a:
        SEL_A.append(r)
        sel_a.add(r['norm'])


for name in FAMOUS_AFRICA:
    n = norm(name)
    if n in CITY:
        add_a(next(x for x in A if x['norm'] == n))
# capitales et grosses villes
for r in A:
    if r['fcode'] == 'PPLC' and r['pop'] >= 250000:
        add_a(r)
# complète par similarité décroissante
for r in A:
    if len(SEL_A) >= TARGET:
        break
    if r['s'] >= 0.65:
        add_a(r)
SEL_A = SEL_A[:TARGET]

print("IKEA sélectionnés:", len(SEL_I), "| Afrique sélectionnés:", len(SEL_A))
print("\n-- types IKEA distincts:", len({r['type'] for r in SEL_I}))
for t in sorted({r['type'] for r in SEL_I}):
    print("   ", t)
print("\n-- exemples IKEA pièges")
for r in SEL_I[:25]:
    print(f"   {r['s']:.2f} {r['name']:<12} ~ {r['mname']:<13} {r['mcc']} {r['mkind']:<8} | {r['type'][:40]}")
print("\n-- Afrique pièges")
for r in SEL_A[:25]:
    print(f"   {r['s']:.2f} {r['name']:<14} {r['cc']} {r['pop']:>9} {r['fcode']:<6} ~ {r['match']}")
json.dump(dict(ikea=SEL_I, africa=SEL_A), open(os.path.join(RAW, 'pool_sel.json'), 'w'), ensure_ascii=False)
