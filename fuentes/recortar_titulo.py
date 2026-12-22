"""Recorta el rótulo «La alegría tiene truco» del mural (fuentes/estilo-nuevo/fondo-portico.png), entero y con su borde blanco."""
import pathlib
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd
R = pathlib.Path(__file__).resolve().parent.parent
im = Image.open(R / "fuentes/estilo-nuevo/fondo-portico.png").convert("RGB").crop((110, 0, 1420, 372))
a = np.pad(np.array(im), ((30, 0), (0, 0), (0, 0)), constant_values=253).astype(int)  # aire arriba para el borde de la tilde
sat = a.max(-1) - a.min(-1)
letras = nd.binary_opening((sat > 90), iterations=2)
lab, n = nd.label(letras)
# Letras = piezas de color que empiezan por encima de la línea del pelo de Don Bosco
for i, sl in enumerate(nd.find_objects(lab), 1):
    if sl[0].start > 330 or (lab[sl] == i).sum() < 150: lab[lab == i] = 0
letras = nd.binary_dilation(lab > 0, iterations=2)
# Borde blanco tipo pegatina, dibujado de nuevo con el mismo grosor en todo el contorno
d = nd.distance_transform_edt(~letras)
blanco = nd.binary_fill_holes(d < 15)
ext = nd.distance_transform_edt(~blanco)
out = np.zeros((*a.shape[:2], 4), np.uint8)
out[..., :3] = 253
color = np.clip(3.0 - d, 0, 1)[..., None]
out[..., :3] = (a * color + 253 * (1 - color)).astype(np.uint8)
linea = (ext > 0) & (ext <= 2)
out[linea, :3] = (150, 150, 150)
out[..., 3] = np.where(ext <= 2, 255, 0)
img = Image.fromarray(out)
img.putalpha(img.getchannel("A").filter(ImageFilter.GaussianBlur(.7)))
m = 6; l, t, r, b = img.getchannel("A").getbbox(); print("caja", (l, t, r, b), img.size)
lienzo = Image.new("RGBA", (r - l + 2 * m, b - t + 2 * m), (253, 253, 253, 0))
lienzo.paste(img.crop((l, t, r, b)), (m, m)); lienzo.save(R / "img/titulo-alegria-truco.png"); print(lienzo.size)
