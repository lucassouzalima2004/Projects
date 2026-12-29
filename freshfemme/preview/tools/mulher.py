"""Capa da FreshFemme: mulher em câmera térmica, de rosto virado (sem rosto, sem nada do corpo por dentro).

Parte de um quadro parado (mulher/quente.jpg, gerado no Higgsfield, fundo preto). O frio NÃO é outra imagem: é o
mesmo mapa de calor pintado com a paleta gelada, então o corpo nunca muda de forma entre o quente e o frio.
Gera SAIDA.mp4 e SAIDA.jpg (1º quadro). Precisa de ffmpeg (ou FFMPEG=caminho), numpy e opencv.

Dentro de freshfemme/preview:
    python3 tools/mulher.py desktop static/videos/freshfemme-capa-desktop.mp4
    python3 tools/mulher.py celular static/videos/freshfemme-capa-celular.mp4
    python3 tools/mulher.py reserva ../theme/assets/thermal-fallback.webp      (imagem parada, fundo transparente)
    ... --quadros 1,3,6 grava só esses segundos em PNG, para conferir

Tempo (8 s): quente e respirando; 1,8 s ela borrifa; o azul nasce no pescoço e toma o corpo até ~6 s.
"""
import os, subprocess, sys
import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FPS, DUR, SPRAY, COLD = 30, 8.0, 1.8, 6.2
# corpo no quadro: largura, altura, escala (px por unidade), x do corpo, y do alto do cabelo
FORMATS = {'desktop': (1280, 720, 0.625, 640, 26), 'celular': (720, 1280, 0.69, 362, 66), 'reserva': (1100, 1100, 0.92, 550, 40)}
UW, UH = 898, 1200                       # unidades em que os pontos abaixo foram marcados
BODY_X, HAIR_Y = 450, 80
NOZZLE, NECK = (311, 480), (440, 505)
ICE = [(0, '000000'), (.05, '03082a'), (.14, '0a1d66'), (.30, '0f46b0'), (.46, '1680dc'), (.60, '2bb0f2'), (.74, '6fd8fb'), (.88, 'b9f2ff'), (1, 'ffffff')]


