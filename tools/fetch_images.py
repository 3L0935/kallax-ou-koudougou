"""Vignettes du deck, par lots pour ne pas se faire limiter par Wikimedia.

1. IKEA   : photo produit du CDN www.ikea.com
2. Afrique: pageimages de Wikipédia par lots de 40 titres (fr puis en),
             sinon photo Commons géolocalisée, sinon carte Carto muette
             avec pastille sur les coordonnées GeoNames.
Reprenable : toute image déjà présente est sautée.
"""
import concurrent.futures, json, math, os, re, shutil, subprocess, tempfile, time, urllib.error, urllib.parse, urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
IMG = os.path.join(ROOT, 'assets', 'img')
os.makedirs(IMG, exist_ok=True)
deck = json.load(open(os.path.join(ROOT, 'data', 'deck.json')))

UA = {'User-Agent': 'kallax-ou-koudougou/0.4 (jeu de devinette personnel; 3l0935)'}
TILE = 'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}'
BAD = re.compile(r'(flag|coat|blason|drapeau|logo|seal|emblem|wappen|escudo|map|carte|karte|'
                 r'bandera|bandeira|arms|locator)', re.I)
stats = {}


def bump(k):
    stats[k] = stats.get(k, 0) + 1


def get(url, timeout=30, tries=5):
    last = None
    for i in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout).read()
        except urllib.error.HTTPError as e:
            last = e
            wait = 8 * (i + 1)
            if e.code == 429:
                try:
                    wait = max(wait, int(e.headers.get('Retry-After') or 0))
                except (TypeError, ValueError):
                    pass
                wait = min(wait, 90)
            time.sleep(wait)
        except Exception as e:
            last = e
            time.sleep(1.5 * (i + 1))
    raise last


def ncolors(path):
    out = subprocess.run(['magick', path, '-format', '%k', 'info:'],
                         capture_output=True, text=True).stdout.strip()
    try:
        return int(out)
    except ValueError:
        return 0


def to_webp(raw, dest, size='900x900>', photo=False):
    tmp = dest + '.src'
    with open(tmp, 'wb') as f:
        f.write(raw)
    if photo and ncolors(tmp) < 500:
        os.remove(tmp)
        raise ValueError('graphique, pas une photo')
    subprocess.run(['magick', tmp, '-auto-orient', '-resize', size, '-strip',
                    '-quality', '78', dest], check=True)
    os.remove(tmp)


def km(a, b, c, d):
    from math import radians, sin, cos, asin, sqrt
    dlat, dlon = radians(c - a), radians(d - b)
    h = sin(dlat / 2) ** 2 + cos(radians(a)) * cos(radians(c)) * sin(dlon / 2) ** 2
    return 2 * 6371 * asin(sqrt(h))


def batch_pages(lang, items):
    """{nom: url vignette} — l'article doit être géolocalisé près du lieu GeoNames,
    sinon c'est un homonyme (Pita = la galette, Mora = le prénom...)."""
    out = {}
    by_name = {d['n']: d for d in items}
    titles = list(by_name)
    for i in range(0, len(titles), 20):
        chunk = titles[i:i + 20]
        q = ('https://%s.wikipedia.org/w/api.php?action=query&format=json&redirects=1'
             '&prop=pageimages|coordinates&piprop=thumbnail&pithumbsize=800&pilimit=50'
             '&coprop=primary&colimit=50&titles=%s'
             % (lang, urllib.parse.quote('|'.join(chunk), safe='|')))
        d = json.loads(get(q))
        qy = d.get('query') or {}
        norm = {n['from']: n['to'] for n in qy.get('normalized', [])}
        redir = {r['from']: r['to'] for r in qy.get('redirects', [])}
        pages = {}
        for p in (qy.get('pages') or {}).values():
            src = ((p.get('thumbnail') or {}).get('source') or '')
            co = (p.get('coordinates') or [{}])[0]
            if src:
                pages[p['title']] = (src, co.get('lat'), co.get('lon'))
        for t in chunk:
            key = norm.get(t, t)
            key = redir.get(key, key)
            key = norm.get(key, key)
            hit = pages.get(key)
            if not hit:
                continue
            src, lat, lon = hit
            ref = by_name[t]
            if lat is None or lon is None:
                continue
            if km(ref['lat'], ref['lon'], lat, lon) > 25:
                continue
            out[t] = src
        time.sleep(3)
    return out


def commons_near(lat, lon, radius=12000):
    q = ('https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=geosearch'
         '&ggscoord=%s|%s&ggsradius=%d&ggslimit=20&ggsnamespace=6'
         '&prop=imageinfo&iiprop=url|mime&iiurlwidth=800' % (lat, lon, radius))
    d = json.loads(get(q, tries=2))
    for p in ((d.get('query') or {}).get('pages') or {}).values():
        ii = (p.get('imageinfo') or [{}])[0]
        t = p['title']
        if ii.get('mime', '').startswith('image/') and re.search(r'\.(jpe?g|png)$', t, re.I) \
                and not BAD.search(t):
            return ii.get('thumburl') or ii.get('url')
    return None


