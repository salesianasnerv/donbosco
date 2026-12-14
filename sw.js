// Generado por fuentes/generar_sw.py: no editar a mano.
const VERSION = "donbosco-v1";
const ARCHIVOS = [
  "./",
  "./index.html",
  "./manifest.webmanifest",
  "./favicon.svg",
  "./css/estilo.css",
  "./js/pestanas.js",
  "./js/pwa.js",
  "./recursos/carnets.html",
  "./recursos/concurso.html",
  "./recursos/diploma.html",
  "./recursos/laminas.html",
  "./recursos/trucos.html",
  "./recursos/recursos.css",
  "./recursos/laminas.js",
  "./recursos/trucos.js",
  "./img/logo-nervion.png",
  "./img/cartel.jpg",
  "./img/chistera.svg",
  "./img/iconos/apple-touch-icon.png",
  "./img/iconos/favicon-32.png",
  "./img/iconos/icono-192.png",
  "./img/iconos/icono-512.png",
  "./img/iconos/icono-maskable-512.png"
];
self.addEventListener("install", e => {
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(ARCHIVOS)).then(() => self.skipWaiting()));
});
self.addEventListener("activate", e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== VERSION).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
// Primero la red (para ver siempre lo último) y, sin conexión, la copia guardada.
self.addEventListener("fetch", e => {
  if (e.request.method !== "GET") return;
  e.respondWith(fetch(e.request).then(r => {
    if (r.ok && new URL(e.request.url).origin === location.origin) {
      const copia = r.clone(); caches.open(VERSION).then(c => c.put(e.request, copia));
    }
    return r;
  }).catch(() => caches.match(e.request, {ignoreSearch: true}).then(r => r || caches.match("./index.html"))));
});
