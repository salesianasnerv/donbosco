"""Genera los Buenos días en Word (y PDF con LibreOffice) con el mismo formato que los de Adviento «Presente».
Uso (desde la raíz):  pip install python-docx markdown && python3 fuentes/generar_bbdd.py [--sin-pdf]
Salida: descargas/<etapa>/word/*.docx y descargas/<etapa>/pdf/*.pdf
  BBDD_DonBosco_<etapa>_completo · _semana1..3 · _s1_lunes-11-ene ...
Base de estilos: fuentes/base-bbdd-adviento.docx (un Word de Adviento: membrete «Aquí y ahora», Fira Sans y estilos propios).
"""
import copy, re, sys, subprocess, pathlib, shutil
from concurrent.futures import ThreadPoolExecutor
import docx
import docx.opc.constants, docx.oxml, docx.oxml.ns, docx.shared
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from enlaces import trozos, WEB
from docx.shared import Mm

R = pathlib.Path(__file__).resolve().parent.parent
BASE = R / "fuentes" / "base-bbdd-adviento.docx"
MASCOTA = R / "img" / "donbosco-mago-400.png"
ETAPAS = [("infantil", "Infantil"), ("primaria-1-3", "Primaria 1º-3º"), ("primaria-4-6", "Primaria 4º-6º"),
          ("eso", "ESO"), ("bach-ccff", "Bachillerato y CCFF")]
SEMANAS = {1: "11 – 15 ENE", 2: "18 – 22 ENE", 3: "25 – 28 ENE"}
INICIO = "En el nombre del Padre, del Hijo y del Espíritu Santo. Amén."
FINAL = ["Ave María (Dios te salve, María…).", "María Auxiliadora de los cristianos, ruega por nosotros.",
         "En el nombre del Padre, del Hijo y del Espíritu Santo. Amén."]
# Palabra de cada semana (la del lunes) para la portada de semana
PALABRA = {1: ("«Habla, Señor, que tu siervo escucha»", "1 Sam 3, 10"),
           2: ("«Que nadie te desprecie por tu juventud»", "1 Tim 4, 12"),
           3: ("«Dejad que los niños se acerquen a mí»", "Mc 10, 14")}
RENOMBRA = {"Rezamos": "Oración", "Para pensar": "Para pensar", "Hablamos": "Para hablar"}
DIAS = {"Lunes": "lunes", "Martes": "martes", "Miércoles": "miercoles", "Jueves": "jueves", "Viernes": "viernes"}

# ---------- prototipos tomados del Word de Adviento ----------
_base = docx.Document(BASE)
P = _base.paragraphs
def _buscar(estilo, desde=0, texto=None):
    for i, p in enumerate(P[desde:], desde):
        if p.style.name == estilo and (texto is None or p.text.startswith(texto)):
            return i
    raise ValueError(estilo)
i_h2 = _buscar("Heading 2")
PROTO = {
    "antetitulo": P[_buscar("Antetítulo")], "h1": P[_buscar("Heading 1")],
    "pal_label": P[2], "pal_cita": P[3], "reto": P[_buscar("Oración inicial y final", 0, "RETO")],
    "h2": P[i_h2], "inicio": P[_buscar("Oración inicial y final", i_h2, "Inicio")],
    "apartado": P[_buscar("Apartado del recurso", i_h2)], "cuerpo": P[_buscar("Cuerpo de recurso", i_h2)],
    "lista": P[_buscar("Lista de recurso", i_h2)], "final": P[_buscar("Oración inicial y final", i_h2, "Para terminar")],
}
REF_LABEL = PROTO["inicio"].runs[0]._r           # «Inicio  » en azul y negrita
REF_H2_SUB = PROTO["h2"].runs[1]._r              # subtítulo gris del día

def nuevo_doc(pie):
    d = docx.Document(BASE)
    body = d.element.body
    for el in list(body):
        if not el.tag.endswith("sectPr"):
            body.remove(el)
    for f in d.sections[0].footer.paragraphs:
        for r in f.runs:
            if "PRESENTE" in r.text:
                r.text = pie + "   |   "
    return d

