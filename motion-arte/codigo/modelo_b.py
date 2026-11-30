"""Modelo B: "pôster riso". Um estudo mais estilizado, com a line art no papel branco e os textos sempre por cima.

Técnicas novas (em relação ao Modelo A):
  1. Filtro risográfico: o quadro é reimpresso em 2 tintas (vermelha e preta); a vermelha sai desalinhada e treme.
  2. Retícula (halftone): padrões da arte viram bolinhas que pulsam na batida.
  3. Tipografia gigante com 'smear' (rastro de borrão nas letras rápidas).
  4. Recorte de papel em stop-motion: a peça pula entre poses antes de assentar.
  5. Espirais procedurais desenhadas à mão, no mesmo traço das suas espirais.
  6. Texto vazado: letras gigantes preenchidas pelos seus grafismos rolando.
  7. Eco (onion skin): cópias vermelhas atrasadas seguem a peça em movimento.
  8. Transição de tinta que se espalha (ink bleed) e recua revelando a próxima cena.
"""
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw

import motor as m
from motor import W, H, FPS, VERM, PRETO, CREME
import teste_motion as base

BRANCO = (255, 255, 255)
TOTAL = 15.0; BEAT = 0.5
CORTES = [0.0, 3.0, 6.0, 9.5, 12.5, TOTAL]
TRANS = 0.5
IMPACTOS = [1.0, 3.0, 6.0, 9.5, 12.5]

TX = m.Textos()
TX.add("EM 2 TINTAS", 1.0, 2.45, W / 2, H * 0.64, 120, BRANCO, PRETO, -5)
TX.add("TEM ALMA", 4.4, 5.75, W / 2, H * 0.78, 120, BRANCO, VERM, -3)
TX.add("RASTRO", 10.9, 12.25, W / 2, H * 0.20, 120, CREME, PRETO, 3)
TX.add("SEGUE PRA MAIS", 13.6, 15.0, W / 2, H * 0.75, 110, BRANCO, PRETO, -3)


def papel():
    return m.fundo(BRANCO)


def pulso_beat(t):
    b = t / BEAT
    return np.exp(-(b - np.floor(b)) * 5)


# ---------------------------------------------------------------- utilidades da cena
_LETRAS = {}


