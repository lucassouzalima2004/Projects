/*
 * Capa com o avatar de mulher sem rosto: grava em vídeo a cena 3D do próprio tema (theme/assets/thermal.js).
 * No ar vai o vídeo, e não o WebGL, para não pesar a rolagem e tocar igual no iPhone.
 *
 *   PUPPETEER=<pasta do puppeteer-core> FFMPEG=<ffmpeg> node tools/avatar.mjs desktop|celular|reserva SAIDA.mp4 [--quadros 0,3,5]
 *
 * Com --quadros grava só esses segundos em PNG (SAIDA-<s>.png), para conferir antes de renderizar tudo.
 * Usa o Google Chrome instalado. O .jpg da capa sai ao lado do .mp4.
 */
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const [formato, saida, flag, lista] = process.argv.slice(2);
const FORMATOS = {
  desktop: { w: 1280, h: 720, fl: 2.45, targetY: 1.32 },
  celular: { w: 720, h: 1280, fl: 1.95, targetY: 1.165 },
  reserva: { w: 1100, h: 1100, fl: 2.45, targetY: 1.32, transparente: true }, // theme/assets/thermal-fallback.webp
};
const f = FORMATOS[formato];
const FPS = 30, DUR = 8, SS = 2; // desenha no dobro do tamanho e reduz: contorno liso
const ffmpeg = process.env.FFMPEG || 'ffmpeg';
const mod = await import(pathToFileURL(path.join(process.env.PUPPETEER, 'lib/esm/puppeteer/puppeteer-core.js')));
const browser = await mod.default.launch({
  executablePath: process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist'],
});
const page = await browser.newPage();
page.on('console', (m) => console.log('[pagina]', m.text()));
await page.setContent('<body style="margin:0;background:#000"><div data-thermal style="width:600px;height:400px"><canvas data-thermal-canvas style="width:100%;height:100%"></canvas></div></body>');
// guarda o desenho até a captura
await page.evaluate(() => {
  const get = HTMLCanvasElement.prototype.getContext;
  HTMLCanvasElement.prototype.getContext = function (t, o) { return get.call(this, t, { ...o, preserveDrawingBuffer: true }); };
});
await page.addScriptTag({ path: path.join(here, '../../theme/assets/thermal.js') });
await page.evaluate((f, SS) => {
  const s = window.__thermalScenes[0];
  s.stop = true; s.sensor = 0;
  s.resize = () => {};
  s.canvas.width = f.w * SS; s.canvas.height = f.h * SS;
  s.gl.viewport(0, 0, f.w * SS, f.h * SS);
  s.fl = f.fl; s.targetY = f.targetY;
  const out = document.createElement('canvas'); out.width = f.w; out.height = f.h;
  const c = out.getContext('2d'); c.imageSmoothingQuality = 'high';
  window.quadro = (t) => {
    s.renderAt(t, t);
    c.clearRect(0, 0, f.w, f.h);
    if (!f.transparente) { c.fillStyle = '#000'; c.fillRect(0, 0, f.w, f.h); }
    c.drawImage(s.canvas, 0, 0, f.w, f.h);
    return out.toDataURL('image/png').split(',')[1];
  };
}, f, SS);
const quadro = async (t) => Buffer.from(await page.evaluate((t) => window.quadro(t), t), 'base64');
const base = saida.replace(/\.mp4$/, '');

if (flag === '--quadros') {
  for (const t of lista.split(',')) fs.writeFileSync(`${base}-${t}.png`, await quadro(+t));
} else {
  const ff = spawn(ffmpeg, ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', FPS, '-i', '-', '-c:v', 'libx264', '-preset', 'slow',
    '-crf', '21', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-an', saida], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let i = 0; i < FPS * DUR; i++) if (!ff.stdin.write(await quadro(i / FPS))) await once(ff.stdin, 'drain');
  ff.stdin.end();
  const [code] = await once(ff, 'close');
  if (code) throw new Error('ffmpeg ' + code);
  spawn(ffmpeg, ['-v', 'error', '-y', '-i', saida, '-frames:v', '1', '-q:v', '3', `${base}.jpg`], { stdio: 'inherit' });
}
await browser.close();
