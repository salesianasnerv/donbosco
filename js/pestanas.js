// Pestañas por parte (#buenos-dias) y subpestañas por etapa (#buenos-dias/eso)
(function () {
  const paneles = document.querySelectorAll('.panel');
  const tabs = document.querySelectorAll('.indice a');
  function mostrar() {
    const [parte, etapa] = (location.hash.slice(1) || 'hilo').split('/');
    let panel = document.getElementById('panel-' + parte) || document.getElementById('panel-hilo');
    paneles.forEach(p => p.hidden = p !== panel);
    tabs.forEach(a => a.classList.toggle('activa', 'panel-' + a.dataset.tab === panel.id));
    const subs = panel.querySelectorAll('.subpanel');
    if (subs.length) {
      const elegida = [...subs].find(s => s.dataset.sub === etapa) || subs[0];
      subs.forEach(s => s.hidden = s !== elegida);
      panel.querySelectorAll('.etapas a').forEach(a => a.classList.toggle('activa', a.dataset.sub === elegida.dataset.sub));
    }
  }
  window.addEventListener('hashchange', () => { mostrar(); document.querySelector('.indice').scrollIntoView({behavior: 'smooth'}); });
  mostrar();
})();
