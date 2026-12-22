"""Genera index.html a partir de los textos de contenido/.
Uso (desde la raíz del repositorio):  pip install markdown && python3 fuentes/build.py

contenido/
  hilo.md                      pestaña «Hilo conductor»
  organizacion.md              materiales y decisiones (dentro de «Hilo conductor»)
  buenos-dias/intro.md + una por etapa (# = semana, ## = día)
  escuela/grados.md (los tres grados) + intro.md + una por etapa
  estandarte/intro.md + una por etapa
"""
import re, html, pathlib, sys, markdown
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from enlaces import enlazar_html

R = pathlib.Path(__file__).resolve().parent.parent
C = R / "contenido"

def semanas_color(h):
    """Tablas cuya primera columna es «Semana»: cada fila con el color de su semana y la semana en un renglón."""
    def tabla(m):
        t = m.group(0)
        if not re.search(r"<th[^>]*>\s*Semana\s*</th>", t):
            return t
        n = [0]
        def fila(f):
            n[0] += 1
            return f'<tr class="w{n[0]}">'
        cuerpo = t.split("<tbody>", 1)
        if len(cuerpo) == 2:
            cuerpo[1] = re.sub(r"<tr>", fila, cuerpo[1])
            cuerpo[1] = re.sub(r'(<tr class="w\d">\s*<td>)(.*?)(</td>)', r'\1<span class="sem">\2</span>\3', cuerpo[1])
            t = "<tbody>".join(cuerpo)
        return t.replace("<table>", '<table class="t-semanas">', 1)
    return re.sub(r"<table>.*?</table>", tabla, h, flags=re.S)

def md(texto, etapa=None, enlaces=True):
    h = markdown.markdown(texto, extensions=["tables", "sane_lists"])
    if enlaces:
        h = enlazar_html(h, etapa)
    h = semanas_color(h)
    h = re.sub(r"<table(\s[^>]*)?>", lambda m: '<div class="tabla">' + m.group(0), h).replace("</table>", "</table></div>")
    h = h.replace("<li>[ ] ", '<li class="tarea">')
    return h

def reproductor(tipo, titulo, pie=""):
    return (f'<figure class="video"><video controls playsinline preload="none" poster="img/portada-video-{tipo}.jpg" aria-label="{html.escape(titulo)}">'
            f'<source src="video/escuela-magia-{tipo}.mp4" type="video/mp4"></video>'
            f'<figcaption><strong>{html.escape(titulo)}</strong>{html.escape(pie)}</figcaption></figure>')

def con_video(h):
    """En los Buenos días, el párrafo que enlaza el vídeo de presentación lleva debajo el reproductor."""
    return re.sub(r'(<p>(?:(?!</p>).)*video/escuela-magia-alumnado\.mp4.*?</p>)',
                  lambda m: m.group(1) + reproductor("alumnado", "Vídeo de presentación", "Pulsa para verlo; se puede poner a pantalla completa."), h, count=1, flags=re.S)

def leer(p):
    return (C / p).read_text(encoding="utf-8")

DIAS_SLUG = {"Lunes": "lunes", "Martes": "martes", "Miércoles": "miercoles", "Jueves": "jueves", "Viernes": "viernes"}
FECHAS_SEMANA = {1: "11 – 15 ene", 2: "18 – 22 ene", 3: "25 – 28 ene"}
INICIO = '<p class="rito"><strong>Inicio.</strong> En el nombre del Padre, del Hijo y del Espíritu Santo. Amén.</p>'
FINAL = ('<p class="rito"><strong>Para terminar.</strong> Ave María (Dios te salve, María…).<br>'
         'María Auxiliadora de los cristianos, ruega por nosotros.<br>En el nombre del Padre, del Hijo y del Espíritu Santo. Amén.</p>')

def descargas(etapa, nombre, clase="dl"):
    w = f"descargas/{etapa}/word/BBDD_DonBosco_{etapa}_{nombre}.docx"
    p = f"descargas/{etapa}/pdf/BBDD_DonBosco_{etapa}_{nombre}.pdf"
    return f'<span class="{clase}"><a href="{w}" download>Word</a><a href="{p}" download>PDF</a></span>'

