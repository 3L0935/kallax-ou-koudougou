"""Build the game deck from real IKEA + GeoNames data.

Every fact shown in the game comes from ikea_names.json (IKEA US catalogue,
July 2025) or africa_raw.json (GeoNames cities15000 + allCountries).
Nothing is invented here: only the French labels are hand-written.
"""
import json, re, unicodedata, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')
RAW = os.path.expanduser('~/.hermes/cache/scratch/ikea-africa')

CC_FR = {
 'DZ': 'Algérie', 'AO': 'Angola', 'BJ': 'Bénin', 'BW': 'Botswana', 'BF': 'Burkina Faso',
 'BI': 'Burundi', 'CM': 'Cameroun', 'CF': 'République centrafricaine', 'TD': 'Tchad',
 'KM': 'Comores', 'CG': 'Congo', 'CD': 'RD Congo', 'CI': "Côte d'Ivoire", 'DJ': 'Djibouti',
 'EG': 'Égypte', 'GQ': 'Guinée équatoriale', 'ER': 'Érythrée', 'SZ': 'Eswatini',
 'ET': 'Éthiopie', 'GA': 'Gabon', 'GM': 'Gambie', 'GH': 'Ghana', 'GN': 'Guinée',
 'GW': 'Guinée-Bissau', 'KE': 'Kenya', 'LS': 'Lesotho', 'LR': 'Liberia', 'LY': 'Libye',
 'MG': 'Madagascar', 'MW': 'Malawi', 'ML': 'Mali', 'MR': 'Mauritanie', 'MU': 'Maurice',
 'MA': 'Maroc', 'MZ': 'Mozambique', 'NA': 'Namibie', 'NE': 'Niger', 'NG': 'Nigeria',
 'RW': 'Rwanda', 'ST': 'Sao Tomé-et-Principe', 'SN': 'Sénégal', 'SC': 'Seychelles',
 'SL': 'Sierra Leone', 'SO': 'Somalie', 'ZA': 'Afrique du Sud', 'SS': 'Soudan du Sud',
 'SD': 'Soudan', 'TZ': 'Tanzanie', 'TG': 'Togo', 'TN': 'Tunisie', 'UG': 'Ouganda',
 'ZM': 'Zambie', 'ZW': 'Zimbabwe', 'EH': 'Sahara occidental', 'YT': 'Mayotte',
 'RE': 'La Réunion', 'SH': 'Sainte-Hélène',
}

def norm(s):
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^A-Z]', '', s.upper())

ike = {r['name']: r for r in json.load(open(os.path.join(RAW, 'ikea_names.json')))}
raw = json.load(open(os.path.join(RAW, 'africa_raw.json')))

cities = {}
for c in raw['cities']:
    n = norm(c['name'])
    if n not in cities or c['pop'] > cities[n]['pop']:
        cities[n] = c

admin1 = {}
with open(os.path.join(RAW, 'admin1.txt'), encoding='utf-8') as f:
    for line in f:
        p = line.rstrip('\n').split('\t')
        if len(p) > 1:
            admin1[p[0]] = p[1]

