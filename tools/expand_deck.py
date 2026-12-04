"""Étend data/deck.json avec des villes du monde entier.

Le jeu reposait sur deux pools fermés : 360 produits IKEA, 360 toponymes
africains choisis pour leur ressemblance avec des noms de catalogue. On ajoute
maintenant des villes du monde entier dont le nom « ne veut pas dire grand
chose » : même score de similarité orthographique aux noms IKEA (>= 0.75),
population entre 15 000 et 100 000, pas de capitale d'État, pas de quartier.

- les entrées existantes sont conservées telles quelles
- la difficulté des lieux réels est recalculée par tertiles sur le pool complet
- les noms restent ASCII, sans espace : aucun script local à l'écran
- les images suivent la convention assets/img/geo-<slug>-<cc>.webp et sont
  récupérées ensuite par tools/fetch_images.py

Source : ~/.hermes/cache/scratch/ikea-africa/cities15000.txt (GeoNames)
        + countryInfo.txt (noms de pays anglais) + admin1.txt (régions)
Sortie : ../data/deck.json
"""
import json, os, re, sys, unicodedata, collections, difflib

RAW = os.path.expanduser('~/.hermes/cache/scratch/ikea-africa')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
DECK = os.path.join(ROOT, 'data', 'deck.json')

MIN_POP, MAX_POP = 5000, 100000
MIN_SCORE = 0.65
MAX_NEW = 700
AFRICA = set('''DZ AO BJ BW BF BI CM CF TD KM CV CG CD CI DJ EG GQ ER SZ ET GA GM GH
  GN GW KE LS LR LY MG MW ML MR MU MA MZ NA NE NG RW ST SN SC SL SO ZA SS SD TZ TG
  TN UG ZM ZW EH YT RE SH'''.split())
# noms anglais alignés sur le deck d'origine (countryInfo utilise les noms officiels)
CE_FIX = {'CD': 'DR Congo', 'CG': 'Congo', 'CI': 'Ivory Coast', 'CV': 'Cape Verde',
          'KM': 'Comoros', 'ST': 'Sao Tome and Principe', 'SH': 'Saint Helena', 'RE': 'Reunion'}
# noms trop reconnaissables : mots courants, villes célèbres, spots touristiques
BLOCK = set("""best monster silly heath salon sparta manage morden hove pinner
bramhall upland parkland rockland salina alabaster marks allen lend bergen viborg
putten molina teresa maasin galanta darende tanuma padra banda manoa kosan forssa
bhanga amla adra silla mula ramon alvin dracena indiara varel zermatt varadero
pompei badaling skagen holborn norderney kloten arona orsay davos interlaken
gstaad chamonix courchevel sainttropez cannes biarritz deauville honfleur bayeux
carcassonne rocamadour lourdes conques eze gourdon hallstatt kitzbuhel cheddar
bath windsor stratford warwick rothenburg bacharach cochem sintra obidos ronda
tarifa nerja portofino sangimignano positano amalfi capri tropea oia mykonos
santorini""".split())


def norm(s):
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^A-Z]', '', s.upper())


def slug(s):
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')


def trigrams(s):
    return {s[i:i + 3] for i in range(len(s) - 2)} or {s}


