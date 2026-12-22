"""Cambios al incorporar los cuentos ilustrados de los Buenos días de Infantil, en Word con el membrete de los BBDD.
Salida: descargas/infantil/Resumen_BBDD_DonBosco_Infantil.docx (y .pdf)"""
import copy, pathlib, subprocess, docx
from docx.shared import Pt, RGBColor, Cm
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

R = pathlib.Path(__file__).resolve().parent.parent
BASE = R / "fuentes" / "base-bbdd-adviento.docx"
SAL = R / "descargas" / "infantil"
AZUL = RGBColor(0x22, 0x70, 0x8C)

def bordes(t):
    tblPr = t._tbl.tblPr; b = OxmlElement("w:tblBorders")
    for lado in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{lado}"); e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "4"); e.set(qn("w:color"), "BFD3DB"); b.append(e)
    tblPr.append(b)

def sombra(celda, color):
    tcPr = celda._tc.get_or_add_tcPr(); s = OxmlElement("w:shd")
    s.set(qn("w:val"), "clear"); s.set(qn("w:color"), "auto"); s.set(qn("w:fill"), color); tcPr.append(s)

def texto(celda, t, bold=False, size=9, color=None):
    p = celda.paragraphs[0]; p.paragraph_format.space_after = Pt(0); p.paragraph_format.space_before = Pt(0)
    r = p.add_run(t); r.bold = bold; r.font.size = Pt(size)
    if color: r.font.color.rgb = color


FILAS = [
 ("Semana 1 · 11-15 enero (infancia)", [
  ("Lunes 11", "Palabra de Dios «¡Aquí estoy!» (Samuel)", "Sin cuento suyo: se mantiene", "Se adelanta aquí la entrega del carnet de aprendiz y se presenta el lápiz bigote para practicarlo toda la semana (su viernes 15 da por hecho que ya lo tienen)."),
  ("Martes 12", "Cuento: Juanito y mamá Margarita", "«Mamá Margarita y el pequeño Juan»", "Coincidía. Su cuento sustituye al nuestro; se mantienen la pregunta, la oración y el reto del abrazo."),
  ("Miércoles 13", "Cuento con lámina: el sueño", "«El sueño que Juan nunca olvidó»", "Coincidía. Su versión (Jesús, María como maestra, cabritos) sustituye a la nuestra."),
  ("Jueves 14", "Canción con gestos: Juanito el saltimbanqui", "«Juan dice la verdad»", "Tema nuevo (la botella de aceite). Añadidas pregunta, oración y reto de decir la verdad. El saltimbanqui pasa al viernes, como lo tenía ella."),
  ("Viernes 15", "Oración: bienvenida a la Escuela y entrega del carnet", "«Juan, el pequeño saltimbanqui» + reto del lápiz bigote", "Su cuento ilustrado (sustituye al primer borrador de Buenos días que se coló). Se mantienen la reflexión, la oración y el reto del lápiz bigote: el primer sello se pone a quien lo supere."),
 ]),
 ("Semana 2 · 18-22 enero (adolescencia y juventud)", [
  ("Lunes 18", "Palabra de Dios «Aunque sea pequeño»", "Sin cuento suyo: se mantiene", "—"),
  ("Martes 19", "Cuento: Juan quiere aprender (don Calosso)", "«Juan aprende y comparte»", "Coincidía casi. Su cuento (compartir, su hermano Antonio, la granja Moglia) sustituye al nuestro; don Calosso pasa al miércoles con su cuento."),
  ("Miércoles 20", "Juego: el club de la alegría", "«Juan sigue su camino»", "Su cuento (Calosso, Chieri, «sé humilde y fuerte») y, al final, una frase sobre la Sociedad de la Alegría y nuestro juego de pasar la sonrisa."),
  ("Jueves 21", "Cuento: Un buen amigo (Luis Comollo)", "«Un buen amigo: Luis Comollo»", "Su cuento sustituye al nuestro. Añadidas la pregunta (qué hacer si alguien hace daño a un amigo) y la oración."),
  ("Viernes 22", "Cuento breve: Laura Vicuña", "«Laura Vicuña, una amiga que ayuda»", "Coincidía. Su cuento sustituye al nuestro; se avisa de que ese día es breve porque bajan los mayores (segundo sello)."),
 ]),
 ("Semana 3 · 25-28 enero (sacerdote y fundador)", [
  ("Lunes 25", "Palabra de Dios «Jesús quiere a los niños» + San Francisco de Sales", "Sin cuento suyo: se mantiene", "—"),
  ("Martes 26", "Cuento: Bartolomé, el primer amigo", "«El oratorio de Don Bosco»", "Coincidía. Su cuento sustituye al nuestro (sin la escena del sacristán)."),
  ("Miércoles 27", "Canción: la casa de la alegría (Valdocco)", "«Miguel Rúa, juntos ayudamos mejor»", "Tema nuevo. Su cuento y, al final, la canción alegre del colegio que ya había."),
  ("Jueves 28", "Oración: graduación de aprendices de mago", "«Gris, el perro que protege a Don Bosco» (corto)", "Su cuento, leído al principio y en corto; después, la graduación como estaba (banderitas, truco, tercer sello y carnet firmado)."),
 ]),
]