def make_map(lat, lon, dest, pop=0):
    """Vue satellite Esri (aucun libellé, donc aucun script local) + pastille."""
    z = 13 if pop >= 200000 else 14
    n = 2 ** z
    r = math.radians(lat)
    xf = (lon + 180) / 360 * n
    yf = (1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * n
    x0, y0 = int(xf) - 1, int(yf) - 1
    tmpdir = tempfile.mkdtemp(prefix='koa_map_')
    mosaic = os.path.join(tmpdir, 'mosaic.png')
    try:
        subprocess.run(['magick', '-size', '768x768', 'xc:#e9e5df', mosaic], check=True)
        for dx in range(3):
            for dy in range(3):
                raw = get(TILE.format(z=z, x=x0 + dx, y=y0 + dy))
                f = os.path.join(tmpdir, 't.png')
                with open(f, 'wb') as fh:
                    fh.write(raw)
                subprocess.run(['magick', mosaic, f, '-geometry', '+%d+%d' % (dx * 256, dy * 256),
                                '-composite', mosaic], check=True)
        px, py = (xf - x0) * 256, (yf - y0) * 256
        cx = int(min(max(px, 256), 511))
        cy = int(min(max(py, 170), 597))
        subprocess.run(['magick', mosaic, '-crop', '512x340+%d+%d' % (cx - 256, cy - 170),
                        '+repage', '-resize', '640x420', mosaic], check=True)
        subprocess.run(['magick', mosaic, '-fill', 'none', '-stroke', '#FF3B1F', '-strokewidth', '6',
                        '-draw', 'circle 320,211 335,211', dest], check=True)
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def missing():
    return [d for d in deck if not os.path.exists(os.path.join(ROOT, d['img']))]


def main():
    todo = missing()
    print('%d cartes, %d images manquantes' % (len(deck), len(todo)), flush=True)

    ike = [d for d in todo if d['a'] == 'ikea']
    for item in ike:
        try:
            to_webp(get(item['imgurl']), os.path.join(ROOT, item['img']), '640x640>')
            bump('ikea')
        except Exception as e:
            bump('fail_ikea')
            print('  ! ikea %s: %s' % (item['n'], e), flush=True)
    print('ikea:', len(ike), stats, flush=True)

    geo = [d for d in todo if d['a'] == 'africa']
    titles = [d['n'] for d in geo]
    found = {}
    time.sleep(4)
    for lang in ('fr', 'en'):
        rest = [d for d in geo if d['n'] not in found]
        if not rest:
            break
        try:
            got = batch_pages(lang, rest)
            found.update(got)
            print('  lot %s: %d articles géolocalisés' % (lang, len(got)), flush=True)
        except Exception as e:
            print('  ! lot %s: %s' % (lang, e), flush=True)
    if not found:
        print('  pause avant nouvelle tentative Wikipédia', flush=True)
        time.sleep(60)
        for lang in ('fr', 'en'):
            try:
                got = batch_pages(lang, geo)
                found.update(got)
                print('  reprise %s: %d articles géolocalisés' % (lang, len(got)), flush=True)
            except Exception as e:
                print('  ! reprise %s: %s' % (lang, e), flush=True)
            if found:
                break
    print('vignettes wiki trouvées: %d / %d' % (len(found), len(titles)), flush=True)

    results = {}

    def worker(item):
        dest = os.path.join(ROOT, item['img'])
        if os.path.exists(dest):
            return ('deja', item['n'], None)
        try:
            src = found.get(item['n'])
            if src:
                try:
                    to_webp(get(src), dest, photo=True)
                    return ('photo_wiki', item['n'], None)
                except Exception:
                    pass
            try:
                c = commons_near(item['lat'], item['lon'])
            except Exception:
                c = None
            if c:
                try:
                    to_webp(get(c), dest, photo=True)
                    return ('commons', item['n'], None)
                except Exception:
                    pass
            make_map(item['lat'], item['lon'], dest, item.get('pop', 0))
            return ('carte', item['n'], None)
        except Exception as e:
            return ('fail_geo', item['n'], str(e))

    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:
        futures = {ex.submit(worker, item): item for item in geo}
        for k, fut in enumerate(concurrent.futures.as_completed(futures), 1):
            kind, name, err = fut.result()
            results[kind] = results.get(kind, 0) + 1
            if err:
                print('  ! %s: %s' % (name, err), flush=True)
            if k % 25 == 0:
                print('  %d/%d %s' % (k, len(geo), results), flush=True)
    print(results, flush=True)


if __name__ == '__main__':
    main()