# ---------------------------------------------------------------- IKEA side
# (name, type français, difficulté 1..3)  3 = piège, 2 = moyen, 1 = facile
IKEA = [
    # pièges : noms qui ont un cousin africain quasi identique
    ('EKET', "Rangement mural", 3),
    ('TUNNIS', "Horloge murale", 3),
    ('BISSA', "Meuble à chaussures", 3),
    ('SMARRA', "Boîte avec couvercle", 3),
    ('MALINDA', "Galette de chaise", 3),
    ('MATA', "Service de table 4 pièces", 3),
    ('TIBAST', "Rideaux occultants", 3),
    ('MEHAMN', "Portes coulissantes", 3),
    ('KABBARP', "Pied de meuble", 3),
    ('INDIRA', "Plaid de lit", 3),
    ('DRAGAN', "Porte-brosse à dents", 3),
    ('GONATT', "Lit bébé avec tiroir", 3),
    ('KARAFF', "Carafe", 3),
    ('MORABO', "Canapé avec méridienne", 3),
    ('BLANDA', "Saladier", 3),
    ('MANDAL', "Tête de lit", 3),
    ('BINGSTA', "Fauteuil haut dossier", 3),
    ('LIDÅS', "Chaise", 3),
    ('KLÖSAN', "Galette de chaise extérieure", 3),
    ('DIREKT', "Set de 3 ustensiles", 3),
    ('TOMAT', "Spray nettoyant", 3),
    ('PÅTÅR', "Café moulu", 3),
    ('ÄTBART', "Ménagère 20 pièces", 3),
    ('BEFÄSTA', "Lanterne", 3),
    ('KABOMBA', "Applique LED avec miroir", 3),
    ('SINDAL', "Tapis de porte", 3),
    ('VRENA', "Plan de travail", 3),
    ('SMÅTUNGA', "Porte-essuie-tout", 3),
    ('MÅLERÅS', "Étagère à cadres", 3),
    ('SKÄRIG', "Horloge murale", 3),
    ('TAGELSÄV', "Protège-matelas", 3),
    ('SONGESAND', "Armoire", 3),
    ('BUSUNGE', "Lit évolutif", 3),
    ('HÖLASS', "Poubelle avec couvercle", 3),
    ('FÄRSKHET', "Réfrigérateur combiné", 3),
    ('BROBOCK', "Chaise avec coussin", 3),
    ('SANDTORG', "Miroir", 3),
    # moyens
    ('VUKU', "Armoire miniature", 2),
    ('TOBIAS', "Chaise transparente", 2),
    ('KURA', "Lit réversible enfant", 2),
    ('LEKA', "Tapis d'éveil", 2),
    ('FADO', "Lampe de table", 2),
    ('KOLON', "Protège-parquet", 2),
    ('CAPITA', "Pied inox", 2),
    ('LOTE', "Commode 3 tiroirs", 2),
    ('LÖVA', "Ciel de lit", 2),
    ('LENDA', "Rideaux avec attaches", 2),
    ('BÖJA', "Lampe de table bambou", 2),
    ('AINA', "Housse de coussin", 2),
    ('AGEN', "Chaise avec coussin", 2),
    ('DÄNKA', "Planche à repasser", 2),
    ('KRAMA', "Gant de toilette", 2),
    ('SOARÉ', "Set de table", 2),
    ('MELODI', "Suspension", 2),
    ('MÅLA', "Feutre tableau blanc", 2),
    ('LANGUR', "Coque de chaise enfant", 2),
    ('HÄNGA', "Porte-manteau enfant", 2),
    ('URBAN', "Chaise junior", 2),
    ('TURBO', "Portant à vêtements", 2),
    # faciles
    ('BILLY', "Bibliothèque", 1),
    ('KALLAX', "Étagère à cases", 1),
    ('MALM', "Lit avec sommier", 1),
    ('POÄNG', "Fauteuil à bascule", 1),
    ('HEMNES', "Commode", 1),
    ('RÅSKOG', "Chariot de rangement", 1),
    ('LACK', "Table basse", 1),
    ('PAX', "Armoire penderie", 1),
    ('GODIS', "Assortiment de bonbons", 1),
    ('MAMMUT', "Chaise enfant", 1),
]

