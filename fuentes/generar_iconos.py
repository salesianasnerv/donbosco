"""Iconos de la app (Don Bosco mago) a partir de img/donbosco-mago.png.
El favicon (chistera negra) es favicon.svg / img/chistera.svg; sus PNG se sacan renderizando ese SVG.
Uso: python3 fuentes/generar_iconos.py"""
import pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
R = pathlib.Path(__file__).resolve().parent.parent
# Desde dic 2026: retrato redondo hecho con el dibujo de Marián (img/donbosco-mago.png, ver fuentes/estilo-nuevo/).
sq = Image.open(R / "img/donbosco-mago.png").convert("RGBA")
def icono(n, size, pad, redondo=True):
    base = Image.new("RGBA", (size, size)); m = Image.new("L", (size, size))
    ImageDraw.Draw(m).rounded_rectangle([0, 0, size - 1, size - 1], radius=int(size * .22) if redondo else 0, fill=255)
    base.paste(Image.new("RGBA", (size, size), (245, 248, 249, 255)), (0, 0), m)
    inner = int(size * (1 - 2 * pad)); base.alpha_composite(sq.resize((inner, inner), Image.LANCZOS), ((size - inner) // 2, (size - inner) // 2))
    base.save(R / "img/iconos" / n, optimize=True)
icono("icono-192.png", 192, .04); icono("icono-512.png", 512, .04)
icono("icono-maskable-512.png", 512, .12, False); icono("apple-touch-icon.png", 180, .08, False)
print("iconos generados")