def buenos_dias(texto, etapa, nombre_etapa):
    """# Semana → bloque con color; ## Día → tarjeta con inicio, contenido y final, y descargas."""
    partes = re.split(r"^# (.+)$", texto, flags=re.M)
    salida = (f'<div class="dlbar"><div><strong>Buenos días de {html.escape(nombre_etapa)} en papel</strong>'
              f'<small>Con el formato de los de Adviento. Cada día empieza en página nueva. También hay un documento por semana y otro por día.</small></div>'
              f'{descargas(etapa, "completo", "dl big")}</div>')
    salida += md(partes[0])
    cal = '<p class="cal-t">Calendario</p><div class="cal"><div class="cal-h"><span>L</span><span>M</span><span>X</span><span>J</span><span>V</span></div>'
    bloques = ""
    for n, i in enumerate(range(1, len(partes), 2), 1):
        titulo = partes[i].strip()
        nombre_sem = titulo.split("·", 1)[-1].strip()
        dias = re.split(r"^## (.+)$", partes[i + 1], flags=re.M)
        cal += f'<div class="cal-w w{n}"><span class="cal-n">{n}ª</span>'
        tarjetas = ""
        for j in range(1, len(dias), 2):
            trozos = [t.strip() for t in dias[j].split("·")]
            dia, tipo, nombre = (trozos + ["", ""])[:3]
            nom_dia, num = dia.split()
            ident = f"{etapa}-{num}"
            cal += f'<a class="cal-d" href="#buenos-dias/{etapa}/{num}"><b>{num}</b><span>{html.escape(nombre)}</span></a>'
            tarjetas += (f'<article class="day" id="{ident}"><header><span class="when">{html.escape(dia)} ene</span>'
                         f'<span class="what">{html.escape(tipo)} · {html.escape(nombre)}</span>'
                         f'{descargas(etapa, f"s{n}_{DIAS_SLUG[nom_dia]}-{num}-ene", "dl sm")}</header>'
                         f'<div class="prose">{INICIO}{con_video(md(dias[j + 1], etapa))}{FINAL}</div></article>')
        if n == 3:
            cal += '<span class="cal-d fiesta"><b>29</b><span>Fiesta de Don Bosco</span></span>'
        cal += '</div>'
        bloques += (f'<section class="block w{n}"><div class="blockhead"><div><p class="eyebrow">{n}ª semana · {FECHAS_SEMANA[n]}</p>'
                    f'<h3>{html.escape(nombre_sem)}</h3></div>{descargas(etapa, f"semana{n}")}</div><div class="days">{tarjetas}</div></section>')
    return salida + cal + '</div>' + bloques

PESTANAS = [
    ("hilo", "Hilo conductor", None, None),
    ("buenos-dias", "Parte 1 · Buenos días", "buenos-dias", [
        ("infantil", "Infantil"), ("primaria-1-3", "Primaria 1º-3º"), ("primaria-4-6", "Primaria 4º-6º"),
        ("eso", "ESO"), ("bach-ccff", "Bachillerato y CCFF")]),
    ("escuela", "Parte 2 · Escuela de magia", "escuela", [
        ("infantil", "Infantil"), ("primaria", "Primaria"), ("eso", "ESO"),
        ("bachillerato", "Bachillerato"), ("ccff", "CCFF")]),
    ("estandarte", "Parte 3 · Estandarte", "estandarte", [
        ("infantil", "Infantil"), ("primaria", "Primaria"), ("eso", "ESO"), ("bach-ccff", "Bachillerato y CCFF")]),
    ("recursos", "Recursos", None, None),
]

# Tarjetas de la pestaña Recursos: (color, icono, título, para quién, descripción, enlace, texto del botón)
PROFES = [
    ("rosa", "▶️", "Vídeo para el profesorado", "Claustro y tutores",
     "La campaña explicada en dos minutos: las tres partes, las fechas clave y dónde está cada material.",
     "video/escuela-magia-profesorado.mp4", "Ver vídeo"),
    ("azul", "🎬", "Película «Don Bosco» (2004)", "Profesorado · ESO, Bachillerato y CCFF",
     "La película en castellano, su guía didáctica con 50 propuestas y las escenas clave con los minutos.",
     "recursos/profesorado.html", "Ver película y guía"),
    ("verde", "🧑‍🏫", "Ficha de la tutoría del viernes 15", "Profesorado de ESO, Bachillerato y CCFF",
     "La hora paso a paso, categorías, ideas y herramientas gratuitas para preparar lo del día 22.",
     "recursos/estandarte.html#tutoria", "Abrir ficha"),
    ("rosa", "🎨", "Guía del estandarte para Plástica", "Profesorado de Educación Artística y EPVA",
     "Dos sesiones para completar el estandarte en Plástica: una hoja para Primaria y otra para ESO.",
     "recursos/estandarte.html#plastica", "Abrir guía"),
    ("amarillo", "🚩", "Guía del estandarte para tutores", "Tutores de Primaria a CCFF",
     "Cómo se dibuja, se vota el lunes 25, se amplía a A3 y se prepara para el pasacalles.",
     "recursos/estandarte.html#guia", "Abrir guía"),
]

