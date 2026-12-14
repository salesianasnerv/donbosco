// Renderiza favicon.svg (chistera negra, fondo transparente) a PNG cuadrados. Luego: python3 fuentes/generar_favicon_ico.py
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const raiz=path.join(__dirname,'..');const svg=fs.readFileSync(path.join(raiz,'favicon.svg'),'utf8');
(async()=>{const b=await chromium.launch();
for(const n of [16,32,48,64,180]){const p=await b.newPage({viewport:{width:n,height:n}});
 await p.setContent(`<html><body style="margin:0;background:transparent">${svg.replace('<svg ',`<svg width="${n}" height="${n}" `)}</body></html>`);
 await p.screenshot({path:path.join(raiz,`img/iconos/favicon-${n}.png`),omitBackground:true});await p.close();}
await b.close();})();
