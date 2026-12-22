"""Escribe sw.js con la lista de archivos de la web. Ejecutar tras cada cambio (lo llama build.py).
Sube VERSION en cada publicación para que los móviles descarguen la versión nueva."""
import pathlib
VERSION = "donbosco-v47"
R = pathlib.Path(__file__).resolve().parent.parent
incluir = ["index.html", "manifest.webmanifest", "favicon.svg", "favicon.ico"]
for carpeta, patrones in [("css", ["*.css"]), ("js", ["*.js"]), ("recursos", ["*.html", "*.css", "*.js"]),
                          ("img", ["*.png", "*.jpg", "*.svg"]), ("img/iconos", ["*.png"]), ("img/laminas", ["*.png", "*.jpg"]), ("img/carteles", ["*.jpg"]), ("img/estandartes", ["*.jpg"]), ("img/vida", ["*.jpg"]), ("img/redes", ["*.jpg"]), ("img/accesorios-a3", ["*.jpg"]), ("pdf", ["*.pdf"])]:
    for patron in patrones:
        incluir += sorted(str(p.relative_to(R)) for p in (R / carpeta).glob(patron))
lista = ",\n  ".join(f'"./{a}"' for a in ["", *incluir])
sw = f"""// Generado por fuentes/generar_sw.py: no editar a mano.
const VERSION = "{VERSION}";
const ARCHIVOS = [
  {lista}
];
self.addEventListener("install", e => {{
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(ARCHIVOS)).then(() => self.skipWaiting()));
}});
self.addEventListener("activate", e => {{
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== VERSION).map(k => caches.delete(k)))).then(() => self.clients.claim()));
}});
// Primero la red (para ver siempre lo último) y, sin conexión, la copia guardada.
self.addEventListener("fetch", e => {{
  if (e.request.method !== "GET") return;
  e.respondWith(fetch(e.request).then(r => {{
    if (r.status === 200 && !e.request.url.includes(".mp4") && new URL(e.request.url).origin === location.origin) {{
      const copia = r.clone(); caches.open(VERSION).then(c => c.put(e.request, copia));
    }}
    return r;
  }}).catch(() => caches.match(e.request, {{ignoreSearch: true}}).then(r => r || caches.match("./index.html"))));
}});
"""
(R / "sw.js").write_text(sw, encoding="utf-8")
print("sw.js generado", VERSION, len(incluir), "archivos")
