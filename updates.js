async function watchUpdates() {
  if (!location.protocol.startsWith('http') || !('serviceWorker' in navigator)) return;
  try {
    const registration = await navigator.serviceWorker.register('./sw.js', {
      updateViaCache: 'none'
    });
    const announce = () => {
      if (registration.waiting && navigator.serviceWorker.controller) {
        document.getElementById('updateReady').hidden = false;
      }
    };
    const observe = () => registration.installing?.addEventListener('statechange', announce);
    registration.addEventListener('updatefound', observe);
    observe();
    announce();

    let lastCheck = Date.now();
    function check() {
      announce();
      if (document.hidden || !navigator.onLine || Date.now() - lastCheck < 60000) return;
      lastCheck = Date.now();
      registration.update().catch(() => { lastCheck = 0; });
    }
    document.addEventListener('visibilitychange', check);
    window.addEventListener('online', check);
    setInterval(check, 3600000);
  } catch {
    document.getElementById('offlineWarning').hidden = false;
  }
}
watchUpdates();
