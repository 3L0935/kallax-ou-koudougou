/* KALLAX ou KOUDOUGOU — offline shell.
   Navigation et deck passent en réseau d'abord (un déploiement arrive donc
   normalement) ; polices, icônes et vignettes restent en cache. */
const VERSION = 'koa-v6';
const SHELL = [
  './', './index.html', './manifest.json', './data/deck.json', './data/fakes.json',
  './assets/fonts/archivo-latin.woff2', './assets/fonts/archivo-latin-ext.woff2',
  './assets/fonts/instrument-serif-400-latin.woff2', './assets/fonts/instrument-serif-400-latin-ext.woff2',
  './assets/icon-192.png', './assets/icon-512.png', './assets/vendor/peerjs.min.js'
];

self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(VERSION)
      .then(cache => Promise.all(SHELL.map(url => cache.add(url).catch(() => {}))))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(key => key !== VERSION).map(key => caches.delete(key))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', event => {
  const req = event.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== location.origin) return;

  const isDoc = req.mode === 'navigate' || url.pathname.endsWith('/index.html') || url.pathname.endsWith('/');
  const isDeck = url.pathname.endsWith('/data/deck.json') || url.pathname.endsWith('/data/fakes.json');

  if (isDoc || isDeck) {
    event.respondWith(
      fetch(req)
        .then(res => {
          const copy = res.clone();
          caches.open(VERSION).then(cache => cache.put(req, copy)).catch(() => {});
          return res;
        })
        .catch(() => caches.match(req).then(hit => hit || caches.match('./index.html')))
    );
    return;
  }

  if (url.pathname.includes('/assets/')) {
    event.respondWith(
      caches.match(req).then(hit => hit || fetch(req).then(res => {
        if (res.ok) {
          const copy = res.clone();
          caches.open(VERSION).then(cache => cache.put(req, copy)).catch(() => {});
        }
        return res;
      }))
    );
  }
});
