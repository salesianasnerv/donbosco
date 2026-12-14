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
    ("recursos", "Recursos", None, None),
]

# Tarjetas de la pestaña Recursos: (color, icono, título, para quién, descripción, enlace, texto del botón)
RECURSOS = [
    ("amarillo", "🪪", "Carnet de aprendiz de mago", "Infantil",
     "Tamaño tarjeta, 8 por A4, con anverso y reverso: se dibujan a sí mismos, su nombre de mago y tres sellos, uno por semana.",
     "recursos/carnets.html?tipo=aprendiz", "Abrir carnets"),
    ("azul", "🎩", "Carnet de mago", "Primaria",
     "El mismo formato, con los retos de los magos en el reverso. Lo firma «Don Bosco» el jueves 28.",
     "recursos/carnets.html?tipo=mago", "Abrir carnets"),
    ("rosa", "📜", "Diploma de maestro de magos", "ESO, Bachillerato y CCFF",
     "A4 horizontal. Se puede imprimir en blanco o escribir la lista de nombres y sale uno por alumno o grupo.",
     "recursos/diploma.html", "Abrir diploma"),
    ("verde", "🪄", "Fichas de trucos", "Todas las etapas",
     "Doce fichas con material, pasos, el secreto y el mensaje de cada truco: magia, malabares, marionetas y los talleres de los ciclos.",
     "recursos/trucos.html", "Abrir fichas"),
    ("amarillo", "🏆", "Concurso «Abracadabra»", "Todo el colegio",
     "Bases para los tutores, etiquetas para pegar detrás de cada trabajo y hoja del jurado.",
     "recursos/concurso.html#bases", "Abrir concurso"),
    ("azul", "🧑‍🏫", "Ficha de la tutoría del viernes 15", "Profesorado de ESO, Bachillerato y CCFF",
     "La hora paso a paso, categorías, ideas y herramientas gratuitas para preparar lo del día 22.",
     "recursos/concurso.html#tutoria", "Abrir ficha"),
    ("rosa", "🖍️", "Láminas para colorear", "Infantil y Primaria",
     "Don Bosco mago y Juanito saltimbanqui, para colorear en clase o presentar al concurso.",
     "recursos/laminas.html", "Abrir láminas"),
]

def recursos():
    tarjetas = "".join(
        f'<a class="recurso {c}" href="{u}"><span class="r-icono" aria-hidden="true">{i}</span>'
        f'<span class="r-para">{html.escape(para)}</span><strong>{html.escape(t)}</strong>'
        f'<span class="r-desc">{html.escape(d)}</span><span class="r-boton">{html.escape(b)} →</span></a>'
        for c, i, t, para, d, u, b in RECURSOS)
    return f'<section class="tarjeta">{md(leer("recursos.md"))}<div class="recursos">{tarjetas}</div></section>'


nav, paneles = [], []
for clave, nombre, carpeta, etapas in PESTANAS:
    nav.append(f'<a href="#{clave}" data-tab="{clave}">{html.escape(nombre)}</a>')
    if clave == "recursos":
        cuerpo = recursos()
    elif carpeta is None:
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

import runpy
runpy.run_path(str(R / "fuentes" / "generar_sw.py"))
