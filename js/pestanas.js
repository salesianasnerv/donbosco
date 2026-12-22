// Pestañas por parte (#buenos-dias) y subpestañas por etapa (#buenos-dias/eso)
(function () {
  const paneles = document.querySelectorAll('.panel');
  const tabs = document.querySelectorAll('.indice a');
  function mostrar() {
    const [parte, etapa, dia] = (location.hash.slice(1) || 'hilo').split('/');
    let panel = document.getElementById('panel-' + parte) || document.getElementById('panel-hilo');
    paneles.forEach(p => p.hidden = p !== panel);
    tabs.forEach(a => a.classList.toggle('activa', 'panel-' + a.dataset.tab === panel.id));
    // En el móvil, la pestaña activa siempre a la vista dentro de la barra
    const nav = document.querySelector('.indice'), act = nav.querySelector('a.activa');
    if (act) nav.scrollLeft = act.offsetLeft - (nav.clientWidth - act.offsetWidth) / 2;
    const subs = panel.querySelectorAll('.subpanel');
    if (subs.length) {
      const elegida = [...subs].find(s => s.dataset.sub === etapa) || subs[0];
      subs.forEach(s => s.hidden = s !== elegida);
      panel.querySelectorAll('.etapas a').forEach(a => a.classList.toggle('activa', a.dataset.sub === elegida.dataset.sub));
      const et = panel.querySelector('.etapas'), ea = et && et.querySelector('a.activa');
      if (ea) et.scrollLeft = ea.offsetLeft - (et.clientWidth - ea.offsetWidth) / 2;
    }
  }
  function irA() {
    const [parte, etapa, dia] = location.hash.slice(1).split('/');
    const destino = dia && document.getElementById(etapa + '-' + dia);
    (destino || document.querySelector('.tabs')).scrollIntoView({behavior: 'smooth'});
  }
  window.addEventListener('hashchange', () => { document.querySelectorAll('video').forEach(v => v.pause()); mostrar(); irA(); });
  const arriba = document.getElementById('arriba');
  if (arriba) {
    window.addEventListener('scroll', () => arriba.classList.toggle('on', scrollY > 900), {passive: true});
    arriba.addEventListener('click', e => { e.preventDefault(); scrollTo({top: 0, behavior: 'smooth'}); });
  }
  if (location.hash.split('/')[2]) setTimeout(irA, 50);
  mostrar();
})();
