// Generado por fuentes/generar_sw.py: no editar a mano.
const VERSION = "donbosco-v12";
const ARCHIVOS = [
  "./",
  "./index.html",
  "./manifest.webmanifest",
  "./favicon.svg",
  "./favicon.ico",
  "./css/estilo.css",
  "./js/pestanas.js",
  "./js/pwa.js",
  "./recursos/carnets.html",
  "./recursos/carteles.html",
  "./recursos/diploma.html",
  "./recursos/estandarte.html",
  "./recursos/laminas.html",
  "./recursos/linea-tiempo.html",
  "./recursos/trucos.html",
  "./recursos/recursos.css",
  "./recursos/ajustar.js",
  "./recursos/laminas.js",
  "./recursos/trucos.js",
  "./img/donbosco-colorear.png",
  "./img/donbosco-mago-400.png",
  "./img/donbosco-mago.png",
  "./img/firma-don-bosco-blanca.png",
  "./img/firma-don-bosco.png",
  "./img/logo-nervion.png",
  "./img/cartel.jpg",
  "./img/og.jpg",
  "./img/chistera.svg",
  "./img/iconos/apple-touch-icon.png",
  "./img/iconos/favicon-16.png",
  "./img/iconos/favicon-180.png",
  "./img/iconos/favicon-32.png",
  "./img/iconos/favicon-48.png",
  "./img/iconos/favicon-64.png",
  "./img/iconos/icono-192.png",
  "./img/iconos/icono-512.png",
  "./img/iconos/icono-maskable-512.png",
  "./img/laminas/aprendiz-mago.png",
  "./img/laminas/donbosco-chistera.png",
  "./img/laminas/juanito-malabares.png",
  "./img/carteles/semana1.jpg",
  "./img/carteles/semana2.jpg",
  "./img/carteles/semana3.jpg",
  "./img/estandartes/ccff.jpg",
  "./img/estandartes/eso.jpg",
  "./img/estandartes/primaria.jpg",
  "./pdf/carnets-aprendiz.pdf",
  "./pdf/carnets-mago.pdf",
  "./pdf/carteles-100x40.pdf",
  "./pdf/carteles-mosaico-a3.pdf",
  "./pdf/diploma.pdf",
  "./pdf/estandarte-banderitas.pdf",
  "./pdf/estandarte-ejemplos.pdf",
  "./pdf/estandarte-guia.pdf",
  "./pdf/estandarte-plantilla.pdf",
  "./pdf/estandarte-tutoria.pdf",
  "./pdf/laminas-aprendiz-mago.pdf",
  "./pdf/laminas-donbosco-chistera.pdf",
  "./pdf/laminas-juanito-malabares.pdf",
  "./pdf/laminas-todas.pdf",
  "./pdf/linea-tiempo-cabecera.pdf",
  "./pdf/linea-tiempo-semana1.pdf",
  "./pdf/linea-tiempo-semana2.pdf",
  "./pdf/linea-tiempo-semana3.pdf",
  "./pdf/linea-tiempo.pdf",
  "./pdf/trucos-ccff.pdf",
  "./pdf/trucos-eso.pdf",
  "./pdf/trucos-infantil.pdf",
  "./pdf/trucos-primaria.pdf",
  "./pdf/trucos-todas.pdf"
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