def letra_rgba(c, tam, cor=PRETO):
    k = (c, tam, cor)
    if k not in _LETRAS:
        f = m._fonte("Anton-Regular.ttf", tam)
        x0, y0, x1, y1 = f.getbbox(c)
        im = Image.new("RGBA", (x1 - x0 + 40, y1 - y0 + 40), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((20 - x0, 20 - y0), c, font=f, fill=cor + (255,))
        _LETRAS[k] = np.asarray(im).astype(np.float32) / 255
    return _LETRAS[k]


def palavra_gigante(img, txt, cy, t, t0, tam=560, passo=0.12, sai=None):
    """Cada letra sobe de baixo com rastro de borrão (smear) e assenta com overshoot."""
    larg = [letra_rgba(c, tam).shape[1] - 30 for c in txt]
    x = W / 2 - sum(larg) / 2
    for i, c in enumerate(txt):
        rgba = letra_rgba(c, tam)
        ti = t0 + i * passo
        k = m.overshoot((t - ti) / 0.3) if t >= ti else 0
        y = cy + (1 - k) * 900
        if sai is not None and t > sai:
            y -= m.sai_rapido((t - sai - i * 0.05) / 0.25) * 1600
        if t >= ti:
            vel = abs((1 - k) * 900)
            for e in (3, 2, 1):  # smear: cópias esticadas e transparentes atrás da letra
                if vel > 60:
                    m.colar(img, rgba, x + larg[i] / 2, y + e * vel * 0.12, 1.0, 0, 0.18)
            m.colar(img, rgba, x + larg[i] / 2, y, 1.0, (i % 2 * 2 - 1) * 3, 1.0)
        x += larg[i]


def espiral(img, cx, cy, r, voltas, p, t, cor=(0.03, 0.03, 0.03), esp=9, giro=0.0, semente=0):
    """Espiral desenhada à mão até a fração p; treme em 12 fps."""
    if p <= 0:
        return
    th = np.linspace(0, voltas * 2 * np.pi, int(voltas * 90))
    th = th[: max(2, int(len(th) * min(1, p)))]
    rr = r * th / (voltas * 2 * np.pi)
    rng = np.random.default_rng(semente + int(m.pisar(t) * 12))
    j = rng.normal(0, 2.2, (len(th), 2))
    pts = np.stack([cx + rr * np.cos(th + giro), cy + rr * np.sin(th + giro)], 1) + j
    cv2.polylines(img, [pts.astype(np.int32)], False, cor, esp, cv2.LINE_AA)


# ---------------------------------------------------------------- cenas
def cena_poster(t):
    img = papel()
    lab = m.carregar("Fundo 4.png", W, H)  # labirinto: o vermelho vira retícula
    y0, x0 = (lab.shape[0] - H) // 2, (lab.shape[1] - W) // 2
    lab = lab[y0:y0 + H, x0:x0 + W]
    val = cv2.GaussianBlur(lab[..., 3] * (lab[..., 0] > 0.5), (0, 0), 8)
    val = np.roll(val, int(m.pisar(t) * 40), 0)
    dots = m.meio_tom(val * 0.75, 30, 0.75 + 0.35 * pulso_beat(t))
    img = img * (1 - dots[..., None]) + np.array([0.91, 0.02, 0.02]) * dots[..., None]
    palavra_gigante(img, "ARTE", H * 0.40, t, 0.05, sai=2.45)
    return img


def cena_recorte(t):
    img = papel()
    for i, (cx, cy, r, v, giro) in enumerate([(220, 420, 170, 3.5, 0.0), (880, 520, 140, 3, 1.0), (190, 1350, 150, 3, 2.0), (900, 1300, 190, 4, 0.5)]):
        cor = (0.91, 0.02, 0.02) if i % 2 else (0.03, 0.03, 0.03)
        espiral(img, cx, cy, r, v, m.suave((t - 0.1 - i * 0.15) / 0.9), t, cor, 10, giro + t * (0.8 if i % 2 else -0.8), semente=i * 13)
    rec = m.recorte("ChatGPT Image 5 de fev. de 2026, 13_59_05.png", alt=1050)
    # stop-motion: 3 poses 'erradas' antes de assentar (cada uma dura 2 quadros de 12 fps)
    poses = [(W * 0.25, H * 0.30, 0.7, -25), (W * 0.70, H * 0.38, 0.85, 18), (W * 0.42, H * 0.55, 0.95, -9), (W * 0.5, H * 0.47, 1.0, 0)]
    k = min(len(poses) - 1, int(m.pisar(t) * 12 / 2))
    x, y, e, r = poses[k]
    if k == len(poses) - 1:
        r = 3 * np.sin(m.pisar(t) * 2.5); y += -abs(np.sin(m.pisar(t) * np.pi * 2)) * 18
    m.colar(img, m.ferver(rec, t, 1.8), x, y, e, r)
    return img


def cena_vazado(t):
    img = papel()
    fonte = m._fonte("Anton-Regular.ttf", 400)
    masc = Image.new("L", (W, H), 0); d = ImageDraw.Draw(masc)
    for txt, y in (("MOVI", H * 0.27), ("MENTO", H * 0.50)):
        x0, y0, x1, y1 = fonte.getbbox(txt); s = min(1.0, (W - 60) / (x1 - x0))
        f2 = m._fonte("Anton-Regular.ttf", int(400 * s))
        x0, y0, x1, y1 = f2.getbbox(txt)
        d.text(((W - (x1 - x0)) / 2 - x0, y - y0), txt, font=f2, fill=255)
    a = np.asarray(masc).astype(np.float32) / 255
    pul = 1 + 0.04 * pulso_beat(t)
    M = cv2.getRotationMatrix2D((W / 2, H * 0.45), -4, pul * m.overshoot(t / 0.35))
    a = cv2.warpAffine(a, M, (W, H))
    # sombra em retícula vermelha deslocada
    som = np.roll(np.roll(a, 26, 0), 20, 1)
    dots = m.meio_tom(som, 18, 1.0) * (1 - a)
    img = img * (1 - dots[..., None]) + np.array([0.91, 0.02, 0.02]) * dots[..., None]
    # dentro das letras: os grafismos rolando (preto no branco)
    pad = papel()
    for cx, vel, nome in ((W * 0.17, 300, "Ilustração_Sem_Título 3.png"), (W * 0.5, -260, "Ilustração_Sem_Título 2.png"), (W * 0.83, 340, "Ilustração_Sem_Título 4.png")):
        peca = m.carregar(nome, None, H + 200, True); h = peca.shape[0]
        off = (m.pisar(t) * vel) % h
        for k in (-1, 0, 1):
            m.colar(pad, peca, cx, off + k * h, 1.0, 0, 1.0, (0.5, 0.0))
    contorno = cv2.dilate(a, np.ones((15, 15), np.uint8)) - a
    img = img * (1 - a[..., None]) + pad * a[..., None]
    img = img * (1 - np.clip(contorno, 0, 1)[..., None])
    return img


def cena_eco(t):
    img = papel()
    peca = m.desenhar("37.png", m.suave(t / 1.0), larg=900)
    peca = m.ferver(peca, t, 2.0)
    traj = lambda tt: (W * 0.5 + 330 * np.sin(m.pisar(tt) * 2.2), H * 0.42 + 130 * np.sin(m.pisar(tt) * 4.4))
    if t > 1.0:
        verm = m.recolorir(peca, VERM)
        for i, op in ((4, 0.15), (3, 0.25), (2, 0.4), (1, 0.6)):  # eco (onion skin)
            x, y = traj(t - i * 0.12)
            m.colar(img, verm, x, y, 1.0, -6, op)
    x, y = traj(t if t > 1.0 else 1.0)
    m.colar(img, peca, x, y, 1.0, -6)
    if t > 1.6:
        rec = m.recorte("34.png", larg=1500)
        snap = [-30, 20, -8, 0][min(3, int((t - 1.6) * 12 / 2))]
        m.colar(img, m.ferver(rec, t, 1.5), W * 0.5, H * 0.64, 0.95 * m.pop(t, 1.6, 0.3), snap)
    return img


def cena_final(t):
    img = m.fundo(VERM)
    lab = m.carregar("Fundo 2.png", W + 200, H + 200)
    pr = m.fundo(PRETO); m.colar(pr, lab, W / 2, H / 2 + m.pisar(t) * 20)  # listras pretas por trás
    img = pr
    card = np.ones((1100, 900, 4), np.float32)  # cartão branco (a line art fica no branco)
    m.colar(img, card, W / 2, H * 0.42, m.overshoot(t / 0.35), -3 + 2 * np.sin(m.pisar(t) * 2))
    p = m.suave((t - 0.25) / 1.3)
    m.desenhar_com_caneta(img, "Ilustração_Sem_Título 6.png", p, W / 2, H * 0.42, 0.62 * m.overshoot(t / 0.35), -3 + 2 * np.sin(m.pisar(t) * 2), alt=1400, t=t)
    return img


CENAS = [cena_poster, cena_recorte, cena_vazado, cena_eco, cena_final]


def local(k, t):
    return t - CORTES[k] + (TRANS / 2 if k else 0)


def quadro(t):
    k = max(i for i in range(len(CENAS)) if CORTES[i] <= t)
    img = CENAS[k](local(k, t))
    for j in range(1, len(CORTES) - 1):  # tinta se espalha (0,25 s) e recua revelando a próxima cena (0,25 s)
        d = t - (CORTES[j] - TRANS / 2)
        if 0 <= d < TRANS:
            cor = np.array([0.03, 0.03, 0.03] if j % 2 else [0.91, 0.02, 0.02], np.float32)
            if d < TRANS / 2:
                mk = m.mancha_tinta(m.sai_rapido(d / (TRANS / 2)), W * (0.3 if j % 2 else 0.7), H * 0.4, semente=j)
            else:
                mk = 1 - m.mancha_tinta(m.sai_rapido((d - TRANS / 2) / (TRANS / 2)), W * (0.7 if j % 2 else 0.3), H * 0.6, semente=j + 9)
            img = img * (1 - mk) + cor * mk
    for ti in IMPACTOS:
        dd = t - ti
        if 0 <= dd < 0.15:
            img = m.tremer(img, 16 * (1 - dd / 0.15), int(t * FPS))
    img = m.riso(img, t, 7, papel=(1.0, 1.0, 1.0))  # reimpressão em 2 tintas
    img = TX.desenhar(img, t)  # textos por último
    return np.clip(img * 255, 0, 255).astype(np.uint8)


def trilha():
    base.CORTES = CORTES; base.IMPACTOS = IMPACTOS
    a = base.trilha()[: int(TOTAL * 44100)].copy()
    n = int(0.6 * 44100); a[-n:] *= np.linspace(1, 0, n)
    return a


def render(saida, quadros_teste=None):
    if quadros_teste:
        for t in quadros_teste:
            Image.fromarray(quadro(t)).save(f"/tmp/claude-0/-home-user/49285ffb-7f0d-5d3e-b525-b06b6e4f7f75/scratchpad/b_{t:05.2f}.jpg")
        return
    wav = "/tmp/claude-0/-home-user/49285ffb-7f0d-5d3e-b525-b06b6e4f7f75/scratchpad/trilha_b.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", "44100", "-ac", "1", "-i", "-", wav], input=trilha().astype(np.float32).tobytes(), check=True)
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
                          "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-af", "loudnorm=I=-14:TP=-1.5",
                          "-c:a", "aac", "-b:a", "192k", "-shortest", saida], stdin=subprocess.PIPE)
    for f in range(int(TOTAL * FPS)):
        p.stdin.write(quadro(f / FPS).tobytes())
    p.stdin.close(); p.wait(); print("✔", saida)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        render(None, [float(x) for x in sys.argv[1:]])
    else:
        render("modelo_b_riso.mp4")
