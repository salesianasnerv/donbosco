// Vista previa: encoge las hojas para que quepan enteras en la pantalla (no afecta a la impresión ni al PDF).
(function () {
  function ajustar() {
    const ancho = document.documentElement.clientWidth - 24;
    document.querySelectorAll('.envoltorio > .hoja').forEach(h => {
      h.style.zoom = '';
      const w = h.offsetWidth;
      if (w > ancho) h.style.zoom = (ancho / w).toFixed(3);
    });
  }
  window.ajustarHojas = ajustar;
  window.addEventListener('resize', ajustar);
  window.addEventListener('load', ajustar);
  new MutationObserver(ajustar).observe(document.body, {childList: true, subtree: true, attributes: true, attributeFilter: ['class']});
  window.addEventListener('beforeprint', () => document.querySelectorAll('.hoja').forEach(h => h.style.zoom = ''));
  window.addEventListener('afterprint', ajustar);
})();
