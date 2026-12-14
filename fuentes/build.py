"""Genera index.html a partir de planteamiento/planteamiento.md.
Uso: python3 fuentes/build.py   (desde la raíz del repositorio)
Requiere: pip install markdown
"""
import re, html, pathlib, markdown

RAIZ = pathlib.Path(__file__).resolve().parent.parent
md = (RAIZ / "planteamiento" / "planteamiento.md").read_text(encoding="utf-8")

# Quitar título y línea de autor del documento (la web tiene su propia cabecera)
lineas = md.splitlines()
lineas = [l for l in lineas if not l.startswith("# ")]
lineas = [l for l in lineas if not re.match(r"^[A-Z][a-z]{2} \d{1,2}, \d{4} ·", l)]
md = "\n".join(lineas)

cuerpo = markdown.markdown(md, extensions=["tables", "sane_lists"])
cuerpo = cuerpo.replace("<table>", '<div class="tabla"><table>').replace("</table>", "</table></div>")
# casillas de tareas
cuerpo = cuerpo.replace("<li>[ ] ", '<li class="tarea">').replace("<li>[x] ", '<li class="tarea hecha">')

def slug(t):
    t = re.sub(r"<[^>]+>", "", t).lower()
    t = re.sub(r"[^a-z0-9áéíóúñü]+", "-", t).strip("-")
    return t

# Partir en secciones por h2
partes = re.split(r"(<h2>.*?</h2>)", cuerpo)
secciones, nav = [], []
intro = partes[0]
for i in range(1, len(partes), 2):
    titulo = re.sub(r"<[^>]+>", "", partes[i][4:-5])
    s = slug(titulo)
    corto = titulo.split("·")[-1].strip() if "·" in titulo else titulo
    nav.append(f'<a href="#{s}">{html.escape(corto)}</a>')
    secciones.append(f'<section id="{s}" class="tarjeta"><h2>{html.escape(titulo)}</h2>{partes[i+1]}</section>')

plantilla = (RAIZ / "fuentes" / "plantilla.html").read_text(encoding="utf-8")
salida = plantilla.replace("{{NAV}}", "\n".join(nav)).replace("{{SECCIONES}}", intro + "\n".join(secciones))
(RAIZ / "index.html").write_text(salida, encoding="utf-8")
print("index.html generado:", len(secciones), "secciones")
