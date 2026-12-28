// Guarda solo la app, nunca tus datos: todo lo de /api/ va directo a la PC.
// La app abre desde el equipo, sin esperar a la red. VERSION la pone el servidor.
const C = 'plata-VERSION', F = ['/', 'estilo.css', 'app.js', 'onest.woff2', 'lima.json', 'plata.webmanifest', 'marca.svg', 'marca-192.png', 'fondo-cripto.jpg', 'fondo-dubai.jpg', 'fondo-deportivo.jpg', 'fondo-helicoptero.jpg', 'fondo-oficina.jpg', 'logo-yape.png', 'logo-bcp.png', 'logo-interbank.png', 'logo-sip.png', 'logo-io.png', 'logo-binance.png', 'logo-ligo.png'];
self.addEventListener('install', e => { self.skipWaiting(); e.waitUntil(caches.open(C).then(c => c.addAll(F))); });
self.addEventListener('activate', e => e.waitUntil((async () => { for (const k of await caches.keys()) if (k !== C) await caches.delete(k); await self.clients.claim(); })()));
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || u.origin !== location.origin || u.pathname.startsWith('/api/')) return;
  e.respondWith(caches.open(C).then(c => c.match(e.request, {ignoreSearch: true})).then(g => g || fetch(e.request)));
});
