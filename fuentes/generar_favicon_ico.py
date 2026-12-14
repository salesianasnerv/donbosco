from PIL import Image; import pathlib
r=pathlib.Path(__file__).resolve().parent.parent
im=Image.open(r/'img/iconos/favicon-64.png'); im.save(r/'favicon.ico',sizes=[(16,16),(32,32),(48,48),(64,64)])