def _limpiar(pp):
    for r in pp.findall(".//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}r"):
        r.getparent().remove(r)
    for h in pp.findall(".//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}hyperlink"):
        h.getparent().remove(h)

def _run(p, texto, plantilla=None, bold=None, italic=None):
    r = p.add_run(texto)
    if plantilla is not None:
        rpr = plantilla.find("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}rPr")
        if rpr is not None:
            r._r.insert(0, copy.deepcopy(rpr))
    if bold is not None: r.bold = bold
    if italic is not None: r.italic = italic
    return r

def parrafo(d, tipo, salto=None):
    el = copy.deepcopy(PROTO[tipo]._p)
    _limpiar(el)
    d.element.body.insert(len(d.element.body) - 1, el)
    p = docx.text.paragraph.Paragraph(el, d._body)
    if salto is not None:
        p.paragraph_format.page_break_before = salto
    return p

ETAPA_ACTUAL = None

def _hipervinculo(p, texto, url, base_rpr=None, bold=None, italic=None):
    """Run con enlace (azul subrayado) a la web de recursos."""
    rid = p.part.relate_to(url, docx.opc.constants.RELATIONSHIP_TYPE.HYPERLINK, is_external=True)
    h = docx.oxml.OxmlElement("w:hyperlink"); h.set(docx.oxml.ns.qn("r:id"), rid)
    r = _run(p, texto, base_rpr, bold=bold, italic=italic)
    r.font.color.rgb = docx.shared.RGBColor(0x22, 0x70, 0x8C); r.font.underline = True
    r._r.getparent().remove(r._r); h.append(r._r); p._p.append(h)

def _texto(p, texto, base_rpr=None, bold=None, italic=None):
    # Primero los enlaces escritos a mano, [texto](url); en el resto, los automáticos de enlaces.py
    for parte in re.split(r"(\[[^\]]+\]\([^)]+\))", texto):
        m = re.fullmatch(r"\[([^\]]+)\]\(([^)]+)\)", parte)
        if m:
            url = m.group(2)
            _hipervinculo(p, m.group(1), url if url.startswith("http") else WEB + url, base_rpr, bold, italic)
            continue
        for t, u in trozos(parte, ETAPA_ACTUAL):
            if u: _hipervinculo(p, t, WEB + u, base_rpr, bold, italic)
            else: _run(p, t, base_rpr, bold=bold, italic=italic)

def inline(p, texto, base_rpr=None):
    """**negrita** y *cursiva* dentro de un párrafo, con enlaces a los recursos."""
    for trozo in re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*)", texto):
        if not trozo: continue
        if trozo.startswith("**"): _run(p, trozo[2:-2], base_rpr, bold=True)
        elif trozo.startswith("*"): _texto(p, trozo[1:-1], base_rpr, italic=True)
        else: _texto(p, trozo, base_rpr)

# Colores de cada semana (borde, fondo, texto de la etiqueta), como en la web
COLOR_SEMANA = {1: ("3490B0", "E8F3F7", "22708C"), 2: ("B6BC00", "F4F5DC", "737800"), 3: ("EE712A", "FDEDE3", "C4531A")}

def semana_de(fecha):
    n = int(re.search(r"\d+", fecha).group(0))
    return 1 if n <= 15 else 2 if n <= 22 else 3

def tenir(d, desde, semana):
    """Cambia el azul de la plantilla por el color de la semana en los elementos añadidos desde «desde»."""
    if semana == 1: return
    borde, fondo, texto = COLOR_SEMANA[semana]
    W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    for el in list(d.element.body)[desde:]:
        for e in el.iter():
            for atr in ("val", "color", "fill"):
                v = e.get(W + atr)
                if v is None: continue
                v2 = {"22708C": texto, "3490B0": borde, "E8F3F7": fondo}.get(v.upper())
                if v2 and (e.tag != W + "shd" or atr == "fill") and (atr != "val" or e.tag == W + "color"):
                    e.set(W + atr, v2)

