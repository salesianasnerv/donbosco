"""Reparte cada cartel de pdf/carteles-100x40.pdf (1000 x 400 mm) en 4 hojas A3 verticales con 1 cm de solape.
Uso: python3 fuentes/generar_mosaico.py  ->  pdf/carteles-mosaico-a3.pdf"""
import io, pathlib
from pypdf import PdfReader, PdfWriter, Transformation
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

R = pathlib.Path(__file__).resolve().parent.parent
pdfmetrics.registerFont(TTFont("Fira", str(R / "fuentes" / "FiraSans-Medium.ttf")))
A3W, A3H = 297 * mm, 420 * mm
ML, MB = 12 * mm, 10 * mm            # margen izquierdo e inferior en la hoja A3
PASO, SOLAPE, N = 250 * mm, 10 * mm, 4
NOMBRES = ["Lema", "1ª semana · Infancia", "2ª semana · Adolescencia y juventud", "3ª semana · Sacerdote y fundador"]

origen = PdfReader(R / "pdf" / "carteles-100x40.pdf")
out = PdfWriter()
for ci, pag in enumerate(origen.pages):
    W = float(pag.mediabox.width)
    for i in range(N):
        x0 = i * PASO
        ancho = min(PASO + SOLAPE, W - x0)
        # capa de debajo: guías
        buf = io.BytesIO(); c = canvas.Canvas(buf, pagesize=(A3W, A3H))
        c.setFont("Fira", 8.5); c.setFillGray(.45)
        c.drawString(ML, 4 * mm, f"Escuela de Magia de Don Bosco · Cartel {ci + 1}: {NOMBRES[ci] if ci < len(NOMBRES) else ''}")
        c.drawRightString(A3W - ML, 4 * mm, f"Hoja {i + 1} de {N}" + (" · pega la siguiente hoja sobre la franja rayada" if i < N - 1 else " · última hoja"))
        c.setFont("Fira", 13); c.setFillGray(.3)
        c.drawString(ML, A3H - 7 * mm, f"Cartel {ci + 1} · Hoja {i + 1}")
        c.save(); buf.seek(0)
        hoja = PdfReader(buf).pages[0]
        # el trozo del cartel
        trozo = PdfReader(R / "pdf" / "carteles-100x40.pdf").pages[ci]
        trozo.add_transformation(Transformation().translate(ML - x0, MB))
        trozo.mediabox.lower_left = (ML, MB); trozo.mediabox.upper_right = (ML + ancho, MB + float(pag.mediabox.height))
        trozo.cropbox.lower_left = (ML, MB); trozo.cropbox.upper_right = (ML + ancho, MB + float(pag.mediabox.height))
        hoja.merge_page(trozo, over=True)
        # capa de encima: línea de corte y franja de pegado
        buf2 = io.BytesIO(); c = canvas.Canvas(buf2, pagesize=(A3W, A3H))
        H = float(pag.mediabox.height)
        c.setDash(3, 3); c.setStrokeGray(.4); c.setLineWidth(.5)
        c.rect(ML, MB, ancho, H)
        if i < N - 1:
            c.setDash(); c.setStrokeColorRGB(1, 1, 1, alpha=.55); c.setLineWidth(1.2)
            xs = ML + PASO
            for k in range(-int(H // (3 * mm)), int(H // (3 * mm))):
                y = MB + k * 3 * mm
                c.saveState(); p = c.beginPath(); p.rect(xs, MB, SOLAPE, H); c.clipPath(p, stroke=0)
                c.line(xs, y, xs + SOLAPE, y + SOLAPE); c.restoreState()
        c.save(); buf2.seek(0)
        hoja.merge_page(PdfReader(buf2).pages[0], over=True)
        out.add_page(hoja)
out.write(R / "pdf" / "carteles-mosaico-a3.pdf")
print("mosaico:", len(out.pages), "hojas A3")
