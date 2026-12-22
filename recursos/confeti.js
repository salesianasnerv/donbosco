// Quita los puntos de confeti que caen sobre textos, dibujos, logo o marco. limpiarConfeti(contenedor, '.conf i')
function limpiarConfeti(raiz, puntos) {
  const caja = raiz.getBoundingClientRect(), m = caja.width * .012, C = [];
  raiz.querySelectorAll('img').forEach(i => C.push(i.getBoundingClientRect()));
  const w = document.createTreeWalker(raiz, NodeFilter.SHOW_TEXT);
  while (w.nextNode()) if (w.currentNode.data.trim()) { const g = document.createRange(); g.selectNodeContents(w.currentNode); C.push(...g.getClientRects()); }
  raiz.querySelectorAll('.esta,.chip').forEach(i => C.push(i.getBoundingClientRect()));
  const b = caja.width * .055;
  raiz.querySelectorAll(puntos).forEach(p => { const a = p.getBoundingClientRect();
    if (a.left < caja.left + b || a.right > caja.right - b || a.top < caja.top + b || a.bottom > caja.bottom - b ||
        C.some(c => a.right + m > c.left && a.left - m < c.right && a.bottom + m > c.top && a.top - m < c.bottom)) p.remove(); });
}