def smooth(a, b, x):
    u = np.clip((x - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


def lut(stops):
    xs = [s for s, _ in stops]
    cs = np.array([[int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)] for _, c in stops])
    return np.stack([np.interp(np.linspace(0, 1, 1024), xs, cs[:, k]) for k in range(3)], 1).astype(np.float32)


def gray(a):
    return a[..., 0] * .33 + a[..., 1] * .55 + a[..., 2] * .12


def blur(a, r):
    return cv2.GaussianBlur(a, (0, 0), max(r, .3))


def place(img, fmt):
    W, H, s, cx, top = fmt
    k = s * UW / img.shape[1]
    small = cv2.resize(img, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    M = np.float32([[1, 0, cx - BODY_X * s], [0, 1, top - HAIR_Y * s]])
    return cv2.warpAffine(small, M, (W, H), flags=cv2.INTER_LINEAR)


def main():
    kind, out = sys.argv[1], sys.argv[2]
    fmt = FORMATS[kind]
    W, H, s, cx, top = fmt
    pt = lambda p: np.array([cx + (p[0] - BODY_X) * s, top + (p[1] - HAIR_Y) * s], np.float32)
    src = cv2.cvtColor(cv2.imread(os.path.join(HERE, 'mulher/quente.jpg')), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
    uy, ux = np.mgrid[0:src.shape[0], 0:src.shape[1]].astype(np.float32) * (UW / src.shape[1])
    src = np.clip((src - .045) / .955, 0, 1)
    lum = gray(src)
    solid = blur(smooth(.02, .09, src.max(2)), 3)
    # a blusa vira pele de calor: amacia as dobras do tronco, sem mexer em braços, mão, pescoço e contorno
    torso = np.zeros(src.shape[:2], np.float32)
    k = src.shape[1] / UW
    poly = np.array([[425, 640], [520, 580], [500, 700], [535, 860], [590, 980], [600, 1210], [290, 1210], [300, 1000], [300, 860], [350, 770]], np.float32) * k
    cv2.fillPoly(torso, [poly.astype(np.int32)], 1.0)
    torso = blur(torso, 16 * k)[..., None] * .82
    soften = lambda r: np.clip(blur(src * solid[..., None], r * k) / (blur(solid, r * k)[..., None] + 1e-3), 0, 1)
    src = src * (1 - torso) + (soften(15) * .4 + soften(70) * .6) * solid[..., None] * torso
    lum = gray(src)
    bottle = blur(smooth(.10, .28, src[..., 2] - src[..., 0]) * ((ux > 225) & (ux < 335) & (uy > 450) & (uy < 690)), 1.2 * k)
    cold = lut(ICE)[np.clip(lum * 1.02 * 1023, 0, 1023).astype(int)]
    cold = cold * (1 - bottle[..., None]) + src * bottle[..., None]
    hot, cold, body = place(src, fmt), place(cold, fmt), place(solid, fmt)

    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    base = top + (UH - HAIR_Y) * s                         # onde a imagem acaba: o corpo some antes disso
    fade = 1 - smooth(base - 250 * s, base - 12 * s, yy)
    nz, nk = pt(NOZZLE), pt(NECK)
    rng = np.random.default_rng(5)
    wob = cv2.resize(rng.random((7, 7)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) - .5
    dist = np.hypot((xx - nk[0]) * .92, yy - nk[1]) / s + wob * 95
    far = float(dist[body > .3].max())
    soft = 95.0
    n = 3400
    birth = SPRAY - .1 + rng.random(n) * .95
    life = .30 + rng.random(n) * .55
    spread, speed, size = rng.normal(0, 1, n), .75 + rng.random(n) * .5, rng.random(n)
    d = (nk - nz) / np.linalg.norm(nk - nz)
    nrm = np.array([-d[1], d[0]])
    length = np.linalg.norm(nk - nz)

    def frame(t):
        u = float(smooth(SPRAY + .15, COLD, t)) if t < COLD else 1.0
        r = u * (far + soft)
        m = 1 - smooth(r - soft, r, dist) if u > 0 else np.zeros_like(dist)
        # passagem quente → frio pelo violeta, como a escala da câmera térmica (sem faixa clara no meio)
        mm = m[..., None]
        f = hot * (1 - mm) + cold * mm
        mid = (4 * m * (1 - m))[..., None]
        f = f * (1 - .42 * mid) + gray(f)[..., None] * np.float32([.78, .36, 1.0]) * .62 * mid
        f = f * (1 + .035 * np.sin(2 * np.pi * t / 3.6))
        # respiração e balanço: o corpo mexe pouco, preso embaixo
        up = np.clip((base - yy) / (base - top), 0, 1)
        sway = 5.0 * s * np.sin(2 * np.pi * t / 7.2 - .5) * up ** 1.6
        br = np.sin(2 * np.pi * t / 3.6)
        chest = np.exp(-((yy - (top + 700 * s)) / (230 * s)) ** 2)
        mx = xx - sway - (xx - cx) * .010 * br * chest
        my = yy + 3.0 * s * br * smooth(.15, .7, up)
        z = 1 + .035 * smooth(0, DUR, t)
        mx, my = cx + (mx - cx) / z, H * .42 + (my - H * .42) / z
        f = cv2.remap(f.astype(np.float32), mx.astype(np.float32), my.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT)
        f = np.clip(f, 0, 1)
        f = 1 - (1 - f) * (1 - .30 * np.clip(blur(f, 26 * s), 0, 1))     # brilho suave em volta
        f *= fade[..., None]
        # névoa do spray: sai do bico, abre em cone e se desfaz no pescoço
        age = (t - birth) / life
        on = (age > 0) & (age < 1)
        if on.any():
            a = age[on]
            go = np.minimum(1 - (1 - a) ** 2.2, 1) * speed[on] * 1.02
            p = nz + d * (length * go)[:, None] + nrm * (spread[on] * (2 + 24 * go) * s)[:, None] + np.array([0, 1]) * (10 * a * a * s)[:, None]
            al = smooth(0, .08, a) * (1 - a) ** .8 * (s / .8) ** 2
            acc, dots = np.zeros((H, W), np.float32), np.zeros((H, W), np.float32)
            px, py = p[:, 0].astype(int), p[:, 1].astype(int)
            ok = (px >= 0) & (px < W) & (py >= 0) & (py < H)
            np.add.at(acc, (py[ok], px[ok]), al[ok])
            big = ok & (size[on] > .8)
            np.add.at(dots, (py[big], px[big]), al[big])
            haze = blur(acc, 11 * s) * 1.5 + blur(acc, 3.5 * s) * .42
            mist = np.clip(haze + blur(dots, .8) * 1.3 / (s / .8) ** 2, 0, .8)[..., None]
            f = 1 - (1 - f) * (1 - mist * np.float32([.80, .95, 1.0]))
        return np.clip(f, 0, 1)

    save = lambda p, f, q=None: cv2.imwrite(p, cv2.cvtColor((f * 255 + .5).astype(np.uint8), cv2.COLOR_RGB2BGR), q or [])
    if kind == 'reserva':
        f = frame(3.6)
        a = np.clip(f.max(2) * 1.6, 0, 1)[..., None]
        rgba = np.concatenate([np.clip(f / np.maximum(a, 1e-3), 0, 1)[..., ::-1], a], 2)
        cv2.imwrite(out, (rgba * 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 88])
        return
    if '--quadros' in sys.argv:
        for q in sys.argv[sys.argv.index('--quadros') + 1].split(','):
            save(f'{out[:-4]}-{q}.png', frame(float(q)))
        return
    save(out[:-4] + '.jpg', frame(0), [cv2.IMWRITE_JPEG_QUALITY, 88])
    ff = subprocess.Popen([os.environ.get('FFMPEG', 'ffmpeg'), '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                           '-i', '-', '-an', '-vf', 'noise=alls=2:allf=t', '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'slow', '-crf', '20',
                           '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        ff.stdin.write((frame(i / FPS) * 255 + .5).astype(np.uint8).tobytes())
    ff.stdin.close()
    sys.exit(ff.wait())


if __name__ == '__main__':
    main()
