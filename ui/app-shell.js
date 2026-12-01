/* Browser chrome controls only. No wallet, identity or game state is stored here. */
(() => {
  const listeners = new Set();
  const preview = window.KING_RICO_PREVIEW_APP === true;
  const standalone = matchMedia('(display-mode: standalone)');
  const fullscreenDisplay = matchMedia('(display-mode: fullscreen)');
  let installPrompt = null;
  const fullscreenElement = () => document.fullscreenElement || document.webkitFullscreenElement;
  // A browser API fullscreen session is not an installed application.
  const installedAtLaunch = standalone.matches || navigator.standalone === true || (fullscreenDisplay.matches && !fullscreenElement());
  const isInstalled = () => installedAtLaunch || standalone.matches || navigator.standalone === true;
  const snapshot = () => ({
    installed: isInstalled(),
    fullscreen: !!fullscreenElement(),
    displayFullscreen: fullscreenDisplay.matches,
    canInstall: !preview,
    canFullscreen: !!(document.fullscreenEnabled || document.webkitFullscreenEnabled)
  });
  const emit = () => listeners.forEach(listener => listener(snapshot()));
  addEventListener('beforeinstallprompt', event => {
    event.preventDefault(); installPrompt = event; emit();
  });
  addEventListener('appinstalled', () => { installPrompt = null; emit(); });
  document.addEventListener('fullscreenchange', emit);
  document.addEventListener('webkitfullscreenchange', emit);
  standalone.addEventListener('change', emit);
  fullscreenDisplay.addEventListener('change', emit);
  async function enterFullscreen() {
    const root = document.documentElement;
    if (root.requestFullscreen) return root.requestFullscreen({navigationUI:'hide'});
    return root.webkitRequestFullscreen.call(root);
  }
  function stopAutoFullscreen() { document.removeEventListener('click', enterOnPlay); }
  function enterOnPlay(event) {
    if (!event.isTrusted || !event.target?.closest?.('.park-circus-stage,.park-wheel-scene')) return;
    if (event.target.closest('a,[role="dialog"],.kr-hud-row,.kr-menu-button')) return;
    // Run after the game's click handler, within the SAME real user gesture.
    // Header/login/install/menu controls keep their own activation, even nested.
    if (!snapshot().canFullscreen) return;
    stopAutoFullscreen();
    if (fullscreenElement() || fullscreenDisplay.matches) return;
    enterFullscreen().then(emit).catch(() => {}); // Manual menu remains available.
  }
  if (/Android/i.test(navigator.userAgent) && navigator.maxTouchPoints > 0 && !fullscreenDisplay.matches)
    document.addEventListener('click', enterOnPlay);
  function instructions() {
    const ios = /iPad|iPhone|iPod/.test(navigator.userAgent) || navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1;
    return ios
      ? 'No Safari, toque em Compartilhar e depois em Adicionar à Tela de Início. Se aparecer, deixe Abrir como App ligado.'
      : 'No menu do navegador (⋮), escolha Instalar app ou Adicionar à tela inicial. O atalho terá o nome Fortune Circus.';
  }
  window.KingRicoApp = {
    snapshot,
    watch(listener) { listeners.add(listener); listener(snapshot()); return () => listeners.delete(listener); },
    async toggleFullscreen() {
      stopAutoFullscreen(); // Honor a deliberate exit; never immediately re-enter.
      if (!snapshot().canFullscreen) return instructions();
      try {
        if (fullscreenElement()) await (document.exitFullscreen || document.webkitExitFullscreen).call(document);
        else await enterFullscreen();
        return '';
      } catch { return 'Não foi possível abrir em tela cheia. ' + instructions(); }
    },
    async install() {
      if (preview) return 'Abra o jogo oficial para instalar no celular.';
      if (isInstalled()) return 'Fortune Circus já está aberto como aplicativo.';
      if (!installPrompt) return instructions();
      const prompt = installPrompt; installPrompt = null;
      try {
        await prompt.prompt();
        const choice = await prompt.userChoice;
        return choice.outcome === 'accepted' ? 'Depois de instalar, abra Fortune Circus pelo ícone do celular.' : instructions();
      } catch { return instructions(); }
    }
  };
  // Network-only worker: never cache balances, game pages or Google login.
  if (!preview && 'serviceWorker' in navigator) {
    addEventListener('load', () => navigator.serviceWorker.register('/sw.js', {updateViaCache:'none'}).catch(() => {}), {once:true});
  }
})();
