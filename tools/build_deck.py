"""Construit le deck final (data-driven) depuis pool_sel.json.

- difficulté = similarité orthographique avec le camp opposé (pièges à 0.88+)
- les faits affichés viennent des données brutes (IKEA US 2025, GeoNames)
- seuls les libellés français sont écrits ici, à la main
"""
import json, os, re, unicodedata
from collections import Counter

RAW = os.path.expanduser('~/.hermes/cache/scratch/ikea-africa')
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')
sel = json.load(open(os.path.join(RAW, 'pool_sel.json')))

def norm(s):
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^A-Z]', '', s.upper())


admin1 = {}
with open(os.path.join(RAW, 'admin1.txt'), encoding='utf-8') as f:
    for line in f:
        cols = line.rstrip('\n').split('\t')
        if len(cols) > 1:
            admin1[cols[0]] = cols[1]

CC_FR = {
 'DZ': 'Algérie', 'AO': 'Angola', 'BJ': 'Bénin', 'BW': 'Botswana', 'BF': 'Burkina Faso',
 'BI': 'Burundi', 'CM': 'Cameroun', 'CF': 'République centrafricaine', 'TD': 'Tchad',
 'KM': 'Comores', 'CV': 'Cap-Vert', 'CG': 'Congo', 'CD': 'RD Congo', 'CI': "Côte d'Ivoire",
 'DJ': 'Djibouti', 'EG': 'Égypte', 'GQ': 'Guinée équatoriale', 'ER': 'Érythrée', 'SZ': 'Eswatini',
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
CC_EN = {
 'DZ': 'Algeria', 'AO': 'Angola', 'BJ': 'Benin', 'BW': 'Botswana', 'BF': 'Burkina Faso',
 'BI': 'Burundi', 'CM': 'Cameroon', 'CF': 'Central African Republic', 'TD': 'Chad',
 'KM': 'Comoros', 'CV': 'Cape Verde', 'CG': 'Congo', 'CD': 'DR Congo', 'CI': 'Ivory Coast', 'DJ': 'Djibouti',
 'EG': 'Egypt', 'GQ': 'Equatorial Guinea', 'ER': 'Eritrea', 'SZ': 'Eswatini',
 'ET': 'Ethiopia', 'GA': 'Gabon', 'GM': 'Gambia', 'GH': 'Ghana', 'GN': 'Guinea',
 'GW': 'Guinea-Bissau', 'KE': 'Kenya', 'LS': 'Lesotho', 'LR': 'Liberia', 'LY': 'Libya',
 'MG': 'Madagascar', 'MW': 'Malawi', 'ML': 'Mali', 'MR': 'Mauritania', 'MU': 'Mauritius',
 'MA': 'Morocco', 'MZ': 'Mozambique', 'NA': 'Namibia', 'NE': 'Niger', 'NG': 'Nigeria',
 'RW': 'Rwanda', 'ST': 'Sao Tome and Principe', 'SN': 'Senegal', 'SC': 'Seychelles',
 'SL': 'Sierra Leone', 'SO': 'Somalia', 'ZA': 'South Africa', 'SS': 'South Sudan',
 'SD': 'Sudan', 'TZ': 'Tanzania', 'TG': 'Togo', 'TN': 'Tunisia', 'UG': 'Uganda',
 'ZM': 'Zambia', 'ZW': 'Zimbabwe', 'EH': 'Western Sahara', 'YT': 'Mayotte',
 'RE': 'Reunion', 'SH': 'Saint Helena',
}
FEM = {'Algérie', 'Tunisie', 'Mauritanie', 'Guinée', 'Guinée-Bissau', 'Guinée équatoriale',
       'Tanzanie', 'Zambie', 'Namibie', 'Érythrée', 'Éthiopie', 'Somalie', 'Libye', 'Gambie',
       'Sierra Leone', 'Afrique du Sud', 'RD Congo', "Côte d'Ivoire", 'Maurice',
       'République centrafricaine', 'Sao Tomé-et-Principe', 'Sainte-Hélène', 'La Réunion'}

TYPE_FR = {
 '2-piece knife set': "Set de 2 couteaux", '20-piece flatware set': "Ménagère 20 pièces",
 '3-drawer chest': "Commode 3 tiroirs", '3-piece bathroom set': "Set de salle de bain 3 pièces",
 '3-piece flatware set': "Ménagère 3 pièces", '4-piece dinnerware set': "Service de table 4 pièces",
 '4-piece kitchen utensil set': "Set de 4 ustensiles", '6-drawer dresser': "Commode 6 tiroirs",
 'activity table with storage': "Table d'activités avec rangement", 'alarm clock': "Réveil",
 'armchair': "Fauteuil", 'baby gym': "Tapis d'éveil", 'basket': "Panier",
 'bed canopy': "Ciel de lit", 'bedspread': "Plaid de lit", 'block-out curtain': "Rideau occultant",
 'box': "Boîte", 'box with lid': "Boîte avec couvercle", 'built-in dishwasher': "Lave-vaisselle encastrable",
 'bulb g4 100 lumen': "Ampoule G4 100 lumens", 'cable management': "Gestion de câbles",
 'ceiling light with 5 spotlights': "Plafonnier 5 spots", 'ceiling track': "Rail de plafond",
 'chair': "Chaise", 'chair pad': "Galette de chaise", 'chair with armrests': "Chaise avec accoudoirs",
 'chair with cushion': "Chaise avec coussin", "children's coat-hanger": "Porte-manteau enfant",
 "children's table": "Table enfant", 'clothes rack': "Portant à vêtements",
 'coffee table': "Table basse", 'conference chair': "Chaise de conférence",
 'connection cord': "Cordon de connexion", 'countertop': "Plan de travail",
 'cover for changing pad': "Housse de matelas à langer", 'crib': "Lit bébé",
 'cross-brace': "Entretoise", 'curtains with tie-backs': "Rideaux avec attaches",
 'cushion': "Coussin", 'cushion cover': "Housse de coussin", 'desk and chair': "Bureau et chaise",
 'desk sit/stand': "Bureau assis-debout", 'desk with pull-out storage unit': "Bureau avec caisson",
 'door mat': "Tapis de porte", 'drawer unit on casters': "Caisson à roulettes",
 'edging strip': "Bordure de massif", 'ext bed frame with slatted bed base': "Sommier extensible à lattes",
 'extendable table': "Table extensible", 'floor protector': "Protège-parquet",
 'fruit smoothie': "Smoothie aux fruits", 'glass': "Verre", 'grill pan': "Poêle grill",
 'hanging dryer with 16 clothes clips': "Séchoir suspendu 16 pinces",
 'hat and coat stand': "Porte-chapeaux et manteaux", 'headboard': "Tête de lit",
 'high chair with tray': "Chaise haute avec plateau", 'hook': "Crochet",
 'ironing board': "Planche à repasser", 'junior chair': "Chaise junior",
 'knife sharpener': "Aiguiseur", 'knob': "Bouton de meuble", 'laundry bag': "Sac à linge",
 'lazy susan': "Plateau tournant", 'leg': "Pied de meuble", 'leg with caster': "Pied à roulette",
 'lid': "Couvercle", 'lid for box': "Couvercle de boîte", 'loft bed frame': "Lit mezzanine",
 'loveseat': "Canapé 2 places", 'marinated herring w mustard sauce': "Hareng mariné sauce moutarde",
 'memo board with pins': "Tableau mémo avec punaises", 'mild mustard': "Moutarde douce",
 'mirror': "Miroir", 'mirror cabinet with doors': "Armoire de toilette avec portes",
 'mug': "Mug", 'net': "Filet", 'office chair': "Chaise de bureau",
 'office chair with armrests': "Chaise de bureau avec accoudoirs",
 'organizer with 5 compartments': "Organisateur 5 compartiments", 'oven mitt': "Manique",
 'papertowel holder': "Porte-essuie-tout", 'pendant lamp': "Suspension",
 'picture ledge': "Étagère à cadres", 'place mat': "Set de table", 'plant pot': "Cache-pot",
 'potted plant': "Plante en pot", 'privacy screen': "Paravent",
 'rechargeable battery': "Batterie rechargeable", 'reversible bed': "Lit réversible",
 'rocking chair': "Fauteuil à bascule", 'rocking moose': "Élan à bascule", 'rug': "Tapis",
 'salt & pepper shaker': "Salière et poivrière", 'scented tealight': "Bougie chauffe-plat parfumée",
 'scissors': "Ciseaux", 'seat shell for junior chair': "Coque de chaise junior",
 'serving bowl': "Saladier", 'sheer curtains': "Rideaux voilages", 'shelf': "Étagère",
 'shoe cabinet with 3 compartments': "Meuble à chaussures 3 cases", 'shovel': "Pelle",
 'side table': "Table d'appoint", 'sifter/funnel set of 3': "Set de 3 passoires et entonnoirs",
 'sleeper sofa': "Canapé-lit", 'snaps glass': "Verre à schnaps", 'soap dispenser': "Distributeur de savon",
 'sofa': "Canapé", 'sofa cover': "Housse de canapé", 'soft toy': "Peluche",
 'spray bottle': "Spray nettoyant", 'stackable bed with 2 mattresses': "Lit empilable et 2 matelas",
 'storage bag': "Sac de rangement", 'storage bag for cart': "Sac de rangement pour chariot",
 'storage bench': "Banc de rangement", 'storage box with lid': "Boîte de rangement avec couvercle",
 'storage case': "Boîte de rangement", 'storage combination': "Combiné de rangement",
 'storage combination with filing': "Combiné de rangement avec dossiers",
 'storage pocket for bed': "Poche de rangement pour lit", 'storage unit': "Meuble de rangement",
 'string light w/16lights': "Guirlande lumineuse 16 points", 'swivel chair': "Fauteuil pivotant",
 'table': "Table", 'table and 2 chairs': "Table et 2 chaises", 'table lamp': "Lampe de table",
 'tabletop': "Plateau de table", 'teaspoon': "Cuillère à café", 'toilet seat': "Abattant de WC",
 'towel rack with suction cup': "Porte-serviette à ventouse", 'trash can': "Poubelle",
 'tray': "Plateau", 'tray table': "Table plateau", 'tumbler': "Verre", 'umbrella': "Parasol",
 'umbrella canopy': "Toile de parasol", 'under cabinet extractor hood': "Hotte aspirante",
 'underbed storage box': "Boîte de rangement sous lit",
 'underbed storage box for high bed': "Boîte de rangement sous lit surélevé",
 'underframe for table top': "Piètement de table", 'utensil holder tray': "Bac à couverts",
 'utensil tray': "Bac à couverts", 'utility cart': "Chariot de rangement",
 'vacuum flask': "Bouteille isotherme", 'valet hanger': "Porte-vêtements de valet",
 'vase': "Vase", 'vase/candle holder': "Vase et bougeoir", 'vegetable knife': "Couteau à légumes",
 'wall bracket': "Équerre murale", 'wall clock': "Horloge murale", 'wall lamp': "Applique murale",
 'wall lamp with mirror': "Applique avec miroir", 'wall open cabinet': "Étagère murale ouverte",
 'wall shelf': "Étagère murale", 'wall shelf combination': "Combiné d'étagères murales",
 'wall storage': "Rangement mural", 'wall-mounted cabinet combination': "Combiné de meubles muraux",
 'wall-mounted storage combination': "Combiné de rangement mural", 'wardrobe': "Armoire",
 'wardrobe with 3 doors': "Armoire 3 portes", 'washcloth': "Gant de toilette",
 'water leak sensor': "Détecteur de fuite d'eau",
 'whiteboard pen with holder/eraser': "Feutre tableau blanc avec support",
 'wing chair': "Fauteuil à oreilles", 'wire basket': "Panier métallique",
 'work lamp with wireless charging': "Lampe de travail à charge sans fil",
 '3-piece kitchen utensil set': "Set de 3 ustensiles de cuisine", '52-bottle wine cooler': "Cave à vin 52 bouteilles",
 '6-drawer chest': "Commode 6 tiroirs", 'almond cake chocolate and crunch': "Gâteau amande et chocolat",
 'bathtub mat': "Tapis de bain", 'bench': "Banc", "child's desk chair": "Chaise de bureau enfant",
 'colander': "Passoire", 'cutting board': "Planche à découper", 'dish brush': "Écouvillon",
 'drying rack': "Étendoir", 'growing media': "Substrat de culture",
 'holder for mobile phone/tablet': "Support téléphone et tablette", 'milk chocolate bar': "Tablette de chocolat au lait",
 'organizer': "Organisateur", 'pair of sliding doors': "Paire de portes coulissantes",
 'pie plate': "Moule à tarte", 'pitcher with lid': "Pichet avec couvercle",
 'pull-out interior fittings': "Aménagement intérieur coulissant", 'rolling pin': "Rouleau à pâtisserie",
 'rug flatwoven': "Tapis tissé plat", 'semi-hard cheese': "Fromage à pâte semi-dure",
 'sheet set': "Parure de draps", 'shelving unit with clothes rail': "Étagère avec tringle",
 'shoe/storage cabinet': "Meuble chaussures et rangement", 'sofa with chaise': "Canapé avec méridienne",
 'tealight holder': "Bougeoir", 'toilet brush': "Brosse WC", 'ventilation grill': "Grille de ventilation",
 'vertical hook rack': "Porte-crochets vertical", 'wall cabinet with doors': "Placard mural avec portes",
 '12-piece sticker set': "Set de 12 autocollants", '2-piece salad server set': "Set de 2 couverts à salade",
 '21-pieces picnic set': "Set de pique-nique 21 pièces", "artist's figure": "Figurine",
 'baking dish': "Plat à four", 'banana fiber rattan stool - popular & comfy': "Tabouret en fibre de bananier",
 'bar stool': "Tabouret de bar", 'bar stool with backrest': "Tabouret de bar avec dossier",
 'bath faucet': "Robinet de baignoire", 'bib': "Bavoir", 'black-out roller blind': "Store enrouleur occultant",
 'bluetooth speaker': "Enceinte Bluetooth", 'bookcase': "Bibliothèque", 'bunk bed frame': "Structure de lit superposé",
 'butter dish': "Beurrier", 'cabinet': "Placard", 'candle dish': "Bougeoir plat", 'candlestick': "Chandelier",
 'carafe': "Carafe", 'ceiling lamp': "Plafonnier", "children's potty": "Pot de chambre enfant",
 'chopsticks': "Baguettes", 'clip-on handle': "Poignée à clipser", 'comforter set': "Parure de couette",
 'cord set': "Set de cordons", 'decoration': "Décoration", 'desk pad': "Tapis de bureau",
 'dining table': "Table de salle à manger", 'door with hinges': "Porte avec charnières",
 'dried parts of flowers/plants': "Fleurs séchées", 'duvet cover and pillowcase(s)': "Housse de couette et taie",
 'extendable bed': "Lit extensible", 'extension cord': "Rallonge électrique", 'floor lamp': "Lampadaire",
 'footrest': "Repose-pieds", 'four-poster bed frame': "Lit à baldaquin", 'frying pan': "Poêle à frire",
 'gaming desk and chair': "Bureau gaming et chaise", 'high back armchair': "Fauteuil haut dossier",
 'holder for mobile phone': "Support téléphone", 'jar with lid': "Bocal avec couvercle", 'knife': "Couteau",
 'laptop stand': "Support d'ordinateur portable", 'laundry basket': "Panier à linge",
 'loft bed frame with desk top': "Lit mezzanine avec bureau", 'magazine file': "Bac à revues",
 'meat thermometer/timer': "Thermomètre à viande", 'mini lamp': "Mini lampe", 'mixing bowl': "Saladier mélangeur",
 'napkin holder': "Porte-serviettes", 'neck/lumbar pillow': "Coussin cervical et lombaire",
 'nesting tables': "Tables gigognes", 'oatmeal cookies': "Biscuits à l'avoine", 'ottoman': "Pouf",
 'ottoman with storage': "Pouf de rangement", 'pair of armrests': "Paire d'accoudoirs",
 'paper napkin': "Serviette en papier", 'pendant lamp shade': "Abat-jour de suspension",
 'pendant lamp with 3 lamps': "Suspension 3 lampes", 'power supply cord': "Câble d'alimentation",
 'rack with 5 hooks': "Porte-crochets 5 crochets", 'recliner': "Fauteuil relax",
 'recycling bin with lid': "Poubelle de tri avec couvercle", 'remote control': "Télécommande",
 'roller blind': "Store enrouleur", 'roman blind': "Store bateau", 'safety plug': "Cache-prise de sécurité",
 'sealing clip': "Pince de fermeture", 'serving cart with storage': "Chariot de service avec rangement",
 'serving set': "Service de table", 'serving stand': "Présentoir",
 'shoulder shaper for hanger': "Épaulière pour cintre", 'shower curtain tension rod': "Barre de douche à pression",
 'side table on casters': "Table d'appoint à roulettes", 'spice rack': "Étagère à épices", 'stool': "Tabouret",
 'storage unit on casters': "Meuble de rangement à roulettes", 'table and 4 chairs': "Table et 4 chaises",
 'table lamp with led bulb': "Lampe de table avec ampoule LED", 'table mirror': "Miroir de table",
 'tablet stand': "Support de tablette", 'toilet roll holder': "Porte-papier toilette",
 'toothbrush holder': "Porte-brosse à dents", 'under cabinet range hood': "Hotte aspirante", 'whisk': "Fouet",
 'wire basket with pull-out rail': "Panier métallique sur rail", 'writing board+whiteboard': "Tableau blanc",
 'zester with handle': "Zesteur avec manche",
 'armchair cover': "Housse de fauteuil", 'battery charger and 4 batteries': "Chargeur et 4 piles",
 'bedside table/shelf unit': "Table de chevet et étagère", 'curtains': "Rideaux",
 'door/window sensor': "Capteur de porte et fenêtre", 'guard rail': "Barrière de lit",
 'induction cooktop': "Table de cuisson à induction", 'room darkening curtains': "Rideaux occultants",
 'side plate': "Assiette à dessert", 'step trash can': "Poubelle à pédale",
 'storage stool': "Tabouret de rangement", 'utensil holder': "Pot à ustensiles",
 'waist apron': "Tablier de taille", 'whiteboard/noticeboard': "Tableau blanc et d'affichage",
 'wine glass': "Verre à vin",
 '3-piece knife set': "Set de 3 couteaux", 'chandelier': "Lustre", 'coaster': "Dessous de verre",
 'drawer front': "Façade de tiroir", 'eurotop hybrid mattress': "Matelas hybride eurotop",
 'finger puppet': "Marionnette à doigt", 'foam mattress for junior bed': "Matelas mousse pour lit enfant",
 'handle': "Poignée", 'lighting kit': "Kit d'éclairage", 'night light': "Veilleuse",
 'plug with remote control': "Prise avec télécommande", 'refrigerator': "Réfrigérateur",
 'replacement brush': "Brosse de rechange", 'saucepan with lid': "Casserole avec couvercle",
 'storage with compartments': "Rangement avec compartiments", 'table runner': "Chemin de table",
 'tablecloth': "Nappe", 'toekick': "Plinthe de meuble", 'wall mounted range hood': "Hotte aspirante murale",
 'wall top cabinet frame': "Caisson mural haut", 'watering can': "Arrosoir",
 'work lamp': "Lampe de travail", 'wreath': "Couronne",
}

FAMOUS_IKEA = set("""BILLY KALLAX PAX MALM POÄNG HEMNES LACK MAMMUT RÅSKOG FJÄLLBO
TROFAST SNIGLAR VITTSJÖ GLADOM BESTÅ KOMPLEMENT KULLEN NORDLI SÖDERHAMN EKTORP
VIMLE FRIHETEN STRANDMON JÄRVFJÄLLET MARKUS ALEX MICKE LISABO ODGER TEODORES
FANBYN SKUBB VARIERA KUGGIS SAMLA DRÖNA GURLI FRAKTA DIMPA SNUDDA""".split())


def clean_type(t):
    t = re.sub(r'^[/ ]*[A-ZÅÄÖÜÆØÉÈ0-9][A-ZÅÄÖÜÆØÉÈ0-9/ ]{2,}\s+(?=[A-Za-z])', '', t).strip()
    t = re.sub(r'\s*,\s*.*$', '', t).strip()
    t = t[:1].lower() + t[1:]
    return t.lower()


def slug(s):
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')


def fmt_pop(p):
    return f"{p:,}".replace(',', '\u202f')


def tertiles(rows, key):
    ss = sorted(key(r) for r in rows)
    return ss[len(ss) // 3], ss[2 * len(ss) // 3]


I1, I2 = tertiles(sel['ikea'], lambda r: r['s'])
A1, A2 = tertiles(sel['africa'], lambda r: r['s'])
print("seuils IKEA:", I1, I2, "| Afrique:", A1, A2)


def difficulty(s, fam, t1, t2):
    return 1 if s < t1 else (2 if s < t2 else 3)


deck, missing_types = [], []
for r in sel['ikea']:
    ct = clean_type(r['type'])
    fr = TYPE_FR.get(ct)
    if not fr:
        missing_types.append(ct)
        fr = r['type']
    price = float(r['price']) if r['price'] else None
    deck.append({
        'n': r['name'], 'a': 'ikea', 'tf': fr, 'te': ct[:1].upper() + ct[1:], 'price': price or 0,
        'd': difficulty(r['s'], r['name'] in FAMOUS_IKEA, I1, I2),
        'img': 'assets/img/ikea-' + slug(r['name']) + '.webp',
        'imgurl': 'https://www.ikea.com/us/en/images/products/' + (r['img'] or '').split('/', 1)[-1],
    })

for r in sel['africa']:
    cc = CC_FR.get(r['cc'], r['cc'])
    region = admin1.get(f"{r['cc']}.{r['admin1']}", '')
    region = re.sub(r' (Region|Province|State|District|Prefecture|County|Oblast|Governorate|Wilaya)$', '', region)
    if region and (norm(region) == norm(r['name']) or norm(region).startswith(norm(r['name']))):
        region = ''
    ce = CC_EN.get(r['cc'], r['cc'])
    art = "de la " if cc in FEM else "du "
    deck.append({
        'n': r['name'], 'a': 'africa', 'cf': cc, 'ce': ce,
        'nf': (f"capitale {art}{cc}" if r['fcode'] == 'PPLC' else ''),
        'ne': (f"capital of {ce}" if r['fcode'] == 'PPLC' else ''),
        'pop': r['pop'], 'reg': region, 'cap': r['fcode'] == 'PPLC',
        'd': difficulty(r['s'], r['fam'] or r['fcode'] == 'PPLC', A1, A2),
        'img': 'assets/img/geo-' + slug(r['name']) + '-' + r['cc'].lower() + '.webp',
        'lat': round(r['lat'], 4), 'lon': round(r['lon'], 4), 'pop': r['pop'],
    })

os.makedirs(OUT, exist_ok=True)
json.dump(deck, open(os.path.join(OUT, 'deck.json'), 'w'), ensure_ascii=False, indent=0)
print("deck:", len(deck), dict(Counter((d['a'], d['d']) for d in deck)))
print("types non traduits:", sorted(set(missing_types)))
for d in deck[:2] + [x for x in deck if x['a'] == 'africa'][:2]:
    print({k: v for k, v in d.items() if k != 'img'})
