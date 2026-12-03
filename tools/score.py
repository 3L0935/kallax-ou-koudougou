import json, re, unicodedata, collections, difflib

def norm(s):
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^A-Z]', '', s.upper())

raw = json.load(open('africa_raw.json'))
ike = json.load(open('ikea_names.json'))

# ---- africa pool ----
AFR = {}
for c in raw['cities']:
    n = norm(c['name'])
    if len(n) < 4: continue
    cur = AFR.get(n)
    if cur is None or c['pop'] > cur['pop']:
        AFR[n] = dict(name=c['name'], norm=n, cc=c['cc'], pop=c['pop'], kind='ville', fcode=c['fcode'])
for f in raw['features']:
    n = norm(f['name'])
    if len(n) < 4 or n in AFR: continue
    kind = {'H': 'cours d\'eau', 'T': 'mont', 'L': 'parc/réserve', 'V': 'forêt',
            'A': 'région', 'U': 'relief sous-marin'}[f['fclass']]
    AFR[n] = dict(name=f['name'], norm=n, cc=f['cc'], pop=f['pop'], kind=kind, fcode=f['fcode'])

print("africa pool:", len(AFR))

def trigrams(s):
    return {s[i:i+3] for i in range(len(s)-2)} or {s}

# index africa by trigram
idx = collections.defaultdict(list)
for n in AFR:
    for t in trigrams(n):
        idx[t].append(n)

def best(n, pool_idx, pool, limit=4):
    tg = trigrams(n)
    cands = collections.Counter()
    for t in tg:
        for x in pool_idx.get(t, ()):
            cands[x] += 1
    out = []
    for x, c in cands.items():
        if c < 2: continue
        if abs(len(x) - len(n)) > 3: continue
        if x == n: r = 1.0
        else: r = difflib.SequenceMatcher(None, n, x).ratio()
        out.append((r, x, pool[x]))
    out.sort(key=lambda z: -z[0])
    return out[:limit]

# ---- IKEA -> africa ----
rows = []
for r in ike:
    n = norm(r['name'])
    if not (4 <= len(n) <= 13): continue
    b = best(n, idx, AFR, 3)
    if not b: continue
    cat = r['cat']
    leaf = cat[-1] if isinstance(cat, list) and cat else str(cat)
    leaf = re.sub(r'^[A-ZÅÄÖÜÆØÉÈ0-9 ]{4,}', '', leaf).strip() or (cat[-2] if len(cat) > 1 else '')
    rows.append(dict(name=r['name'], norm=n, type=r['type'], price=r['price'],
                     cat=cat[-3:] if isinstance(cat, list) else [], leaf=leaf,
                     score=round(b[0][0], 3),
                     match=dict(name=b[0][2]['name'], cc=b[0][2]['cc'], pop=b[0][2]['pop'], kind=b[0][2]['kind'], s=round(b[0][0], 3)),
                     alts=[(x[1], round(x[0], 3)) for x in b[1:]]))
rows.sort(key=lambda r: -r['score'])
json.dump(rows, open('ikea_vs_africa.json', 'w'), ensure_ascii=False, indent=1)
print("\n=== IKEA names closest to an African name ===")
for r in rows[:60]:
    print(f"{r['score']:.2f} {r['name']:<14} ~ {r['match']['name']:<14} {r['match']['cc']} {r['match']['kind']:<12} | {r['type'][:34]}")

# ---- africa -> IKEA ----
ike_idx = collections.defaultdict(list)
for r in ike:
    n = norm(r['name'])
    if not (4 <= len(n) <= 13): continue
    for t in trigrams(n):
        ike_idx[t].append(r['name'])
ike_pool = {norm(r['name']): r for r in ike if 4 <= len(norm(r['name'])) <= 13}

arows = []
for n, a in AFR.items():
    if not (4 <= len(n) <= 13): continue
    if a['kind'] == 'ville' and a['pop'] < 20000: continue
    b = best(n, ike_idx, ike_pool, 2)
    if not b: continue
    arows.append(dict(name=a['name'], norm=n, cc=a['cc'], pop=a['pop'], kind=a['kind'],
                      score=round(b[0][0], 3),
                      match=dict(name=b[0][1], type=b[0][2]['type'], price=b[0][2]['price'], s=round(b[0][0], 3))))
arows.sort(key=lambda r: -r['score'])
json.dump(arows, open('africa_vs_ikea.json', 'w'), ensure_ascii=False, indent=1)
print("\n=== African names closest to an IKEA name ===")
for r in arows[:60]:
    print(f"{r['score']:.2f} {r['name']:<16} {r['cc']} {r['kind']:<12} {r['pop']:>9} ~ {r['match']['name']:<12} | {r['match']['type'][:32]}")
print("\ntotals:", len(rows), len(arows))