RECURSOS = [
    ("rosa", "▶️", "Vídeo de presentación", "Todas las etapas · lunes 11",
     "Quién era Juanito Bosco y qué vamos a hacer estas tres semanas, en poco más de un minuto.",
     "video/escuela-magia-alumnado.mp4", "Ver vídeo"),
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
    ("amarillo", "🚩", "Plantilla del estandarte", "Todo el colegio",
     "Hoja A4 para dibujar el estandarte de la clase, banderitas para colorear de Infantil y guía para los tutores: votación, ampliar a A3 e imprimir.",
     "recursos/estandarte.html#plantilla", "Abrir estandarte"),
    ("verde", "🖼️", "Láminas de la vida de Don Bosco", "Buenos días de Infantil y Primaria",
     "Trece láminas a color, una por episodio (de Mamá Margarita a Laura Vicuña), en A3 para enseñarlas mientras se cuenta la historia.",
     "recursos/laminas-vida.html", "Abrir láminas"),
    ("amarillo", "📖", "Cuentos ilustrados de Infantil", "Buenos días de Infantil",
     "Once cuentos ilustrados de la vida de Don Bosco, preparados por el profesorado de Infantil. Cada uno está enlazado en su día.",
     "#buenos-dias/infantil", "Ver en los Buenos días"),
    ("rosa", "🖍️", "Láminas para colorear", "Infantil y Primaria",
     "Nueve láminas: Don Bosco mago, la cuerda floja, el sueño, Mamá Margarita, el Oratorio, Domingo Savio, Laura Vicuña…",
     "recursos/laminas.html", "Abrir láminas"),
]

DECO = [
    ("azul", "🪧", "Carteles de pasillo", "Espacios comunes",
     "Cuatro carteles de 100 × 40 cm: el lema y uno por semana con la vida de Don Bosco. PDF para imprenta y en hojas A3 para imprimir en el cole.",
     "recursos/carteles.html", "Abrir carteles"),
    ("verde", "🕰️", "Línea del tiempo de Don Bosco", "Recibidor",
     "De 1815 a hoy en hojas A4 que se unen en una sola línea. Se completa cada lunes con los hitos de la semana.",
     "recursos/linea-tiempo.html", "Abrir línea del tiempo"),
    ("rosa", "🎩", "Carteles A3 de Don Bosco mago", "Clases y pasillos",
     "Varios carteles A3 con la nueva estética para que cada profesor elija el suyo.",
     "recursos/carteles-mago.html", "Abrir carteles"),
    ("amarillo", "🪄", "Accesorios de mago en A3", "Pórtico, puertas y pasillos",
     "Los accesorios del mural (chistera, varita, pañuelos, cartas, monedas y estrellas), uno por A3 para recortar y pegar.",
     "recursos/accesorios.html", "Abrir accesorios"),
]

FAMILIAS = [
    ("azul", "✉️", "Carta a las familias", "Una por etapa",
     "Qué vamos a hacer, las fechas para apuntar y cómo ayudar en casa. Para enviar por la plataforma o imprimir.",
     "recursos/familias.html#infantil", "Abrir cartas"),
    ("amarillo", "🏠", "La magia en familia", "Para casa · Infantil y Primaria",
     "Un reto en familia por semana, un truco para aprender juntos y una oración.",
     "recursos/familias.html#casa", "Abrir hoja"),
    ("verde", "💬", "Una conversación con truco", "Para casa · ESO, Bachillerato y CCFF",
     "Una pregunta por semana para hablar en familia y una película para ver juntos.",
     "recursos/familias.html#casa-mayores", "Abrir hoja"),
]
REDES = [
    ("rosa", "📱", "Publicaciones e historias", "Instagram y Facebook",
     "Lanzamiento, una por semana, la graduación y la fiesta, en formato publicación e historia, con el texto propuesto.",
     "recursos/redes.html", "Abrir imágenes"),
]