# ---------------------------------------------------------------- Africa side
# (nom tel que dans GeoNames, difficulté, note courte ou None)
AFRICA = [
    # pièges : sonnent catalogue suédois
    ('Eket', 3, None), ('Tunis', 3, 'capitale de la Tunisie'), ('Bissau', 3, 'capitale de la Guinée-Bissau'),
    ('Asmara', 3, "capitale de l'Érythrée"), ('Smara', 3, None), ('Verena', 3, None),
    ('Sinda', 3, None), ('Toma', 3, None), ('Matam', 3, None), ('Atar', 3, None),
    ('Alindao', 3, None), ('Mazeras', 3, None), ('Matuga', 3, None),
    ('Malindi', 3, 'station balnéaire kényane'), ('Alasia', 3, None), ('Bassar', 3, None),
    ('Belfast', 3, 'oui, il y a un Belfast en Afrique du Sud'), ('Mpanda', 3, None),
    ('Binga', 3, None), ('Moanda', 3, None), ('Gonaté', 3, None), ('Tibati', 3, None),
    ('Obock', 3, None), ('Hennaya', 3, None), ('Adrar', 3, None), ('Barentu', 3, None),
    ('Kindia', 3, None), ('Méhana', 3, None), ('Kabba', 3, None), ('Muhanga', 3, None),
    ('Shangi', 3, None), ('Atbara', 3, 'ville ferroviaire du Soudan'), ('Dagana', 3, None),
    ('Kilosa', 3, None), ('Lindi', 3, None), ('Ibanda', 3, None), ('Matala', 3, None),
    ('Manga', 3, None), ('Kérou', 3, None), ('Dogbo', 3, None), ('Kabo', 3, None),
    ('Abba', 3, None), ('Mora', 3, None), ('Blida', 3, 'ville de la Mitidja, Algérie'),
    ('Farshūţ', 3, None), ('Pita', 3, None), ('Malabo', 3, "capitale de la Guinée équatoriale"),
    ('Malaba', 3, 'poste-frontière Ouganda/Kenya'), ('Hola', 3, None), ('Potiskum', 3, None),
    ('Kari', 3, None), ('Bushenge', 3, None), ('Mangalmé', 3, None), ('Kara', 3, None),
    ('Tanga', 3, 'port du nord de la Tanzanie'), ('Songea', 3, None), ('Takelsa', 3, None),
    ('Déressia', 3, None), ('Missira', 3, None), ('Matadi', 3, 'port du fleuve Congo'),
    ('Kumba', 3, None), ('Luena', 3, None),
    # moyennes
    ('Kigali', 2, 'capitale du Rwanda'), ('Windhoek', 2, 'capitale de la Namibie'),
    ('Gaborone', 2, 'capitale du Botswana'), ('Maseru', 2, 'capitale du Lesotho'),
    ('Mbabane', 2, 'capitale de l’Eswatini'), ('Bujumbura', 2, 'ex-capitale du Burundi'),
    ('Lubumbashi', 2, 'capitale du cuivre, RD Congo'), ('Kisangani', 2, None),
    ('Ndola', 2, None), ('Lilongwe', 2, 'capitale du Malawi'), ('Blantyre', 2, None),
    ('Beira', 2, None), ('Huambo', 2, None), ('Kisumu', 2, None), ('Nakuru', 2, None),
    ('Arusha', 2, 'porte du Kilimandjaro'), ('Dodoma', 2, 'capitale administrative tanzanienne'),
    ('Djibouti', 2, None), ('Nouakchott', 2, 'capitale de la Mauritanie'),
    ('Niamey', 2, 'capitale du Niger'), ('Lomé', 2, 'capitale du Togo'),
    ('Bamako', 2, 'capitale du Mali'), ('Kampala', 2, "capitale de l'Ouganda"),
    ('Juba', 2, 'capitale du Soudan du Sud'), ('Gitega', 2, 'capitale politique du Burundi'),
    # faciles
    ('Ouagadougou', 1, 'capitale du Burkina Faso'), ('Timbuktu', 1, 'la mythique Tombouctou'),
    ('Zanzibar', 1, 'archipel tanzanien'), ('N’Djamena', 1, 'capitale du Tchad'),
    ('Bobo-Dioulasso', 1, None), ('Antananarivo', 1, 'capitale de Madagascar'),
    ('Mogadishu', 1, 'capitale de la Somalie'), ('Khartoum', 1, 'capitale du Soudan'),
    ('Maputo', 1, 'capitale du Mozambique'), ('Harare', 1, 'capitale du Zimbabwe'),
    ('Bulawayo', 1, None), ('Mombasa', 1, 'port kényan'), ('Abuja', 1, 'capitale du Nigeria'),
    ('Accra', 1, 'capitale du Ghana'), ('Dakar', 1, 'capitale du Sénégal'),
    ('Marrakesh', 1, None), ('Casablanca', 1, None), ('Addis Ababa', 1, "capitale de l'Éthiopie"),
    ('Kinshasa', 1, 'capitale de la RD Congo'), ('Luanda', 1, 'capitale de l’Angola'),
]

def fmt_pop(p):
    return f"{p:,}".replace(',', '\u202f')

deck = []
missing = []
for name, tfr, d in IKEA:
    r = ike.get(name)
    if not r:
        missing.append(('ikea', name)); continue
    price = float(r['price']) if r['price'] else None
    deck.append({
        'n': name, 'a': 'ikea', 't': tfr,
        'x': (f"{price:g} $ · catalogue IKEA US 2025" if price else "catalogue IKEA US 2025"),
        'd': d, 'cat': (r['cat'][-2] if isinstance(r['cat'], list) and len(r['cat']) > 1 else ''),
    })

for name, d, note in AFRICA:
    c = cities.get(norm(name))
    if not c:
        missing.append(('africa', name)); continue
    region = admin1.get(f"{c['cc']}.{c['admin1']}", '')
    region = re.sub(r' (Region|Province|State|District|Prefecture|County|Oblast|Governorate|Wilaya)$', '', region)
    x = f"{fmt_pop(c['pop'])} hab."
    if region and norm(region) != norm(name) and not norm(region).startswith(norm(name)):
        x += f" · {region}"
    deck.append({'n': c['name'], 'a': 'africa', 't': CC_FR.get(c['cc'], c['cc']),
                 'x': x, 'note': note, 'd': d})

os.makedirs(DATA, exist_ok=True)
json.dump(deck, open(os.path.join(DATA, 'deck.json'), 'w'), ensure_ascii=False, indent=0)
counts = {}
for it in deck:
    counts[(it['a'], it['d'])] = counts.get((it['a'], it['d']), 0) + 1
print("deck:", len(deck), "items")
for k in sorted(counts):
    print(" ", k, counts[k])
if missing:
    print("!! MISSING:", missing)
for it in deck[:3] + deck[len(IKEA):len(IKEA)+3]:
    print(it)