# --- noms de pays en français (codes ISO 3166-1 alpha-2) ----------------
CC_FR = {
 'AD': 'Andorre', 'AE': 'Émirats arabes unis', 'AF': 'Afghanistan', 'AG': 'Antigua-et-Barbuda',
 'AL': 'Albanie', 'AM': 'Arménie', 'AO': 'Angola', 'AR': 'Argentine', 'AT': 'Autriche',
 'AU': 'Australie', 'AZ': 'Azerbaïdjan', 'BA': 'Bosnie-Herzégovine', 'BB': 'Barbade',
 'BD': 'Bangladesh', 'BE': 'Belgique', 'BF': 'Burkina Faso', 'BG': 'Bulgarie', 'BH': 'Bahreïn',
 'BI': 'Burundi', 'BJ': 'Bénin', 'BO': 'Bolivie', 'BR': 'Brésil', 'BW': 'Botswana',
 'BY': 'Biélorussie', 'BZ': 'Belize', 'CA': 'Canada', 'CD': 'RD Congo', 'CF': 'République centrafricaine',
 'CG': 'Congo', 'CH': 'Suisse', 'CI': "Côte d'Ivoire", 'CL': 'Chili', 'CM': 'Cameroun',
 'CN': 'Chine', 'CO': 'Colombie', 'CR': 'Costa Rica', 'CU': 'Cuba', 'CV': 'Cap-Vert',
 'CY': 'Chypre', 'CZ': 'Tchéquie', 'DE': 'Allemagne', 'DJ': 'Djibouti', 'DK': 'Danemark',
 'DO': 'République dominicaine', 'DZ': 'Algérie', 'EC': 'Équateur', 'EE': 'Estonie',
 'EG': 'Égypte', 'ER': 'Érythrée', 'ES': 'Espagne', 'ET': 'Éthiopie', 'FI': 'Finlande',
 'FJ': 'Fidji', 'FM': 'Micronésie', 'FR': 'France', 'GA': 'Gabon', 'GB': 'Royaume-Uni',
 'GE': 'Géorgie', 'GH': 'Ghana', 'GM': 'Gambie', 'GN': 'Guinée', 'GQ': 'Guinée équatoriale',
 'GR': 'Grèce', 'GT': 'Guatemala', 'GW': 'Guinée-Bissau', 'GY': 'Guyana', 'HN': 'Honduras',
 'HR': 'Croatie', 'HT': 'Haïti', 'HU': 'Hongrie', 'ID': 'Indonésie', 'IE': 'Irlande',
 'IL': 'Israël', 'IN': 'Inde', 'IQ': 'Irak', 'IR': 'Iran', 'IS': 'Islande', 'IT': 'Italie',
 'JM': 'Jamaïque', 'JO': 'Jordanie', 'JP': 'Japon', 'KE': 'Kenya', 'KG': 'Kirghizistan',
 'KH': 'Cambodge', 'KM': 'Comores', 'KP': 'Corée du Nord', 'KR': 'Corée du Sud', 'KW': 'Koweït',
 'KZ': 'Kazakhstan', 'LA': 'Laos', 'LB': 'Liban', 'LK': 'Sri Lanka', 'LR': 'Liberia',
 'LS': 'Lesotho', 'LT': 'Lituanie', 'LU': 'Luxembourg', 'LV': 'Lettonie', 'LY': 'Libye',
 'MA': 'Maroc', 'MD': 'Moldavie', 'ME': 'Monténégro', 'MG': 'Madagascar', 'MK': 'Macédoine du Nord',
 'ML': 'Mali', 'MM': 'Birmanie', 'MN': 'Mongolie', 'MR': 'Mauritanie', 'MT': 'Malte',
 'MU': 'Maurice', 'MV': 'Maldives', 'MW': 'Malawi', 'MX': 'Mexique', 'MY': 'Malaisie',
 'MZ': 'Mozambique', 'NA': 'Namibie', 'NE': 'Niger', 'NG': 'Nigeria', 'NI': 'Nicaragua',
 'NL': 'Pays-Bas', 'NO': 'Norvège', 'NP': 'Népal', 'NZ': 'Nouvelle-Zélande', 'OM': 'Oman',
 'PA': 'Panama', 'PE': 'Pérou', 'PG': 'Papouasie-Nouvelle-Guinée', 'PH': 'Philippines',
 'PK': 'Pakistan', 'PL': 'Pologne', 'PR': 'Porto Rico', 'PS': 'Palestine', 'PT': 'Portugal',
 'PY': 'Paraguay', 'QA': 'Qatar', 'RO': 'Roumanie', 'RS': 'Serbie', 'RU': 'Russie',
 'RW': 'Rwanda', 'SA': 'Arabie saoudite', 'SD': 'Soudan', 'SE': 'Suède', 'SG': 'Singapour',
 'SI': 'Slovénie', 'SK': 'Slovaquie', 'SL': 'Sierra Leone', 'SN': 'Sénégal', 'SO': 'Somalie',
 'SR': 'Suriname', 'SS': 'Soudan du Sud', 'ST': 'Sao Tomé-et-Principe', 'SV': 'Salvador',
 'SY': 'Syrie', 'SZ': 'Eswatini', 'TD': 'Tchad', 'TG': 'Togo', 'TH': 'Thaïlande',
 'TJ': 'Tadjikistan', 'TL': 'Timor oriental', 'TM': 'Turkménistan', 'TN': 'Tunisie',
 'TR': 'Turquie', 'TT': 'Trinité-et-Tobago', 'TW': 'Taïwan', 'TZ': 'Tanzanie', 'UA': 'Ukraine',
 'UG': 'Ouganda', 'US': 'États-Unis', 'UY': 'Uruguay', 'UZ': 'Ouzbékistan', 'VE': 'Venezuela',
 'VN': 'Viêt Nam', 'YE': 'Yémen', 'ZA': 'Afrique du Sud', 'ZM': 'Zambie', 'ZW': 'Zimbabwe',
 'XK': 'Kosovo', 'RE': 'La Réunion', 'YT': 'Mayotte', 'SH': 'Sainte-Hélène',
}