def tj(lista):
    return "".join(
        f'<a class="recurso {c}" href="{u}"><span class="r-icono" aria-hidden="true">{i}</span>'
        f'<span class="r-para">{html.escape(para)}</span><strong>{html.escape(t)}</strong>'
        f'<span class="r-desc">{html.escape(d)}</span><span class="r-boton">{html.escape(b)} →</span></a>'
        for c, i, t, para, d, u, b in lista)

def recursos():
    tarjetas = "".join(
        f'<a class="recurso {c}" href="{u}"><span class="r-icono" aria-hidden="true">{i}</span>'
        f'<span class="r-para">{html.escape(para)}</span><strong>{html.escape(t)}</strong>'
        f'<span class="r-desc">{html.escape(d)}</span><span class="r-boton">{html.escape(b)} →</span></a>'
        for c, i, t, para, d, u, b in RECURSOS)
    deco = "".join(
        f'<a class="recurso {c}" href="{u}"><span class="r-icono" aria-hidden="true">{i}</span>'
        f'<span class="r-para">{html.escape(para)}</span><strong>{html.escape(t)}</strong>'
        f'<span class="r-desc">{html.escape(d)}</span><span class="r-boton">{html.escape(b)} →</span></a>'
        for c, i, t, para, d, u, b in DECO)
    profes = "".join(
        f'<a class="recurso {c}" href="{u}"><span class="r-icono" aria-hidden="true">{i}</span>'
        f'<span class="r-para">{html.escape(para)}</span><strong>{html.escape(t)}</strong>'
        f'<span class="r-desc">{html.escape(d)}</span><span class="r-boton">{html.escape(b)} →</span></a>'
        for c, i, t, para, d, u, b in PROFES)
    return (f'<section class="tarjeta mascota-recursos"><img src="img/donbosco-mago-400.png" alt="Don Bosco mago"><div>{md(leer("recursos.md"), enlaces=False)}</div></section>'
            f'<h2 class="rec-titulo" id="alumnado">Alumnado</h2><div class="recursos">{tarjetas}</div>'
            f'<h2 class="rec-titulo" id="profesorado">Profesorado</h2><div class="recursos">{profes}</div>'
            f'<h2 class="rec-titulo" id="decoracion">Decoración</h2><div class="recursos">{deco}</div>'
            f'<h2 class="rec-titulo" id="familias">Familias</h2><div class="recursos">{tj(FAMILIAS)}</div>'
            f'<h2 class="rec-titulo" id="redes">Redes sociales</h2><div class="recursos">{tj(REDES)}</div>')


TIPOS = {"bbdd": ("BBDD", "Buenos días: cada mañana en clase"), "magia": ("Magia", "Escuela de magia: trucos, sellos, visitas"),
         "estandarte": ("Estandarte", "Dibujo, votación y ampliación"), "deco": ("Deco", "Decoración del cole"),
         "fiesta": ("Fiesta", "Fiesta de Don Bosco"), "equipo": ("Equipo", "Equipo de Pastoral")}

def calendario():
    """Calendario de organización a partir de contenido/calendario.md."""
    texto = re.sub(r"<!--.*?-->", "", leer("calendario.md"), flags=re.S)
    dias = {}
    for bloque in re.split(r"^# ", texto, flags=re.M)[1:]:
        cab, *lineas = bloque.strip().split("\n")
        items = []
        for l in lineas:
            m = re.match(r"-\s*(\w+)\s*\|\s*(.+)", l.strip())
            if m:
                items.append((m.group(1), m.group(2)))
        dias[cab.split("·")[0].strip()] = (cab.split("·")[1].strip() if "·" in cab else "", items)
    def chips(items):
        return "".join(f'<li class="oc-{t}"><b class="oc-et">{TIPOS[t][0]}</b> {html.escape(x)}</li>' for t, x in items)
    out = '<h2>Calendario para organizarnos</h2><div class="org-leyenda">' + "".join(
        f'<span class="oc-{k}"><b>{v[0]}</b> = {v[1]}</span>' for k, v in TIPOS.items() if k in ("bbdd", "magia", "estandarte", "deco")) + '</div>'
    out += '<div class="org-previo">'
    for k in ("antes",):
        if k in dias:
            out += f'<div class="org-bloque"><h3>{html.escape(dias[k][0])}</h3><ul>{chips(dias[k][1])}</ul></div>'
    out += '</div><div class="org-cal"><div class="org-h"><span></span><span>Lunes</span><span>Martes</span><span>Miércoles</span><span>Jueves</span><span>Viernes</span></div>'
    nombres = ["lun", "mar", "mié", "jue", "vie"]
    for n, inicio in ((1, 11), (2, 18), (3, 25)):
        out += f'<div class="org-w w{n}"><span class="org-n">{n}ª<small>semana</small></span>'
        for d in range(inicio, inicio + 5):
            items = dias.get(str(d), ("", []))[1]
            cls = " fiesta" if d == 29 else ""
            out += (f'<div class="org-d{cls}"><b><small>{nombres[d - inicio]}</small> {d}</b>'
                    f'<ul>{chips(items)}</ul></div>')
        out += '</div>'
    return out + '</div>'


