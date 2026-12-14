# Escuela de Magia de Don Bosco · «La alegría tiene truco»

Campaña de Don Bosco 2027 de Pastoral · Salesianas Nervión (Sevilla).
Del 11 al 28 de enero de 2027. Lema del curso: «Aquí y ahora». «El Reino de Dios está en medio de nosotros» (Lc 17, 21).

Web: https://donbosco-nervion.vercel.app (borrador)

## Dónde está cada cosa

- `contenido/`: todos los textos de la web, en Markdown (se pueden editar).
  - `hilo.md` y `organizacion.md`: pestaña «Hilo conductor».
  - `buenos-dias/`: Parte 1. `intro.md` y un archivo por etapa (`#` = semana, `##` = día: `Día · Tipo · Título`).
  - `escuela/`: Parte 2. `intro.md` y un archivo por etapa.
  - `abracadabra/`: Parte 3. `intro.md` y un archivo por etapa.
- `img/`: cartel y logo del colegio. Cartel original en `fuentes/cartel_original.png`.
- `planteamiento/planteamiento.md`: primer planteamiento (instantánea del 14/12/2026).

## Cómo se actualiza la web

    pip install markdown
    python3 fuentes/build.py

Genera `index.html` a partir de `contenido/`, `fuentes/plantilla.html`, `css/estilo.css` y `js/pestanas.js`.
