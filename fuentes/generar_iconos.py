"""Iconos de la app (Don Bosco mago) a partir de fuentes/chatgpt/4-donbosco-mago-retrato.png.
El favicon (chistera negra) es favicon.svg / img/chistera.svg; sus PNG se sacan renderizando ese SVG.
Uso: python3 fuentes/generar_iconos.py"""
import pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
R = pathlib.Path(__file__).resolve().parent.parent
src = Image.open(R / "fuentes/chatgpt/4-donbosco-mago-retrato.png").convert("RGB")
im = src.copy()
for c in [(0, 0), (im.width - 1, 0), (0, im.height - 1), (im.width - 1, im.height - 1), (im.width // 2, 2), (2, im.height // 2), (im.width - 3, im.height // 2)]:
    ImageDraw.floodfill(im, c, (255, 0, 255), thresh=40)
a = np.array(im); mask = ~((a[:, :, 0] == 255) & (a[:, :, 1] == 0) & (a[:, :, 2] == 255))
rgba = src.copy(); rgba.putalpha(Image.fromarray((mask * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(0.8)))
rgba = rgba.crop(rgba.getbbox()); s = max(rgba.size)
sq = Image.new("RGBA", (s, s)); sq.paste(rgba, ((s - rgba.width) // 2, (s - rgba.height) // 2))
sq.resize((800, 800), Image.LANCZOS).save(R / "img/donbosco-mago.png", optimize=True)
sq.resize((400, 400), Image.LANCZOS).save(R / "img/donbosco-mago-400.png", optimize=True)
def icono(n, size, pad, redondo=True):
    base = Image.new("RGBA", (size, size)); m = Image.new("L", (size, size))
    ImageDraw.Draw(m).rounded_rectangle([0, 0, size - 1, size - 1], radius=int(size * .22) if redondo else 0, fill=255)
    base.paste(Image.new("RGBA", (size, size), (245, 248, 249, 255)), (0, 0), m)
    inner = int(size * (1 - 2 * pad)); base.alpha_composite(sq.resize((inner, inner), Image.LANCZOS), ((size - inner) // 2, (size - inner) // 2))
    base.save(R / "img/iconos" / n, optimize=True)
icono("icono-192.png", 192, .04); icono("icono-512.png", 512, .04)
icono("icono-maskable-512.png", 512, .12, False); icono("apple-touch-icon.png", 180, .08, False)
print("iconos generados")