nav, paneles = [], []
for clave, nombre, carpeta, etapas in PESTANAS:
    nav.append(f'<a href="#{clave}" data-tab="{clave}">{html.escape(nombre)}</a>')
    if clave == "recursos":
        cuerpo = recursos()
    elif carpeta is None:
        secciones = re.split(r"^## ", leer("hilo.md"), flags=re.M)[1:]
        org, pend = leer("organizacion.md").split("<!-- corte -->")
        def plegable(titulo, cuerpo_html, abierto=False, extra=""):
            return (f'<details class="tarjeta plegable{extra}"{" open" if abierto else ""}><summary>{html.escape(titulo)}</summary>'
                    f'<div class="plegable-c">{cuerpo_html}</div></details>')
        cuerpo = ('<section class="tarjeta videos"><h2>La campaña en vídeo</h2><div class="videos-g">'
                  + reproductor("profesorado", "Para el profesorado", "Las tres partes, las fechas clave y dónde está todo (2 min).")
                  + reproductor("alumnado", "Para el alumnado", "Para ponerlo en clase el lunes 11 (poco más de 1 min).") + '</div></section>')
        cuerpo += "".join(plegable(sec.split("\n", 1)[0].strip(), md(sec.split("\n", 1)[1], enlaces=(i != 0)), i == 0) for i, sec in enumerate(secciones))
        cuerpo += plegable("Calendario para organizarnos", calendario().replace("<h2>Calendario para organizarnos</h2>", ""), extra=" org")
        cuerpo += plegable("Materiales: índice de Recursos", md(org, enlaces=False))
    else:
        sub = "".join(f'<a href="#{clave}/{e}" data-sub="{e}">{html.escape(n)}</a>' for e, n in etapas)
        cont = ""
        for e, n in etapas:
            t = leer(f"{carpeta}/{e}.md")
            t = re.sub(r"^### .+\n", "", t, count=1)  # el título ya va en la subpestaña
            cuerpo_e = buenos_dias(t, e, n) if carpeta == "buenos-dias" else md(t, e)
            if carpeta == "buenos-dias":
                cont += f'<div class="subpanel" data-sub="{e}">{cuerpo_e}</div>'
            else:
                cont += f'<div class="subpanel" data-sub="{e}"><section class="tarjeta"><h2>{html.escape(n)}</h2>{cuerpo_e}</section></div>'
        grados = (f'<details class="tarjeta plegable" open><summary>Los tres grados</summary><div class="plegable-c">{md(leer(carpeta + "/grados.md"))}</div></details>'
                  if carpeta == "escuela" else "")
        cuerpo = (f'{grados}<details class="tarjeta intro"><summary>Cómo funciona esta parte</summary>{md(leer(carpeta + "/intro.md"))}</details>'
                  f'<nav class="etapas">{sub}</nav>{cont}')
    paneles.append(f'<div class="panel" id="panel-{clave}"><h1 class="titulo-parte">{html.escape(nombre)}</h1>{cuerpo}</div>')

plantilla = (R / "fuentes" / "plantilla.html").read_text(encoding="utf-8")
out = plantilla.replace("{{NAV}}", "\n".join(nav)).replace("{{PANELES}}", "\n".join(paneles))
(R / "index.html").write_text(out, encoding="utf-8")
print("index.html generado")

import runpy
runpy.run_path(str(R / "fuentes" / "generar_sw.py"))
