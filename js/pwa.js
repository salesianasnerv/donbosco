// Registro del service worker y aviso para instalar la web como app.
(function () {
  const base = document.currentScript.src.replace(/js\/pwa\.js.*$/, '');
  if ('serviceWorker' in navigator) {
    window.addEventListener('load', () => navigator.serviceWorker.register(base + 'sw.js', {scope: base}).catch(() => {}));
  }
  // El aviso solo sale en la portada, una vez, y si el navegador lo permite.
  if (!document.querySelector('.hero')) return;
  let evento = null;
  window.addEventListener('beforeinstallprompt', e => {
    e.preventDefault(); evento = e;
    const boton = document.getElementById('instalar');
    if (boton) { boton.hidden = false; boton.onclick = () => { evento.prompt(); evento.userChoice.finally(() => boton.hidden = true); }; return; }
    const aviso = document.createElement('div');
    aviso.className = 'instalar';
    aviso.innerHTML = '<span>🎩 Instala la Escuela de Magia en tu móvil u ordenador</span><button>Instalar</button><button class="cerrar" aria-label="Cerrar">✕</button>';
    document.body.appendChild(aviso);
    const cerrar = () => { aviso.remove(); localStorage.setItem('dbInstalarVisto', '1'); };
    aviso.querySelector('button').onclick = () => { evento.prompt(); evento.userChoice.finally(cerrar); };
    aviso.querySelector('.cerrar').onclick = cerrar;
  });
})();
