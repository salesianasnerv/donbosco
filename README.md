# Escuela de Magia de Don Bosco · Salesianas Nervión

Web de la campaña de Don Bosco 2027 (https://donbosco-nervion.vercel.app/), con el mismo sistema visual que la web de Adviento «Presente».

## Cómo se regenera
```
pip install markdown python-docx
python3 fuentes/build.py                 # index.html + sw.js (subir VERSION en fuentes/generar_sw.py en cada cambio)
python3 fuentes/generar_bbdd.py          # Buenos días en Word y PDF (descargas/<etapa>/word|pdf), necesita LibreOffice y Fira Sans
python3 -m http.server 8765 & node fuentes/generar_pdfs.js   # PDF de los recursos (pdf/), con comprobación de que nada se sale de la hoja
python3 fuentes/generar_iconos.py        # iconos de la app (Don Bosco mago)
```

## Dónde está cada cosa
- `contenido/`: todos los textos en Markdown (hilo, Buenos días por etapa, escuela, concurso, recursos).
- `recursos/`: páginas imprimibles (carnets, diploma, fichas de trucos en `trucos.js`, concurso, láminas en `laminas.js`).
- `fuentes/chatgpt/`: originales de las imágenes hechas con ChatGPT (láminas y Don Bosco mago).
- `fuentes/base-bbdd-adviento.docx`: Word de Adviento usado como base de estilos para los Buenos días.
