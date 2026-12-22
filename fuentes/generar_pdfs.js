// Genera los PDF de recursos/ en pdf/ (A4 exacto) y comprueba que nada se sale de su hoja.
// Uso (desde la raíz, con un servidor local en el puerto 8765):  python3 -m http.server 8765 & node fuentes/generar_pdfs.js [filtro]   (p. ej. carteles-mago)
const {chromium} = require('playwright');
const path = require('path'), fs = require('fs');
const R = path.resolve(__dirname, '..'), BASE = 'http://localhost:8765/';
const TAREAS = [
  ['recursos/carnets.html?tipo=aprendiz', 'carnets-aprendiz'],
  ['recursos/carnets.html?tipo=mago', 'carnets-mago'],
  ['recursos/diploma.html', 'diploma'],
  ...['todas', 'infantil', 'p13', 'p46', 'eso', 'bach'].map(e => [`recursos/trucos.html?etapa=${e}`, `trucos-${e}`]),
  ...['plantilla', 'banderitas', 'ejemplos', 'guia', 'tutoria', 'plastica'].map(d => [`recursos/estandarte.html?v=${d}#${d}`, `estandarte-${d}`]),
  ...['infantil', 'primaria', 'eso', 'bach', 'casa', 'casa-mayores'].map(d => [`recursos/familias.html?v=${d}#${d}`, `familias-${d}`]),
  ['recursos/laminas.html', 'laminas-todas'],
  ...['aprendiz-mago', 'juanito-malabares', 'donbosco-chistera', 'cuerda-floja', 'sueno-nueve-anos', 'mama-margarita-pan', 'patio-oratorio', 'domingo-savio', 'laura-vicuna'].map(i => [`recursos/laminas.html?id=${i}`, `laminas-${i}`]),
  ['recursos/laminas-vida.html', 'laminas-vida'],
  ...['01-mama-margarita', '02-sueno-nueve-anos', '03-saltimbanqui', '04-mozo-de-granja', '05-sociedad-alegria', '06-estudiante-chieri', '07-luis-comollo', '08-bartolome-garelli', '10-sabes-silbar', '09-valdocco', '11-domingo-savio', '12-madre-mazzarello', '13-laura-vicuna'].map(i => [`recursos/laminas-vida.html?id=${i}`, `laminas-vida-${i}`]),
  ['recursos/carteles.html', 'carteles-100x40'],
  ['recursos/accesorios.html', 'accesorios-todos'],
  ...['chistera','chistera-panuelos','varita','varita-destellos','panuelos','cartas','monedas','estrellas'].map(i => [`recursos/accesorios.html?id=${i}`, `accesorios-${i}`]),
  ['recursos/carteles-mago.html', 'carteles-mago-todos'],
  ...['lema', 'escuela', 'servid', 'aqui', 'magos', 'colorear'].map(i => [`recursos/carteles-mago.html?id=${i}`, `carteles-mago-${i}`]),
  ['recursos/linea-tiempo.html', 'linea-tiempo'],
  ...['0', '1', '2', '3'].map(s => [`recursos/linea-tiempo.html?semana=${s}`, `linea-tiempo-${['cabecera', 'semana1', 'semana2', 'semana3'][s]}`]),
];
(async () => {
  fs.mkdirSync(path.join(R, 'pdf'), {recursive: true});
  const b = await chromium.launch(), filtro = process.argv[2] || '', cola = TAREAS.filter(t => t[1].includes(filtro));
  let problemas = 0;
  await Promise.all([1, 2, 3, 4].map(async () => { const p = await b.newPage({viewport: {width: 1400, height: 1000}});
  while (cola.length) { const [url, nombre] = cola.shift();
    await p.goto(BASE + url, {waitUntil: 'networkidle'});
    await p.evaluate(() => document.fonts.ready); await p.evaluate(() => typeof despejar === 'function' ? despejar() : 0);
    await p.emulateMedia({media: 'print'});
    const fuera = await p.evaluate(() => {
      const malos = [];
      document.querySelectorAll('.hoja:not(.oculto)').forEach((h, i) => {
        const hb = h.getBoundingClientRect();
        h.querySelectorAll('*').forEach(e => {
          const r = e.getBoundingClientRect();
          if (!r.width || !r.height || getComputedStyle(e).position === 'absolute' && e.closest('.marcas')) return;
          if (r.bottom > hb.bottom + 1 || r.right > hb.right + 1) malos.push(`hoja ${i + 1}: ${e.className || e.tagName}`);
        });
        h.querySelectorAll('.ficha').forEach((f, j) => {
          const fb = f.getBoundingClientRect();
          f.querySelectorAll('li, .f-caja, .f-pie, .f-material').forEach(e => {
            if (e.getBoundingClientRect().bottom > fb.bottom + 1) malos.push(`hoja ${i + 1} ficha ${j + 1}: se sale ${e.className || e.tagName}`);
          });
        });
      });
      return [...new Set(malos)].slice(0, 8);
    });
    if (fuera.length) { problemas++; console.log('⚠', nombre, fuera); }
    await p.pdf({path: path.join(R, 'pdf', nombre + '.pdf'), preferCSSPageSize: true, printBackground: true});
    await p.emulateMedia({media: 'screen'});
    console.log('✓', nombre);
  }}));
  await b.close();
  if (!filtro) require('child_process').execSync('python3 ' + path.join(__dirname, 'generar_mosaico.py'), {stdio: 'inherit'});
  if (problemas) { console.log(problemas, 'documentos con contenido fuera de la hoja'); process.exitCode = 1; }
})();
