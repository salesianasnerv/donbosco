"""Resumen (tema y qué se cuenta) de los Buenos días de Infantil, en Word con el membrete de los BBDD.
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

SEMANAS = [
 ("Semana 1 · 11-15 enero · Juanito, un niño como tú (infancia)", "Palabra mágica: «¡Aquí estoy!»", [
  ("Lunes 11", "Palabra de Dios", "«¡Aquí estoy!»", "Bienvenida tras Navidad y arranque de la Escuela de magia. Llamada de Samuel (1 Sam 3, 1-10). Se presenta a Juanito Bosco, a quien Dios también habló de pequeño en un sueño.", "¿Cómo nos habla Dios? (papás, seños, amigos). Oración: «Jesús, aquí estoy»."),
  ("Martes 12", "Cuento", "Juanito y mamá Margarita", "Infancia en I Becchi: muere su padre y mamá Margarita saca adelante a sus hijos, trabaja, los cuida y reza con ellos. Dios siempre nos ve y nos quiere.", "Quién nos cuida en casa. Reto: abrazo y «gracias» en casa."),
  ("Miércoles 13", "Cuento con lámina", "El sueño de Juanito", "El sueño de los nueve años: niños peleándose; «No con golpes, sino con cariño». Los animales salvajes se convierten en corderitos.", "Tratar a los demás con cariño. Reto: si me enfado, respiro y hablo bajito."),
  ("Jueves 14", "Canción con gestos", "Juanito el saltimbanqui", "Juanito observa a los saltimbanquis en las fiestas, practica aunque se caiga y hace un espectáculo para los niños del pueblo, empezando con una oración.", "Imitamos al equilibrista por una línea del suelo y cantamos con gestos."),
  ("Viernes 15", "Oración", "Bienvenidos a la Escuela de magia", "Repaso de la semana (su mamá, su sueño, sus trucos). Somos aprendices de mago y cada niño recibe su carnet de aprendiz.", "Gracias por los compañeros. Primer sello del carnet."),
 ]),
 ("Semana 2 · 18-22 enero · Juan, un chico alegre (adolescencia y juventud)", "Palabra mágica: «¡Te ayudo!»", [
  ("Lunes 18", "Palabra de Dios", "Aunque sea pequeño", "«Que nadie te desprecie por ser joven» (1 Tim 4, 12). Juan, de chico, era alegre y bueno y sus amigos le hacían caso.", "Qué cosas buenas podemos hacer aunque seamos pequeños."),
  ("Martes 19", "Cuento", "Juan quiere aprender", "Familia pobre: Juan trabaja en una granja cuidando vacas y lee en los ratos libres. Don Calosso se ofrece a enseñarle.", "Quién nos enseña. Gracias por los que nos enseñan."),
  ("Miércoles 20", "Juego", "El club de la alegría", "En Chieri funda con sus amigos la Sociedad de la Alegría: estar alegres, portarse bien y hacer las tareas.", "Juego sin perdedores: pasar una sonrisa por toda la clase."),
  ("Jueves 21", "Cuento", "Un buen amigo", "Su amigo Luis (Comollo), tranquilo y bueno, perdona a quienes le pegan. Los buenos amigos nos hacen mejores.", "Dibujamos en el aire la cara de un buen amigo."),
  ("Viernes 22", "Cuento breve", "Laura Vicuña", "Breve porque bajan los mayores. Laura, niña chilena en un colegio de las Hijas de María Auxiliadora, quería mucho a su madre y rezaba por ella. Es su fiesta.", "Bajan los mayores (CCFF) y ponen el segundo sello."),
 ]),
 ("Semana 3 · 25-28 enero · Don Bosco, amigo de los niños (sacerdote y fundador)", "Palabra mágica: «¡Sonríe!»", [
  ("Lunes 25", "Palabra de Dios", "Jesús quiere a los niños", "«Dejad que los niños se acerquen a mí» (Mc 10, 13-16). Juan se hace sacerdote, Don Bosco, y quiere a los niños como Jesús. Al final, San Francisco de Sales (24 ene): «Desde ahora nos llamaremos salesianos».", "Gracias, Jesús, porque me quieres."),
  ("Martes 26", "Cuento", "Bartolomé, el primer amigo", "Don Bosco defiende a Bartolomé Garelli del sacristán; «¿Sabes silbar?». Se hacen amigos y cada domingo vienen más chicos.", "Que nadie esté solo en el patio."),
  ("Miércoles 27", "Canción", "La casa de la alegría", "Valdocco: la casa para niños sin familia, con mamá Margarita cocinando y cosiendo. Allí jugaban, aprendían, rezaban y estaban alegres.", "Canción alegre del colegio; nuestro cole también es casa de alegría."),
  ("Jueves 28", "Oración", "¡Graduación de aprendices de mago!", "Repaso: Juanito, Juan y Don Bosco. «Estad siempre alegres». Enseñan las banderitas para el pasacalles del 29.", "Cada niño enseña su truco: tercer sello y carnet firmado."),
 ]),
]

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

d = docx.Document(BASE)
body = d.element.body
for el in list(body):
    if not el.tag.endswith("sectPr"): body.remove(el)
for f in d.sections[0].footer.paragraphs:
    for r in f.runs:
        if "PRESENTE" in r.text: r.text = "ESCUELA DE MAGIA DE DON BOSCO · Infantil   |   "

d.add_paragraph("Escuela de Magia de Don Bosco · La alegría tiene truco", style="Antetítulo")
d.add_paragraph("Buenos días de Infantil: resumen", style="Heading 1")
p = d.add_paragraph("Tema y contenido de cada día, del 11 al 28 de enero de 2027. Formato: cuentos cortos, con lámina o con gestos, y una pregunta sencilla; unos 5 minutos. "
    "Cada semana recorre una etapa de la vida de Don Bosco. Los lunes son de Palabra de Dios con un guiño a Don Bosco y cada semana tiene una «palabra mágica». "
    "Todos los días empiezan con «En el nombre del Padre…» y terminan con el Ave María, «María Auxiliadora de los cristianos, ruega por nosotros» y la señal de la cruz.")
for r in p.runs: r.font.size = Pt(10)

for n, (tit, palabra, dias) in enumerate(SEMANAS):
    h = d.add_paragraph(tit, style="Heading 2")
    h.paragraph_format.page_break_before = n > 0
    pp = d.add_paragraph(); rr = pp.add_run(palabra); rr.italic = True; rr.font.size = Pt(9.5); rr.font.color.rgb = AZUL
    t = d.add_table(rows=1, cols=4); bordes(t); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    anchos = [Cm(2.2), Cm(3.6), Cm(7.6), Cm(4.4)]
    t.autofit = False
    for c, w in enumerate(anchos): t.columns[c].width = w
    lay = OxmlElement("w:tblLayout"); lay.set(qn("w:type"), "fixed"); t._tbl.tblPr.append(lay)
    for c, (cab, w) in enumerate(zip(["Día", "Tipo y tema", "Qué se cuenta", "Para hablar / hacer"], anchos)):
        cel = t.rows[0].cells[c]; cel.width = w; sombra(cel, "22708C"); texto(cel, cab, True, 9, RGBColor(255, 255, 255))
    for i, (dia, tipo, tema, que, hacer) in enumerate(dias):
        fila = t.add_row().cells
        for c, w in enumerate(anchos): fila[c].width = w
        if i % 2: [sombra(x, "EEF5F8") for x in fila]
        texto(fila[0], dia, True)
        texto(fila[1], tipo + "\n", False, 8, RGBColor(0x73, 0x78, 0x00)); fila[1].paragraphs[0].add_run(tema).bold = True
        fila[1].paragraphs[0].runs[-1].font.size = Pt(9)
        texto(fila[2], que); texto(fila[3], hacer)
    hdr = t.rows[0]._tr.get_or_add_trPr(); th = OxmlElement("w:tblHeader"); th.set(qn("w:val"), "true"); hdr.append(th)

SAL.mkdir(parents=True, exist_ok=True)
out = SAL / "Resumen_BBDD_DonBosco_Infantil.docx"
d.save(out)
subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", str(SAL), str(out)], check=True, capture_output=True)
print(out)
