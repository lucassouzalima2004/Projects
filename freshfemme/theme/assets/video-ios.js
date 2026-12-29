/*! video-ios.js (Genial Up) — vídeo de fundo tocando no iPhone, inclusive no Modo Pouca Energia.
 * Incluir uma vez por página:  <script src="/video-ios.js" defer></script>
 *
 * Vídeo com autoplay (ou data-ios) fica por conta do kit:
 * - garante muted + playsinline (sem os dois o iPhone não toca sozinho);
 * - data-src: o arquivo só é pedido perto da tela; toca visível e pausa fora dela.
 * Vídeo sem autoplay continua com o script do próprio site (hover, lazy...): o kit não dá play nele.
 * Em qualquer caso, se o iPhone recusar o play (Modo Pouca Energia, Pouco Uso de Dados), o MP4 vira o fundo do
 *   próprio <video>: o Safari anima MP4 usado como imagem, sem depender de autoplay, e o layout não muda;
 * - vídeo com controls ou data-audio não é trocado: se o autoplay for recusado, ele ganha os controles nativos.
 * Para um vídeo ficar de fora: data-sem-ios.
 */
(() => {
  if (window.videoIOS) return;
  const iOS = /iP(hone|ad|od)/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  const MP4 = /\.(mp4|m4v|mov)(\?|#|$)/i;
  const visivel = (v) => {
    const r = v.getBoundingClientRect();
    return r.width > 0 && r.height > 0 && r.bottom > 0 && r.top < innerHeight;
  };
  const decorativo = (v) => !v.controls && !v.hasAttribute('data-audio');
  const fora = (v) => v.hasAttribute('data-sem-ios');
  const automatico = (v) => !fora(v) && (v.autoplay || v.hasAttribute('autoplay') || v.hasAttribute('data-ios'));
  const WEBM = /\.webm(\?|#|$)/i;
  // arquivo para o fundo: o que o navegador já escolheu (versão mobile, blob: já baixado) se não for WebM;
  // senão um MP4 da lista; senão qualquer um que não seja WebM (vídeo de CMS sem extensão)
  const sorgente = (v) => {
    if (v.currentSrc && (MP4.test(v.currentSrc) || /^blob:/.test(v.currentSrc))) return v.currentSrc;
    const todos = [v.currentSrc, v.getAttribute('src'), v.dataset.src, ...[...v.querySelectorAll('source')].map((s) => s.getAttribute('src') || s.dataset.src)].filter(Boolean);
    return todos.find((s) => MP4.test(s)) || todos.find((s) => !WEBM.test(s)) || '';
  };
  // o fundo vai numa regra de CSS (não no style do elemento): há site que reescreve o style do vídeo a cada quadro
  let folha, conta = 0;
  const regra = (v, css) => {
    if (!folha) {
      folha = document.createElement('style');
      folha.id = 'video-ios';
      document.head.appendChild(folha);
    }
    v.dataset.iosN = ++conta;
    folha.textContent += `video[data-ios-n="${conta}"]{${css}}\n`;
  };
  const attivi = new Set();
  let recusou = false;
  // qualquer play() recusado, do kit ou do próprio site, troca o vídeo pelo fundo animado
  const playOriginal = HTMLMediaElement.prototype.play;
  HTMLMediaElement.prototype.play = function () {
    const p = playOriginal.call(this);
    if (p && p.catch && this instanceof HTMLVideoElement && !fora(this))
      p.catch((e) => {
        if (e && e.name === 'NotAllowedError' && this.muted) {
          recusou = true;
          comoImagem(this);
        }
      });
    return p;
  };

  function prepara(v) {
    v.muted = true;
    v.defaultMuted = true;
    v.playsInline = true;
    v.setAttribute('muted', '');
    v.setAttribute('playsinline', '');
    v.setAttribute('webkit-playsinline', '');
    // no iPhone o MP4 (H.264) vem antes do WebM: VP9 em iPhone antigo trava ou nem toca
    if (iOS) {
      const fonti = [...v.querySelectorAll('source')];
      const mp4 = fonti.filter((s) => MP4.test(s.getAttribute('src') || s.dataset.src || '') || /mp4/i.test(s.type));
      if (mp4.length && mp4.length < fonti.length && fonti[0] !== mp4[0]) {
        for (let i = mp4.length - 1; i >= 0; i--) v.insertBefore(mp4[i], v.firstChild);
        if (v.currentSrc) v.load();
      }
    }
  }
  function carica(v) {
    let mudou = false;
    if (!v.getAttribute('src') && v.dataset.src) {
      v.setAttribute('src', v.dataset.src);
      mudou = true;
    }
    v.querySelectorAll('source[data-src]').forEach((s) => {
      s.setAttribute('src', s.dataset.src);
      s.removeAttribute('data-src');
      mudou = true;
    });
    if (mudou) v.load();
  }
  function comoImagem(v) {
    if (v.__ios) return;
    if (!decorativo(v)) {
      v.controls = true;
      return;
    }
    const src = sorgente(v);
    if (!src) return;
    v.__ios = true;
    const url = new URL(src, location.href).href;
    const prova = new Image();
    prova.onload = () => {
      const cs = getComputedStyle(v);
      const fit = cs.objectFit;
      v.pause();
      const tam = fit === 'contain' ? 'contain' : fit === 'fill' ? '100% 100%' : 'cover';
      regra(v, `background:url("${url.replace(/"/g, '%22')}") ${cs.objectPosition}/${tam} no-repeat !important`);
      // o <video> vazio fica transparente e deixa o fundo animado aparecer
      v.removeAttribute('poster');
      v.removeAttribute('src');
      v.querySelectorAll('source').forEach((s) => s.remove());
      v.load();
      v.dataset.ios = 'imagem';
      // se o próprio site tentar recolocar o arquivo ou dar play, ignora: o fundo animado continua
      v.play = () => Promise.resolve();
      Object.defineProperty(v, 'src', { configurable: true, get: () => '', set: () => {} });
      new MutationObserver(() => {
        if (v.getAttribute('src')) {
          v.removeAttribute('src');
          v.load();
        }
      }).observe(v, { attributes: true, attributeFilter: ['src'] });
      // muitos sites só mostram o vídeo (ou tiram o pôster de cima) quando ele avisa que começou a tocar
      for (const t of ['loadedmetadata', 'loadeddata', 'canplay', 'canplaythrough', 'play', 'playing']) v.dispatchEvent(new Event(t));
      requestAnimationFrame(() => {
        const c = getComputedStyle(v);
        if (c.opacity === '0') v.style.setProperty('opacity', '1', 'important');
        if (c.visibility === 'hidden') v.style.setProperty('visibility', 'visible', 'important');
      });
    };
    prova.onerror = () => {
      v.__ios = false;
      v.controls = true;
    };
    prova.src = url;
  }
  function tocca(v) {
    if (v.__ios) return;
    carica(v);
    v.play()?.catch?.(() => {});
    clearTimeout(v.__t);
    // no iPhone, autoplay recusado às vezes não rejeita a promessa: o vídeo só fica parado
    if (iOS)
      v.__t = setTimeout(() => {
        if (!v.__ios && v.paused && visivel(v) && attivi.has(v)) comoImagem(v);
      }, 3500);
  }
  const io = new IntersectionObserver(
    (entries) => {
      for (const en of entries) {
        const v = en.target;
        if (en.isIntersecting) {
          attivi.add(v);
          tocca(v);
        } else {
          attivi.delete(v);
          clearTimeout(v.__t);
          if (!v.__ios && !v.paused) v.pause();
        }
      }
    },
    { rootMargin: '25% 0px' },
  );
  function osserva(root) {
    (root || document).querySelectorAll('video').forEach((v) => {
      if (v.__vio || !automatico(v)) return;
      v.__vio = true;
      prepara(v);
      io.observe(v);
    });
  }
  const sblocca = () => {
    if (recusou) attivi.forEach(tocca);
  };
  ['touchend', 'click', 'keydown'].forEach((t) => addEventListener(t, sblocca, { capture: true, passive: true }));
  document.addEventListener('visibilitychange', () => !document.hidden && attivi.forEach(tocca));
  addEventListener('pageshow', () => attivi.forEach(tocca));
  osserva();
  new MutationObserver(() => osserva()).observe(document.documentElement, { childList: true, subtree: true });
  window.videoIOS = { osserva };
})();