FALTA = [
 ("Cuentos para los días sin cuento suyo", "Lunes 11, 18 y 25 (Palabra de Dios). Si tu compañera quiere, son los tres días que quedarían por ilustrar; mientras, se usan nuestros textos y las láminas de la web."),
 ("Retos 2 y 3 del carnet", "Su viernes 15 habla del «primer reto para ser grandes magos». Los sellos 2 y 3 siguen con nuestros retos (ayudar en clase con «su magia» y hacer reír a alguien). Si queréis que sean pruebas como el lápiz bigote, faltaría elegirlas."),
 ("Viernes 22", "Su cuento de Laura Vicuña es más largo de lo que pensábamos para ese día. Y queda pendiente meter tu vídeo de Laura Vicuña cuando lo tengas."),
 ("Canciones", "Al pasar el saltimbanqui al viernes, el jueves 14 ya no lleva canción con gestos. Queda una canción el miércoles 27, todavía sin elegir."),
 ("Dos «trucos» la primera semana", "Se mantiene el truco del lápiz que se pega a la mano (Escuela de magia) y además el lápiz bigote como reto del carnet. Si os parece mucho, se puede quitar el truco."),
]

d = docx.Document(BASE)
body = d.element.body
for el in list(body):
    if not el.tag.endswith("sectPr"): body.remove(el)
for f in d.sections[0].footer.paragraphs:
    for r in f.runs:
        if "PRESENTE" in r.text: r.text = "ESCUELA DE MAGIA DE DON BOSCO · Infantil   |   "

d.add_paragraph("Escuela de Magia de Don Bosco · La alegría tiene truco", style="Antetítulo")
d.add_paragraph("Buenos días de Infantil: cuentos incorporados", style="Heading 1")
p = d.add_paragraph("Se han incorporado los once cuentos ilustrados de «Otros BBDD Infantil». "
    "Cada cuento está enlazado en su día (en la web y en los Word y PDF de los Buenos días) y se puede abrir para leerlo o proyectarlo. "
    "Se mantienen el Inicio y el Para terminar comunes, la palabra mágica de cada semana y los tres sellos del carnet.")
for r in p.runs: r.font.size = Pt(10)

anchos = [Cm(2.2), Cm(4.0), Cm(4.6), Cm(6.8)]
for n, (tit, dias) in enumerate(FILAS):
    h = d.add_paragraph(tit, style="Heading 2")
    h.paragraph_format.page_break_before = n > 0
    t = d.add_table(rows=1, cols=4); bordes(t); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for c, w in enumerate(anchos): t.columns[c].width = w
    lay = OxmlElement("w:tblLayout"); lay.set(qn("w:type"), "fixed"); t._tbl.tblPr.append(lay)
    for c, cab in enumerate(["Día", "Antes (nuestro)", "Ahora (documento de Infantil)", "Cambios"]):
        cel = t.rows[0].cells[c]; cel.width = anchos[c]; sombra(cel, "22708C"); texto(cel, cab, True, 9, RGBColor(255, 255, 255))
    for i, (dia, antes, ahora, cambio) in enumerate(dias):
        fila = t.add_row().cells
        for c, w in enumerate(anchos): fila[c].width = w
        if i % 2: [sombra(x, "EEF5F8") for x in fila]
        texto(fila[0], dia, True); texto(fila[1], antes, size=8.5)
        texto(fila[2], ahora, bold=not ahora.startswith("Sin"), size=9, color=None if not ahora.startswith("Sin") else RGBColor(0x7A, 0x87, 0x8C))
        texto(fila[3], cambio, size=8.5)
    hdr = t.rows[0]._tr.get_or_add_trPr(); th = OxmlElement("w:tblHeader"); th.set(qn("w:val"), "true"); hdr.append(th)

h = d.add_paragraph("Qué faltaría o conviene decidir", style="Heading 2")
h.paragraph_format.page_break_before = True
for tit, txt in FALTA:
    p = d.add_paragraph(); r = p.add_run(tit + ". "); r.bold = True; r.font.size = Pt(10); r.font.color.rgb = AZUL
    r2 = p.add_run(txt); r2.font.size = Pt(10)
    p.paragraph_format.space_after = Pt(6)

SAL.mkdir(parents=True, exist_ok=True)
out = SAL / "Cambios_BBDD_DonBosco_Infantil_cuentos.docx"
d.save(out)
subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", str(SAL), str(out)], check=True, capture_output=True)
print(out)
