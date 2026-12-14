// Genera los iconos PNG de la PWA a partir de img/chistera.svg.
// Uso (desde la raíz): node fuentes/generar_iconos.js   (necesita playwright)
const {chromium} = require('playwright');
const fs = require('fs'), path = require('path');
const R = path.resolve(__dirname, '..');
(async () => {
  const svg = fs.readFileSync(path.join(R, 'img/chistera.svg'), 'utf8');
  const fondo = '<rect width="64" height="64" fill="#2d2926"/><g transform="translate(6.4 6.4) scale(.8)">';
  const mask = svg.replace(/<rect[^>]*\/>/, fondo).replace('</svg>', '</g></svg>');
  const b = await chromium.launch(); const p = await b.newPage();
  for (const [n, s, src] of [['icono-192.png',192,svg],['icono-512.png',512,svg],
      ['icono-maskable-512.png',512,mask],['apple-touch-icon.png',180,mask],['favicon-32.png',32,svg]]) {
    await p.setViewportSize({width: s, height: s});
    await p.setContent(`<style>html,body{margin:0;background:transparent}svg{width:${s}px;height:${s}px;display:block}</style>${src}`);
    await p.screenshot({path: path.join(R, 'img/iconos', n), omitBackground: true});
  }
  await b.close(); console.log('iconos generados');
})();