def caja(d, etiqueta, lineas, semana=1):
    p = parrafo(d, "inicio" if etiqueta == "Inicio" else "final")
    borde, fondo, texto = COLOR_SEMANA[semana]
    W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    for e in p._p.iter(W + "left"):
        if e.getparent().tag == W + "pBdr": e.set(W + "color", borde)
    for e in p._p.iter(W + "shd"): e.set(W + "fill", fondo)
    r = _run(p, etiqueta + "  ", REF_LABEL)
    r.font.color.rgb = docx.shared.RGBColor.from_string(texto)
    for k, l in enumerate(lineas):
        r = _run(p, l)
        if k < len(lineas) - 1: r.add_break()

def mascota(d, ancho_mm):
    p = parrafo(d, "cuerpo")
    p.alignment = 1
    p.add_run().add_picture(str(MASCOTA), width=Mm(ancho_mm))

def leer(etapa):
    texto = (R / "contenido" / "buenos-dias" / f"{etapa}.md").read_text(encoding="utf-8")
    partes = re.split(r"^# (.+)$", texto, flags=re.M)
    intro = partes[0].strip()
    semanas = []
    for i in range(1, len(partes), 2):
        dias = re.split(r"^## (.+)$", partes[i + 1], flags=re.M)
        lista = [(dias[j].strip(), dias[j + 1].strip()) for j in range(1, len(dias), 2)]
        semanas.append((partes[i].strip(), lista))
    return intro, semanas

def portada_semana(d, n, titulo, salto):
    desde = len(d.element.body) - 1
    _portada_semana(d, n, titulo, salto)
    tenir(d, desde, n)

def _portada_semana(d, n, titulo, salto):
    nombre = titulo.split("·", 1)[-1].strip()
    p = parrafo(d, "antetitulo", salto); _run(p, f"{n}ª SEMANA  ·  {SEMANAS[n]}", PROTO["antetitulo"].runs[0]._r)
    p = parrafo(d, "h1"); _run(p, nombre, PROTO["h1"].runs[0]._r)
    p = parrafo(d, "pal_label"); _run(p, "PALABRA DE LA SEMANA", PROTO["pal_label"].runs[0]._r)
    cita, ref = PALABRA[n]
    p = parrafo(d, "pal_cita"); _run(p, cita, PROTO["pal_cita"].runs[0]._r)
    p = parrafo(d, "cuerpo"); _run(p, ref, PROTO["antetitulo"].runs[0]._r)
    mascota(d, 45)

def dia(d, cabecera, cuerpo, salto=True):
    trozos = [t.strip() for t in cabecera.split("·")]
    fecha, tipo, titulo = (trozos + ["", ""])[:3]
    desde = len(d.element.body) - 1
    p = parrafo(d, "h2", salto)
    _run(p, fecha + " ene", PROTO["h2"].runs[0]._r)
    _run(p, f"   {tipo} · {titulo}", REF_H2_SUB)
    caja(d, "Inicio", [INICIO], semana_de(fecha))
    for bloque in re.split(r"\n\s*\n", cuerpo):
        bloque = bloque.strip()
        if not bloque: continue
        lineas = bloque.splitlines()
        if all(l.lstrip().startswith(("- ", "* ")) for l in lineas):
            for l in lineas:
                inline(parrafo(d, "lista"), l.lstrip()[2:])
            continue
        m = re.match(r"\*\*([^*]+?)\*\*\s*(.*)", bloque, re.S)
        if m:
            etiqueta = m.group(1).rstrip(".:").strip()
            resto = m.group(2).strip()
            cita = re.match(r"^\(([^)]+)\)\.?\s*(.*)", resto, re.S)
            ap = parrafo(d, "apartado"); _run(ap, RENOMBRA.get(etiqueta, etiqueta), PROTO["apartado"].runs[0]._r)
            if cita:
                _run(ap, "   " + cita.group(1), REF_H2_SUB)
                resto = cita.group(2)
            if resto:
                inline(parrafo(d, "cuerpo"), " ".join(resto.split("\n")))
        else:
            inline(parrafo(d, "cuerpo"), " ".join(lineas))
    caja(d, "Para terminar", FINAL, semana_de(fecha))
    tenir(d, desde, semana_de(fecha))

