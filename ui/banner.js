/* Banner retired: all game scenes use the full available viewport. */
(() => {
  document.documentElement.classList.remove('kr-banner-enabled');
  document.documentElement.style.setProperty('--kr-banner-height','0px');
  window.KingRicoViewport={get height(){return Math.max(1,window.innerHeight||document.documentElement.clientHeight);}};
  document.getElementById('kr-ad-banner')?.remove();
})();
