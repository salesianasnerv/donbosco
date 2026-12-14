# Escuela de Magia de Don Bosco · «La alegría tiene truco»

Campaña de Don Bosco 2027 de Pastoral · Salesianas Nervión (Sevilla).
Del 11 al 28 de enero de 2027. Lema del curso: «Aquí y ahora». «El Reino de Dios está en medio de nosotros» (Lc 17, 21).

- `planteamiento/planteamiento.md`: planteamiento por etapas (borrador de trabajo).
- `img/cartel.jpg`: cartel general de la campaña (original en `fuentes/cartel_original.png`).

Web prevista: donbosco-nervion.vercel.app

## Cómo se actualiza la web

La web (`index.html`) se genera a partir de `planteamiento/planteamiento.md`:

    pip install markdown
    python3 fuentes/build.py

Fuentes editables en `fuentes/` (plantilla HTML, script y cartel original en PNG).
