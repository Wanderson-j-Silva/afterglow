/* Funciona offline: tenta a rede primeiro (sem usar o cache do navegador). Sem internet, com erro do servidor
   ou com a rede lenta demais, usa a última cópia guardada. */
var C = 'ciclo-v3', ESPERA = 4000;
self.addEventListener('install', function (e) {
  self.skipWaiting();
  e.waitUntil(caches.open(C).then(function (c) {
    return c.addAll(['./', 'index.html', 'manifest.webmanifest', 'icon-180.png', 'icon-192.png', 'icon-512.png'].map(function (u) {
      return new Request(u, { cache: 'reload' });
    }));
  }));
});
self.addEventListener('activate', function (e) {
  e.waitUntil(caches.keys().then(function (ks) {
    return Promise.all(ks.filter(function (k) { return k !== C; }).map(function (k) { return caches.delete(k); }));
  }).then(function () { return self.clients.claim(); }));
});
self.addEventListener('fetch', function (e) {
  var q = e.request, u = new URL(q.url);
  if (q.method !== 'GET' || u.origin !== self.location.origin) return;
  var chave = u.origin + u.pathname; /* sem "?v=...", para não acumular cópias da mesma página */
  var rede = fetch(q, { cache: 'no-store' }).then(function (r) {
    if (!r.ok) return r; /* uma página de erro nunca substitui a cópia boa */
    var cp = r.clone();
    return caches.open(C).then(function (c) { return c.put(chave, cp); }).catch(function () {}).then(function () { return r; });
  });
  e.waitUntil(rede.catch(function () {}));
  e.respondWith(caches.open(C).then(function (c) {
    return c.match(chave).then(function (r) { return r || (q.mode === 'navigate' ? c.match('index.html') : undefined); });
  }).then(function (copia) {
    if (!copia) return rede;
    var limite = new Promise(function (ok) { setTimeout(function () { ok(copia); }, ESPERA); });
    return Promise.race([rede.then(function (r) { return r.ok ? r : copia; }), limite]).catch(function () { return copia; });
  }));
});
