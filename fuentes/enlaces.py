"""Enlaces automáticos a la página de Recursos cuando un texto menciona un recurso.
Se usan en la web (build.py, rutas relativas) y en los Word/PDF (generar_bbdd.py, URL completas)."""
import re

WEB = "https://donbosco-nervion.vercel.app/"

# (expresión, destino). El destino puede depender de la etapa: {carnet}.
REGLAS = [
    # Cuentos ilustrados de Infantil (profesorado de Infantil)
    (r"«Mamá Margarita y el pequeño Juan»", "pdf/cuentos-infantil/martes-12-enero-mama-margarita-cuento.pdf"),
    (r"«El sueño que Juan nunca olvidó»", "pdf/cuentos-infantil/miercoles-13-enero-sueno-de-juan-cuento.pdf"),
    (r"«Juan dice la verdad»", "pdf/cuentos-infantil/jueves-14-enero-juan-dice-la-verdad-cuento.pdf"),
    (r"«Juan aprende y comparte»", "pdf/cuentos-infantil/martes-19-enero-juan-aprende-y-comparte-cuento.pdf"),
    (r"«Juan sigue su camino»", "pdf/cuentos-infantil/miercoles-20-enero-juan-sigue-su-camino-cuento.pdf"),
    (r"«Laura Vicuña, una amiga que ayuda»", "pdf/cuentos-infantil/viernes-22-enero-laura-vicuna-cuento.pdf"),
    (r"«El oratorio de Don Bosco»", "pdf/cuentos-infantil/martes-26-enero-oratorio-don-bosco-cuento.pdf"),
    (r"«Miguel Rúa, juntos ayudamos mejor»", "pdf/cuentos-infantil/miercoles-27-enero-miguel-rua-cuento.pdf"),
    (r"«Un buen amigo: Luis Comollo»", "pdf/cuentos-infantil/jueves-21-enero-luis-comollo-cuento.pdf"),
    (r"«Gris, el perro que protege a Don Bosco»", "pdf/cuentos-infantil/jueves-28-enero-gris-cuento.pdf"),
    (r"«Juan, el pequeño saltimbanqui»", "pdf/cuentos-infantil/viernes-15-enero-juan-saltimbanqui-cuento.pdf"),
    (r"(?:su )?carnets? de aprendiz de mago", "recursos/carnets.html?tipo=aprendiz"),
    (r"carnets? de mago", "recursos/carnets.html?tipo=mago"),
    (r"(?:sello del |su |el )?carnet(?: firmado)?", "{carnet}"),
    (r"diplomas? de maestro de magos", "recursos/diploma.html"),
    (r"(?:el )?lápiz que se pega a la mano", "recursos/trucos.html?truco=lapiz-pegado"),
    (r"(?:el )?pañuelo que desaparece(?: en el puño)?", "recursos/trucos.html?truco=panuelo"),
    (r"(?:la )?moneda que pasa(?: de mano)?", "recursos/trucos.html?truco=moneda"),
    (r"(?:el )?lápiz bigote", "recursos/trucos.html?truco=lapiz-bigote"),
    (r"(?:la )?cuerda cortada(?: que se une)?", "recursos/trucos.html?truco=cuerda"),
    (r"(?:los )?clips que se dan la mano", "recursos/trucos.html?truco=clips"),
    (r"marionetas? de bolsa de papel", "recursos/trucos.html?truco=marioneta-bolsa"),
    (r"(?:el )?nudo imposible", "recursos/trucos.html?truco=nudo"),
    (r"(?:el )?agua que no se cae", "recursos/trucos.html?truco=vaso"),
    (r"(?:la )?cascada(?: con tres pelotas)?|malabares con tres pelotas", "recursos/trucos.html?truco=cascada"),
    (r"(?:la )?goma que salta(?: de dedos)?", "recursos/trucos.html?truco=goma"),
    (r"(?:la )?carta que siempre sube", "recursos/trucos.html?truco=carta-ambiciosa"),
    (r"teatro de marionetas(?: de calcetín)?", "recursos/trucos.html?truco=marioneta-eso"),
    (r"(?:la )?pajita que obedece(?: al dedo)?", "recursos/trucos.html?truco=pajita"),
    (r"(?:el )?globo que no explota", "recursos/trucos.html?truco=globo"),
    (r"(?:la )?flor de papel(?: que se abre en el agua)?", "recursos/trucos.html?truco=flor"),
    (r"(?:el )?lápiz de goma", "recursos/trucos.html?truco=lapiz-goma"),
    (r"(?:la )?carta adivinada", "recursos/trucos.html?truco=carta"),
    (r"(?:la )?cinta de Möbius", "recursos/trucos.html?truco=mobius"),
    (r"malabares (?:de|con) pañuelos", "recursos/trucos.html?truco=panuelos"),
    (r"pelotas de malabares de globo[^,.;)]*|globo relleno de arroz", "recursos/trucos.html?truco=pelotas"),
    (r"marionetas? de calcetín(?: reciclado)?", "recursos/trucos.html?truco=marioneta"),
    (r"(?:el truco de )?la pimienta que huye del jabón", "recursos/trucos.html?truco=pimienta"),
    (r"«la poción mágica»|(?:el )?agua que cambia de color(?: con col lombarda)?", "recursos/trucos.html?truco=pocion"),
    (r"fichas(?: de trucos)?(?: ilustradas)?", "recursos/trucos.html"),
    (r"(?:enseña|hace|aprende|enseñan|aprenden) (?:su |un )?truco(?: sencillo)?", "recursos/trucos.html?etapa={etapa_trucos}"),
    (r"láminas de la vida de Don Bosco", "recursos/laminas-vida.html"),
    (r"(?:mamá|mama) Margarita", "recursos/laminas-vida.html?id=01-mama-margarita"),
    (r"(?:el )?sueño de (?:los nueve años|Juanito)", "recursos/laminas-vida.html?id=02-sueno-nueve-anos"),
    (r"(?:el pequeño )?saltimbanqui", "recursos/laminas-vida.html?id=03-saltimbanqui"),
    (r"(?:mozo de granja|granja Moglia|Moglia)", "recursos/laminas-vida.html?id=04-mozo-de-granja"),
    (r"(?:la )?Sociedad de la Alegría|(?:el )?club de la alegría", "recursos/laminas-vida.html?id=05-sociedad-alegria"),
    (r"(?:estudiante en )?Chieri", "recursos/laminas-vida.html?id=06-estudiante-chieri"),
    (r"Luis Comollo", "recursos/laminas-vida.html?id=07-luis-comollo"),
    (r"Bartolomé(?: Garelli)?", "recursos/laminas-vida.html?id=08-bartolome-garelli"),
    (r"¿Sabes silbar\?", "recursos/laminas-vida.html?id=10-sabes-silbar"),
    (r"Valdocco", "recursos/laminas-vida.html?id=09-valdocco"),
    (r"Domingo Savio", "recursos/laminas-vida.html?id=11-domingo-savio"),
    (r"(?:Madre |María Dominica )?Mazzarello", "recursos/laminas-vida.html?id=12-madre-mazzarello"),
    (r"Laura Vicuña", "recursos/laminas-vida.html?id=13-laura-vicuna"),
    (r"(?:cuento )?con lámina|láminas? (?:para colorear|de Don Bosco(?: mago)?)", "recursos/laminas.html"),
    (r"plantilla(?: común| del estandarte)?", "recursos/estandarte.html#plantilla"),
    (r"(?:nuestras |su |sus |las )?banderitas?(?: que hemos coloreado)?", "recursos/estandarte.html#banderitas"),
    (r"(?:el )?estandarte de (?:la|su) clase|(?:el )?dibujo que hemos elegido", "recursos/estandarte.html#ejemplos"),
    (r"[Gg]uía (?:para|de) (?:la profesora de |el profesorado de )?Plástica", "recursos/estandarte.html#plastica"),
    (r"ficha (?:de|para) (?:la )?tutoría(?: del (?:viernes )?15)?", "recursos/estandarte.html#tutoria"),
    (r"(?:la )?línea del tiempo", "recursos/linea-tiempo.html"),
    (r"carteles? de (?:pasillo|la [123]ª semana)|cartel del lema", "recursos/carteles.html"),
]
PATRON = re.compile("|".join(f"(?P<g{i}>(?<!\\w)(?:{r})(?!\\w))" for i, (r, _) in enumerate(REGLAS)), re.I)