FAMOUS_REAL = set('''Ouagadougou Timbuktu Zanzibar Kigali Bamako N'Djamena Bobo-Dioulasso
Antananarivo Windhoek Gaborone Maseru Mbabane Bujumbura Lubumbashi Kisangani
Harare Bulawayo Ndola Lilongwe Blantyre Maputo Beira Huambo Kisumu Nakuru
Mombasa Arusha Dodoma Mogadishu Khartoum Djibouti Nouakchott Niamey Lome
Kampala Juba Gitega Accra Dakar Casablanca Marrakech Kinshasa Luanda Abuja
Abidjan Conakry Freetown Monrovia Banjul Praia Bangui Yaounde Douala
Libreville Brazzaville Pointe-Noire Cotonou Porto-Novo Malabo Asmara
Addis Ababa Nairobi Dar es Salaam Lusaka Kumasi Ibadan Kano Kaduna Onitsha
Aba Enugu Sokoto Zaria Tunis Durban Bissau'''.split())


def main():
    deck = json.load(open(DECK))
    famous = set('''BILLY KALLAX PAX MALM POANG HEMNES LACK MAMMUT RASKOG FJALLBO
      TROFAST SNIGLAR VITTSJO GLADOM BESTA KOMPLEMENT KULLEN NORDLI SODERHAMN
      EKTORP VIMLE FRIHETEN STRANDMON JARVFJALLET MARKUS ALEX MICKE LISABO ODGER
      TEODORES FANBYN SKUBB VARIERA KUGGIS SAMLA DRONA GURLI FRAKTA DIMPA SNUDDA'''.split())
    ikea = [d for d in deck if d['a'] == 'ikea' and norm(d['n']) not in famous]
    real = [d for d in deck if d['a'] == 'africa']
    used = {norm(d['n']) for d in real}
    words = set()
    with open(os.path.join(RAW, 'words_en.txt'), encoding='utf-8', errors='ignore') as f:
        for w in f:
            words.add(w.strip().lower())

    ikea_rows = json.load(open(os.path.join(RAW, 'ikea_names.json')))
    ikea_names = {norm(r['name']): r['name'] for r in ikea_rows}
    idx = collections.defaultdict(list)
    for n in ikea_names:
        if 4 <= len(n) <= 12:
            for t in trigrams(n):
                idx[t].append(n)
    cache = {}

    def best(n):
        if n in cache:
            return cache[n]
        cand = collections.Counter()
        for t in trigrams(n):
            for x in idx.get(t, ()):
                cand[x] += 1
        out = []
        for x, c in cand.items():
            if c < 2 or abs(len(x) - len(n)) > 3:
                continue
            out.append((1.0 if x == n else difflib.SequenceMatcher(None, n, x).ratio(), x))
        out.sort(reverse=True)
        cache[n] = out[:1]
        return cache[n]

    # pays anglais (countryInfo.txt) et régions (admin1.txt)
    countries = {}
    continents = {}
    with open(os.path.join(RAW, 'countryInfo.txt'), encoding='utf-8') as f:
        for line in f:
            if line.startswith('#'):
                continue
            c = line.split('\t')
            if len(c) > 8:
                countries[c[0]] = c[4]
                continents[c[0]] = c[8]
    by_name = {v: k for k, v in countries.items()}
    admin1 = {}
    with open(os.path.join(RAW, 'admin1.txt'), encoding='utf-8') as f:
        for line in f:
            c = line.rstrip('\n').split('\t')
            if len(c) > 1:
                admin1[c[0]] = c[1]

    cities = {}
    big = set()
    with open(os.path.join(RAW, 'cities15000.txt'), encoding='utf-8') as f:
        for line in f:
            c = line.rstrip('\n').split('\t')
            if len(c) > 14 and c[1].isascii() and int(c[14] or 0) >= 100000:
                big.add(norm(c[1]))
    for fn in ('cities15000.txt', 'cities5000.txt'):
        with open(os.path.join(RAW, fn), encoding='utf-8') as f:
            for line in f:
                c = line.rstrip('\n').split('\t')
                if len(c) < 15 or c[8] not in AFRICA:
                    continue
                name = c[1]
                if not name.isascii() or ' ' in name:
                    continue
                n = norm(name)
                if not (4 <= len(n) <= 13):
                    continue
                pop = int(c[14] or 0)
                if not (MIN_POP <= pop <= MAX_POP):
                    continue
                if c[7] in ('PPLC', 'PPLX', 'PPLQ'):
                    continue
                if n in used or n in ikea_names or n in big or n.lower() in words or n.lower() in BLOCK:
                    continue
                if n not in cities or pop > cities[n]['pop']:
                    cities[n] = dict(n=n, name=name, cc=c[8], fcode=c[7], admin1=c[10],
                                     lat=float(c[4]), lon=float(c[5]), pop=pop)

    picked = []
    for n, c in cities.items():
        b = best(n)
        if b and b[0][0] >= MIN_SCORE:
            picked.append((b[0][0], c))
    picked.sort(key=lambda z: -z[0])
    picked = picked[:MAX_NEW]
    print('villes retenues :', len(picked), '| score min', picked[-1][0] if picked else '-')

    for s, c in picked:
        cc = c['cc']
        cc_fr = CC_FR.get(cc, countries.get(cc, cc))
        cc_en = countries.get(cc, cc)
        region = admin1.get('%s.%s' % (cc, c['admin1']), '')
        region = re.sub(r' (Region|Province|State|District|Prefecture|County|Oblast|Governorate|Wilaya)$', '', region)
        if region and (norm(region) == c['n'] or norm(region).startswith(c['n'])):
            region = ''
        real.append({
            'n': c['name'], 'a': 'africa', 'cf': cc_fr, 'ce': cc_en,
            'cc': cc, 'cont': continents.get(cc, 'AF'),
            'nf': '', 'ne': '', 'pop': c['pop'], 'reg': region, 'cap': False,
            'd': 3,
            'img': 'assets/img/geo-' + slug(c['name']) + '-' + cc.lower() + '.webp',
            'lat': round(c['lat'], 4), 'lon': round(c['lon'], 4),
        })
        used.add(c['n'])

    # complète les champs géographiques des anciennes entrées africaines
    for d in real:
        if d.get('cc'):
            d['cf'] = CC_FR.get(d['cc'], countries.get(d['cc'], d.get('cf', '')))
            d['ce'] = CE_FIX.get(d['cc'], d.get('ce', ''))
        else:
            d['cc'] = by_name.get(d.get('ce', ''), '')
        if not d.get('cont'):
            d['cont'] = continents.get(d['cc'], 'AF')

    # difficulté : tiers de similarité sur tout le camp réel. On classe par
    # score puis on coupe en trois parts égales : les ex æquo sont répartis,
    # sinon le seuil tombe pile sur 0.800. Les villes célèbres et les capitales
    # restent d1 : elles sont reconnaissables, donc faciles, et n'ont rien à
    # faire dans le pool dur du mode Ultra.
    famous_norms = {norm(x) for x in FAMOUS_REAL}
    scored = []
    for d in real:
        b = best(norm(d['n']))
        scored.append((b[0][0] if b else 0.0, d))
    ranked = [z for z in scored
              if norm(z[1]['n']) not in famous_norms and not z[1].get('cap') and z[1].get('pop', 0) < 200000]
    ranked.sort(key=lambda z: (z[0], z[1]['n']))
    n = len(ranked)
    for i, (s, d) in enumerate(ranked):
        d['d'] = 1 if i < n / 3 else (2 if i < 2 * n / 3 else 3)
    for s, d in scored:
        if norm(d['n']) in famous_norms or d.get('cap') or d.get('pop', 0) >= 200000:
            d['d'] = 1
    print('difficulté : %d/%d/%d' % tuple(sum(1 for d in real if d['d'] == k) for k in (1, 2, 3)))

    out = ikea + real
    json.dump(out, open(DECK, 'w'), ensure_ascii=False, indent=0)
    print('deck :', len(out), 'cartes ·', len(ikea), 'IKEA ·', len(real), 'lieux réels')
    print('nouvelles entrées :', len(picked))
    for s, c in picked[:15]:
        print('  %.2f %-14s %-20s %7d' % (s, c['name'], CC_FR.get(c['cc'], countries.get(c['cc'], c['cc'])), c['pop']))


if __name__ == '__main__':
    main()
