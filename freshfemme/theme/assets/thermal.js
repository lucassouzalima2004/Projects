/*
 * FreshFemme — capa térmica.
 *
 * A mulher é um vídeo (fundo preto): começa quente, borrifa o spray no pescoço e o azul desce pelo corpo. Este
 * arquivo acompanha o tempo do vídeo com o termômetro, a palavra calor → frescor e as cores de fundo.
 * Sem vídeo escolhido, a capa mostra a imagem parada da mesma mulher, já no frescor.
 *
 * Uso: <div data-thermal data-thermal-video data-temp-hot="38.4" data-temp-cold="31.2">. O elemento recebe as
 * classes is-hot / is-spraying / is-cold e o evento "thermal:phase" a cada mudança de fase.
 */
(() => {
  'use strict';

  const easeOut = (x) => 1 - Math.pow(1 - x, 3);
  const seg = (t, a, b) => Math.min(1, Math.max(0, (t - a) / (b - a)));

  // permite que o preview/screenshot congele um instante: window.__thermalAt(seconds)
  window.__thermalScenes = [];
  window.__thermalAt = (t) => window.__thermalScenes.forEach((s) => { s.visible = false; s.renderAt(t, t); });

  class StillScene {
    constructor(root) {
      const cold = parseFloat(root.dataset.tempCold || '31.2');
      const readout = root.querySelector('[data-thermal-temp]');
      const bar = root.querySelector('[data-thermal-bar]');
      root.classList.add('thermal--fallback', 'is-cold');
      root.style.setProperty('--coolness', '1');
      if (readout) readout.textContent = cold.toFixed(1).replace('.', ',');
      if (bar) bar.style.setProperty('--level', '0');
    }

    renderAt() {}
  }

  // quente até o borrifo, esfriando até o segundo em que ela termina de gelar
  class VideoScene {
    constructor(root) {
      this.root = root;
      this.readout = root.querySelector('[data-thermal-temp]');
      this.bar = root.querySelector('[data-thermal-bar]');
      this.hot = parseFloat(root.dataset.tempHot || '38.4');
      this.coldTemp = parseFloat(root.dataset.tempCold || '31.2');
      this.sprayAt = parseFloat(root.dataset.videoSpray || '2');
      this.coldAt = Math.max(this.sprayAt + 0.5, parseFloat(root.dataset.videoCold || '7'));
      this.reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
      this.phase = '';
      this.visible = true;
      const videos = Array.from(root.querySelectorAll('video.hero-thermal__video'));
      const mobile = window.matchMedia('(max-width: 749px)').matches;
      const want = mobile ? 'hero-thermal__video--mobile' : 'hero-thermal__video--desktop';
      const video = videos.find((v) => v.classList.contains(want)) || videos[0];
      if (!video) return;
      // o vídeo do outro tamanho de tela sai da página antes de baixar qualquer coisa
      videos.forEach((v) => v !== video && v.remove());
      this.video = video;
      root.classList.add('thermal--ready', 'thermal--video');
      video.muted = true;
      video.playsInline = true;
      // dentro do slider ele toca uma vez e a capa segue para os banners; sozinho, repete
      video.loop = !root.closest('[data-hero-slider]');
      video.preload = 'auto';
      video.addEventListener('loadedmetadata', () => root.dispatchEvent(new CustomEvent('thermal:duration', { detail: { duration: video.duration } })));
      video.addEventListener('ended', () => root.dispatchEvent(new CustomEvent('thermal:ended')));
      video.addEventListener('play', () => requestAnimationFrame(this.tick));
      this.tick = this.tick.bind(this);
      this.render(0);
      if (this.reduced) return; // fica no primeiro quadro, sem tocar
      root.addEventListener('thermal:restart', () => {
        this.render(0);
        if (this.clock) return this.runClock();
        video.currentTime = 0;
        this.play();
      });
      if ('IntersectionObserver' in window) {
        new IntersectionObserver(([entry]) => {
          this.visible = entry.isIntersecting;
          if (this.visible) this.play();
          else video.pause();
        }).observe(root);
      }
      this.play();
    }

    play() {
      if (!this.visible || this.clock || this.video.ended) return;
      const p = this.video.play();
      if (p && p.catch) p.catch((e) => { if (e && e.name === 'NotAllowedError') this.runClock(); });
    }

    // Modo Pouca Energia do iPhone: o video-ios.js mostra o MP4 como imagem animada e o vídeo não avisa o tempo;
    // este relógio mantém o termômetro andando e passa a capa para os banners no fim
    runClock() {
      const length = this.video.duration || this.clockLength || 8;
      this.clockLength = length;
      const start = performance.now();
      this.clock = start;
      const step = (now) => {
        if (this.clock !== start) return;
        const t = Math.min(length, Math.max(0, (now - start) / 1000));
        this.render(t);
        if (t < length) requestAnimationFrame(step);
        else this.root.dispatchEvent(new CustomEvent('thermal:ended'));
      };
      requestAnimationFrame(step);
    }

    tick() {
      this.render(this.video.currentTime);
      if (!this.video.paused && !this.video.ended) requestAnimationFrame(this.tick);
    }

    render(t) {
      const coolness = t < this.sprayAt ? 0 : easeOut(seg(t, this.sprayAt, this.coldAt));
      const phase = t < this.sprayAt ? 'hot' : t < this.sprayAt + 0.8 ? 'spraying' : 'cold';
      if (phase !== this.phase) {
        this.root.classList.remove('is-' + this.phase);
        this.phase = phase;
        this.root.classList.add('is-' + phase);
        this.root.dispatchEvent(new CustomEvent('thermal:phase', { detail: { phase } }));
      }
      const temp = this.hot + (this.coldTemp - this.hot) * coolness;
      if (this.readout) this.readout.textContent = temp.toFixed(1).replace('.', ',');
      if (this.bar) this.bar.style.setProperty('--level', (1 - coolness).toFixed(3));
      this.root.style.setProperty('--coolness', coolness.toFixed(3));
    }

    // usado por __thermalAt nas capturas de tela
    renderAt(t) {
      if (!this.video) return;
      this.video.pause();
      this.video.currentTime = t;
      this.render(t);
    }
  }

  const boot = () => {
    document.querySelectorAll('[data-thermal]:not(.thermal--ready):not(.thermal--fallback)').forEach((el) => {
      window.__thermalScenes.push(el.hasAttribute('data-thermal-video') ? new VideoScene(el) : new StillScene(el));
    });
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
  document.addEventListener('shopify:section:load', boot);
})();