def slug(cabecera):
    fecha = cabecera.split("·")[0].strip()
    nombre, num = fecha.split()
    return f"{DIAS[nombre]}-{num}-ene"

def guardar(d, carpeta, nombre, hacer_pdf):
    (carpeta / "word").mkdir(parents=True, exist_ok=True)
    ruta = carpeta / "word" / f"{nombre}.docx"
    d.save(ruta)
    return ruta

def main():
    hacer_pdf = "--sin-pdf" not in sys.argv
    todos = []
    for etapa, nombre_etapa in ETAPAS:
        carpeta = R / "descargas" / etapa
        if carpeta.exists(): shutil.rmtree(carpeta)
        global ETAPA_ACTUAL
        ETAPA_ACTUAL = etapa
        intro, semanas = leer(etapa)
        pie = f"Escuela de Magia de Don Bosco · Buenos días · {nombre_etapa}"
        # Completo
        d = nuevo_doc(pie)
        p = parrafo(d, "antetitulo"); _run(p, f"BUENOS DÍAS  ·  {nombre_etapa.upper()}  ·  11 – 28 ENERO 2027", PROTO["antetitulo"].runs[0]._r)
        p = parrafo(d, "h1"); _run(p, "Escuela de Magia de Don Bosco", PROTO["h1"].runs[0]._r)
        p = parrafo(d, "pal_cita"); _run(p, "La alegría tiene truco", PROTO["pal_cita"].runs[0]._r)
        inline(parrafo(d, "cuerpo"), intro)
        inline(parrafo(d, "cuerpo"), "Tres semanas para conocer la vida de Don Bosco: su **infancia**, su **adolescencia y juventud** y su vida como **sacerdote y fundador**. Los lunes, la Palabra de Dios con un guiño a Don Bosco.")
        p = parrafo(d, "reto"); _run(p, "AQUÍ Y AHORA  ", PROTO["reto"].runs[0]._r); _run(p, "«El Reino de Dios está en medio de nosotros» (Lc 17, 21)")
        mascota(d, 70)
        for n, (tit, dias) in enumerate(semanas, 1):
            portada_semana(d, n, tit, True)
            for cab, cuerpo in dias:
                dia(d, cab, cuerpo)
        todos.append(guardar(d, carpeta, f"BBDD_DonBosco_{etapa}_completo", hacer_pdf))
        # Por semana y por día
        for n, (tit, dias) in enumerate(semanas, 1):
            d = nuevo_doc(pie)
            portada_semana(d, n, tit, False)
            for cab, cuerpo in dias:
                dia(d, cab, cuerpo)
            todos.append(guardar(d, carpeta, f"BBDD_DonBosco_{etapa}_semana{n}", hacer_pdf))
            for cab, cuerpo in dias:
                d = nuevo_doc(pie)
                dia(d, cab, cuerpo, salto=False)
                todos.append(guardar(d, carpeta, f"BBDD_DonBosco_{etapa}_s{n}_{slug(cab)}", hacer_pdf))
    print(len(todos), "documentos Word")
    if hacer_pdf:
        # Una conversión por etapa, en paralelo (cada LibreOffice con su propio perfil)
        def convertir(etapa):
            carpeta = R / "descargas" / etapa
            (carpeta / "pdf").mkdir(exist_ok=True)
            subprocess.run(["soffice", f"-env:UserInstallation=file:///tmp/lo-{etapa}", "--headless", "--convert-to", "pdf",
                            "--outdir", str(carpeta / "pdf"), *map(str, sorted((carpeta / "word").glob("*.docx")))],
                           check=True, capture_output=True)
        with ThreadPoolExecutor(3) as ex:
            list(ex.map(convertir, [e for e, _ in ETAPAS]))
        print("PDF generados")

if __name__ == "__main__":
    main()