def destino(m, etapa):
    i = int(m.lastgroup[1:])
    d = REGLAS[i][1]
    infantil = etapa and etapa.startswith("infantil")
    d = d.replace("{carnet}", "recursos/carnets.html?tipo=" + ("aprendiz" if infantil else "mago"))
    et = "infantil" if infantil else "p13" if etapa == "primaria-1-3" else "p46" if etapa == "primaria-4-6" else \
         "p13" if etapa and etapa.startswith("primaria") else \
         "eso" if etapa == "eso" else "bach" if etapa in ("ccff", "bach-ccff", "bachillerato") else "todas"
    return d.replace("{etapa_trucos}", et)

def clave(url):
    """Identifica el recurso de una URL (los dos carnets cuentan como uno)."""
    url = url.replace("https://donbosco-nervion.vercel.app/", "")
    return url.split("?")[0].split("#")[0] + ("#" + url.split("#")[1] if "#" in url else "") + (url.split("truco=")[1] if "truco=" in url else "") + (url.split("id=")[1] if "id=" in url else "") + (url.split("tipo=")[1] if "tipo=" in url else "")

def trozos(texto, etapa=None, usados=None):
    """Divide un texto plano en [(texto, url|None)]. Cada recurso se enlaza una sola vez
    por texto (o por bloque, si se pasa el mismo conjunto «usados»)."""
    out, pos = [], 0
    usados = set() if usados is None else usados
    for m in PATRON.finditer(texto):
        url = destino(m, etapa)
        base = clave(url)
        generico = REGLAS[int(m.lastgroup[1:])][1] == "{carnet}"
        if base in usados or (generico and any(k.startswith("recursos/carnets.html") for k in usados)):
            continue
        usados.add(base)
        out.append((texto[pos:m.start()], None)); out.append((m.group(0), url)); pos = m.end()
    out.append((texto[pos:], None))
    return [(t, u) for t, u in out if t]

def enlazar_html(h, etapa=None, prefijo=""):
    """Añade <a class="recurso-link"> en el texto de un HTML (fuera de enlaces, títulos y resúmenes)."""
    partes = re.split(r"(<[^>]+>)", h)
    # Un recurso se enlaza una sola vez en todo el bloque, contando los enlaces ya escritos a mano.
    usados = {clave(u) for u in re.findall(r'href="([^"#][^"]*|#[^"]*)"', h) if not u.startswith("#")}
    dentro = 0
    res = []
    for p in partes:
        if p.startswith("<"):
            tag = re.match(r"</?\s*(\w+)", p)
            if tag and tag.group(1).lower() in ("a", "h1", "h2", "h3", "summary", "th"):
                dentro += -1 if p.startswith("</") else 1
            res.append(p)
        elif dentro or not p.strip():
            res.append(p)
        else:
            import html as _h
            for t, u in trozos(p, etapa, usados):
                res.append(f'<a class="recurso-link" href="{prefijo}{_h.escape(u)}">{t}</a>' if u else t)
    return "".join(res)
