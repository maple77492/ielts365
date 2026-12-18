const scope = self.registration.scope;
const prefix = 'ielts365:' + scope + ':';
const cacheName = prefix + '586420c6f13161d7';
const files = ['index.html', 'courses.js', 'updates.js', 'manifest.json', 'icon192.png', 'icon512.png'];
const urls = files.map(file => new URL(file, scope).href);
self.addEventListener('install', event => {
  event.waitUntil(caches.open(cacheName).then(cache =>
    cache.addAll(urls.map(url => new Request(url, {cache: 'reload'})))
  ));
});
self.addEventListener('activate', event => {
  event.waitUntil((async () => {
    for (const name of await caches.keys()) {
      if (name.startsWith(prefix) && name !== cacheName) await caches.delete(name);
    }
    await self.clients.claim();
  })());
});
self.addEventListener('fetch', event => {
  const request = event.request;
  if (request.method !== 'GET') return;
  const url = new URL(request.url);
  url.search = '';
  const key = url.href === scope && request.mode === 'navigate' ? urls[0] : url.href;
  if (urls.includes(key)) {
    event.respondWith(caches.open(cacheName).then(async cache =>
      await cache.match(key) || fetch(request)
    ));
  }
});

