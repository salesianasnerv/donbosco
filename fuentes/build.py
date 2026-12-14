"""Genera index.html a partir de los textos de contenido/.
Uso (desde la raíz del repositorio):  pip install markdown && python3 fuentes/build.py

contenido/
  hilo.md                      pestaña «Hilo conductor»
  organizacion.md              materiales y decisiones (dentro de «Hilo conductor»)
  buenos-dias/intro.md + una por etapa (# = semana, ## = día)
  escuela/intro.md + una por etapa
  abracadabra/intro.md + una por etapa
"""
import re, html, pathlib, markdown

R = pathlib.Path(__file__).resolve().parent.parent
C = R / "contenido"

def md(texto):
    h = markdown.markdown(texto, extensions=["tables", "sane_lists"])
    h = h.replace("<table>", '<div class="tabla"><table>').replace("</table>", "</table></div>")
    h = h.replace("<li>[ ] ", '<li class="tarea">')
    return h

def leer(p):
    return (C / p).read_text(encoding="utf-8")

def buenos_dias(texto):
    """# Semana → bloque; ## Día → tarjeta desplegable."""
    partes = re.split(r"^# (.+)$", texto, flags=re.M)
    salida = md(partes[0])
    for i in range(1, len(partes), 2):
        salida += f'<h3 class="semana">{html.escape(partes[i].strip())}</h3>'
        dias = re.split(r"^## (.+)$", partes[i + 1], flags=re.M)
        for j in range(1, len(dias), 2):
            titulo = dias[j].strip()
            trozos = [t.strip() for t in titulo.split("·")]
            dia, tipo, nombre = (trozos + ["", ""])[:3]
            salida += (f'<details class="dia"><summary><span class="fecha">{html.escape(dia)}</span>'
                       f'<span class="tipo">{html.escape(tipo)}</span><span class="nombre">{html.escape(nombre)}</span></summary>'
                       f'<div class="cuerpo">{md(dias[j + 1])}</div></details>')
    return salida

PESTANAS = [
    ("hilo", "Hilo conductor", None, None),
    ("buenos-dias", "Parte 1 · Buenos días", "buenos-dias", [
        ("infantil", "Infantil"), ("primaria-1-3", "Primaria 1º-3º"), ("primaria-4-6", "Primaria 4º-6º"),
        ("eso", "ESO"), ("bach-ccff", "Bachillerato y CCFF")]),
    ("escuela", "Parte 2 · Escuela de magia", "escuela", [
        ("infantil", "Infantil"), ("primaria", "Primaria"), ("eso", "ESO"),
        ("bachillerato", "Bachillerato"), ("ccff", "CCFF")]),
    ("abracadabra", "Parte 3 · Abracadabra", "abracadabra", [
        ("infantil", "Infantil"), ("primaria", "Primaria"), ("eso", "ESO"), ("bach-ccff", "Bachillerato y CCFF")]),
]

nav, paneles = [], []
for clave, nombre, carpeta, etapas in PESTANAS:
    nav.append(f'<a href="#{clave}" data-tab="{clave}">{html.escape(nombre)}</a>')
    if carpeta is None:
        cuerpo = (f'<section class="tarjeta">{md(leer("hilo.md"))}</section>'
                  f'<section class="tarjeta"><h2>Organización y materiales</h2>{md(leer("organizacion.md"))}</section>')
    else:
        sub = "".join(f'<a href="#{clave}/{e}" data-sub="{e}">{html.escape(n)}</a>' for e, n in etapas)
        cont = ""
        for e, n in etapas:
            t = leer(f"{carpeta}/{e}.md")
            t = re.sub(r"^### .+\n", "", t, count=1)  # el título ya va en la subpestaña
            cuerpo_e = buenos_dias(t) if carpeta == "buenos-dias" else md(t)
            cont += f'<div class="subpanel" data-sub="{e}"><h2>{html.escape(n)}</h2>{cuerpo_e}</div>'
        cuerpo = (f'<details class="tarjeta intro"><summary>Cómo funciona esta parte</summary>{md(leer(carpeta + "/intro.md"))}</details>'
                  f'<nav class="etapas">{sub}</nav><section class="tarjeta">{cont}</section>')
    paneles.append(f'<div class="panel" id="panel-{clave}"><h1 class="titulo-parte">{html.escape(nombre)}</h1>{cuerpo}</div>')

plantilla = (R / "fuentes" / "plantilla.html").read_text(encoding="utf-8")
out = plantilla.replace("{{NAV}}", "\n".join(nav)).replace("{{PANELES}}", "\n".join(paneles))
(R / "index.html").write_text(out, encoding="utf-8")
print("index.html generado")
