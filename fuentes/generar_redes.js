// Genera las imágenes de redes (img/redes/ID-post.png 1080×1350 y ID-historia.png 1080×1920).
// Necesita el servidor local: python3 -m http.server 8765 (desde la raíz del repo).
const {chromium}=require('playwright');
const IDS=['lanzamiento','semana1','semana2','semana3','graduacion','fiesta'];
(async()=>{const b=await chromium.launch();
for(const [f,h,n] of [['post',1350,'post'],['story',1920,'historia']]){const p=await b.newPage({viewport:{width:1080,height:h}});
 for(const id of IDS){await p.goto(`http://localhost:8765/fuentes/redes.html?id=${id}&f=${f}`,{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
  await p.screenshot({path:`img/redes/${id}-${n}.jpg`,type:'jpeg',quality:90,clip:{x:0,y:0,width:1080,height:h}});console.log('✓',id,n);}
 await p.close();}
await b.close();})();
