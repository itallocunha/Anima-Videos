"""Modelo A v2: a mesma ideia do teste, com line art SEMPRE em fundo branco e textos numa camada por cima de tudo.

Melhorias de animação:
  - ponta de caneta vermelha seguindo o write-on;
  - antecipação (encolhe antes de crescer) e assentamento (pequeno balanço que amortece);
  - transições com pincelada áspera preta, em vez da cortina reta;
  - deriva de câmera leve e contínua (o quadro nunca fica parado);
  - textos em etiquetas sólidas, desenhados por último: nada passa por cima deles.
"""
import subprocess
import sys
from functools import lru_cache

import cv2
import numpy as np

import motor as m
from motor import W, H, FPS, VERM, PRETO, CREME
import teste_motion as base  # reaproveita a trilha (mesmos cortes)

BRANCO = (255, 255, 255)
TOTAL = 20.0; BEAT = 0.5
CORTES = [0.0, 3.0, 7.0, 11.0, 15.0, 18.0, TOTAL]
TRANS = 0.35

TX = m.Textos()
TX.add("ARTE QUE", 1.9, 2.95, W / 2, H * 0.70, 110, CREME, PRETO, -4)
TX.add("SE MEXE", 2.3, 2.95, W / 2, H * 0.775, 130, BRANCO, VERM, 3)
TX.add("TRAÇO VIVO", 5.4, 6.95, W / 2, H * 0.20, 120, BRANCO, VERM, -3)
TX.add("NO RITMO", 9.0, 10.95, W / 2, H * 0.76, 130, CREME, PRETO, 3)
TX.add("PERSONAGEM", 13.0, 14.95, W / 2, H * 0.76, 110, BRANCO, VERM, -3)
TX.add("COLEÇÃO", 16.6, 17.95, W / 2, H * 0.14, 110, CREME, PRETO, 4)
TX.add("SEGUE PRA MAIS", 18.9, 20.0, W / 2, H * 0.66, 110, BRANCO, VERM, -3)


def assentar(t, t0, amp=6.0):
    """Balanço que amortece depois de um impacto (rotação em graus)."""
    d = t - t0
    return amp * np.exp(-d * 5) * np.sin(d * 18) if d > 0 else 0.0


def antecipa(t, t0, dur=0.12):
    """Escala: encolhe um pouco antes do impacto e estica depois."""
    d = t - t0
    if -dur < d < 0:
        return 1 - 0.06 * np.sin(np.pi * (d + dur) / dur)
    if 0 <= d < 0.3:
        return 1 + 0.08 * np.exp(-d * 10)
    return 1.0


def deriva(t):
    return 10 * np.sin(t * 0.7), 8 * np.cos(t * 0.53), 0.6 * np.sin(t * 0.4)


@lru_cache(None)
def cantos_brancos():
    """Grafismos de canto (vermelho e preto) com o creme trocado por branco."""
    return m.branquear(m.carregar("Grafismos geométricos em preto e vermelho-2.png", W, H))


@lru_cache(None)
def onda_branca():
    return m.branquear(m.carregar("Onda vermelha com espirais pretas-1.png", W, H))


@lru_cache(None)
def portal_vazado():
    a = m.carregar("Portal orgânico em vermelho e preto-3.png", W, H).copy()
    rgb = (a[..., :3] * 255).astype(np.uint8)
    creme = (np.abs(rgb.astype(int) - [253, 239, 240]).sum(2) < 60).astype(np.uint8)
    _, rot = cv2.connectedComponents(creme)
    buraco = (rot == rot[a.shape[0] // 2, a.shape[1] // 2]).astype(np.float32)
    a[..., 3] = 1 - cv2.GaussianBlur(cv2.dilate(buraco, np.ones((5, 5))), (0, 0), 2)
    return a


# ---------------------------------------------------------------- cenas (fundo SEMPRE branco onde há line art)
def cena_gancho(t):
    img = m.fundo(BRANCO)
    k = m.sai_rapido(t / 0.5)  # os cantos entram deslizando, longe do logo
    c = cantos_brancos()
    sup = c.copy(); sup[int(c.shape[0] * 0.4):, :, 3] = 0
    inf = c.copy(); inf[: int(c.shape[0] * 0.6), :, 3] = 0
    m.colar(img, sup, W / 2 - (1 - k) * 500, H / 2 - (1 - k) * 500)
    m.colar(img, inf, W / 2 + (1 - k) * 500, H / 2 + (1 - k) * 500)
    p = m.sai_rapido(t / 1.35)
    esc = antecipa(t, 1.5)
    m.desenhar_com_caneta(img, "Ilustração_Sem_Título 6.png", p, W / 2, H * 0.36, 0.92 * esc, -3 + assentar(t, 1.5), alt=1400, t=t)
    return img


def cena_traco(t):
    img = m.fundo(BRANCO)
    p1 = m.suave((t - 0.15) / 1.5); p2 = m.suave((t - 1.2) / 1.5)
    m.desenhar_com_caneta(img, "36.png", p1, W / 2, H * 0.42 + 10 * np.sin(t * 2.4), 1.0, -8, larg=1060, t=t)
    m.desenhar_com_caneta(img, "37.png", p2, W / 2, H * 0.60 + 10 * np.sin(t * 2.4 + 1.2), 1.0, -8, larg=1000, t=t + 0.3)
    if t > 2.6:  # sublinhado vermelho de pincel
        q = m.sai_rapido((t - 2.6) / 0.35)
        x1 = int(160 + (W - 320) * q)
        cv2.line(img, (160, int(H * 0.73)), (x1, int(H * 0.73) - int(40 * q)), (0.91, 0.02, 0.02), 26, cv2.LINE_AA)
    return img


def faixa_loop(img, nome, cx, vel, t, desloc_beat=0.0):
    peca = m.ferver(m.carregar(nome, None, H + 200, True), t, 1.6)
    h = peca.shape[0]
    off = (m.pisar(t) * vel + desloc_beat) % h
    for k in (-1, 0, 1):
        m.colar(img, peca, cx, off + k * h, ancora=(0.5, 0.0))


def cena_colunas(t):
    img = m.fundo(BRANCO)
    b = t / BEAT; pulso = np.exp(-(b - np.floor(b)) * 6)  # empurrão em cada batida
    faixa_loop(img, "Ilustração_Sem_Título 2.png", W * 0.2, 240, t, 40 * np.floor(b))
    faixa_loop(img, "Ilustração_Sem_Título 3.png", W * 0.5, -340, t, -50 * np.floor(b))
    faixa_loop(img, "Ilustração_Sem_Título 4.png", W * 0.8, 300, t, 40 * np.floor(b))
    esp = int(18 + 22 * pulso)  # moldura vermelha que pulsa na batida
    cv2.rectangle(img, (0, 0), (W - 1, H - 1), (0.91, 0.02, 0.02), esp * 2)
    if t > 1.6:
        tag = m.branquear(m.carregar("Fundo 5.png", alt=1250))
        m.colar(img, m.ferver(tag, t), W / 2, H * 0.47, m.pop(t, 1.6) * (1 + 0.03 * pulso), 8 * np.sin(m.pisar(t) * 3) + assentar(t, 1.6, 10))
    return img


def cena_portal(t):
    dentro = m.fundo(BRANCO)
    pulo = abs(np.sin(m.pisar(t) * np.pi * 2)) * 34 if t > 1.9 else 0
    sq = 1 + (0.07 * np.cos(m.pisar(t) * np.pi * 4) if t > 1.9 else 0)
    p = m.suave((t - 0.45) / 1.3)
    m.desenhar_com_caneta(dentro, "ChatGPT Image 5 de fev. de 2026, 13_59_05.png", p, W / 2, H * 0.47 - pulo, sq, 4 * np.sin(m.pisar(t) * 2), alt=1000, t=t, boil=2.4)
    esc = 1.0 + 1.4 * (1 - m.sai_rapido(t / 0.9))
    m.colar(dentro, m.ferver(portal_vazado(), t, 1.5), W / 2, H / 2, esc * 1.02, m.pisar(t) * 3 - 4)
    return dentro


def cena_stickers(t):
    img = m.fundo(BRANCO)
    k = m.sai_rapido(t / 0.4)
    o = onda_branca().copy(); o[: int(o.shape[0] * 0.62), :, 3] = 0
    m.colar(img, m.ferver(o, t, 1.2), W / 2, H / 2 + (1 - k) * 600 + 60)
    pecas = [("Imagem_do_WhatsApp_de_2024-06-20_à_s__22.14.35_e55e5729-removebg-preview.png", 0.20, 0.29, 0.85, -12, 0.0),
             ("Fundo 6.png", 0.84, 0.30, 0.24, 14, 0.5),
             ("Imagem_do_WhatsApp_de_2024-06-20_à_s__22.14.56_1247f160-removebg-preview.png", 0.82, 0.63, 0.8, 10, 1.5),
             ("Fundo 5.png", 0.17, 0.63, 0.21, -10, 2.0)]
    m.desenhar_com_caneta(img, "34.png", m.suave((t - 0.6) / 1.0), W * 0.5, H * 0.46, 0.85, 2 * np.sin(m.pisar(t) * 2), t=t)
    for nome, fx, fy, esc, rot, t0 in pecas:
        if t < t0:
            continue
        peca = m.branquear(m.carregar(nome))
        m.colar(img, m.ferver(peca, t, 1.8), W * fx, H * fy, esc * m.pop(t, t0), rot + assentar(t, t0, 12) + 4 * np.sin(m.pisar(t) * 2 + fx * 9))
    return img


def cena_final(t):
    img = m.fundo(BRANCO)
    p = m.suave((t - 0.1) / 0.8)
    m.desenhar_com_caneta(img, "35.png", p, W / 2, H * 0.42, 1.0, -8 + assentar(t, 0.95, 5), larg=1900, t=t, boil=2.5)
    return img


CENAS = [cena_gancho, cena_traco, cena_colunas, cena_portal, cena_stickers, cena_final]
IMPACTOS = [1.5, 3.0, 7.0, 11.0, 15.0, 18.0]


def local(k, t):
    return t - CORTES[k] + (TRANS if k else 0)


def quadro(t):
    k = max(i for i in range(len(CENAS)) if CORTES[i] <= t)
    img = CENAS[k](local(k, t))
    if k + 1 < len(CENAS) and t > CORTES[k + 1] - TRANS:  # pincelada preta áspera revela a próxima cena
        p = m.sai_rapido((t - (CORTES[k + 1] - TRANS)) / TRANS)
        prox = CENAS[k + 1](t - (CORTES[k + 1] - TRANS))
        mk, borda = m.mascara_pincel(p, ang=62 if k % 2 == 0 else -62 + 180, semente=k + 1)
        img = img * (1 - mk) + prox * mk
        img = img * (1 - borda)  # a faixa preta do pincel
    dx, dy, dr = deriva(t)
    img = cv2.warpAffine(img, cv2.getRotationMatrix2D((W / 2, H / 2), dr, 1.02), (W, H), borderMode=cv2.BORDER_REFLECT)
    img = cv2.warpAffine(img, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    for ti in IMPACTOS:
        d = t - ti
        if 0 <= d < 0.16:
            f = 1 - d / 0.16
            img = m.tremer(img, 18 * f, int(t * FPS)); img = m.rgb_split(img, 8 * f)
    img = m.grao(img, t, 0.02)
    img = TX.desenhar(img, t)  # textos por último: nada fica por cima
    return np.clip(img * 255, 0, 255).astype(np.uint8)


def render(saida, quadros_teste=None):
    if quadros_teste:
        from PIL import Image
        for t in quadros_teste:
            Image.fromarray(quadro(t)).save(f"/tmp/claude-0/-home-user/49285ffb-7f0d-5d3e-b525-b06b6e4f7f75/scratchpad/a2_{t:05.2f}.jpg")
        return
    wav = "/tmp/claude-0/-home-user/49285ffb-7f0d-5d3e-b525-b06b6e4f7f75/scratchpad/trilha_a2.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", "44100", "-ac", "1", "-i", "-", wav], input=base.trilha().astype(np.float32).tobytes(), check=True)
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
        render("modelo_a_v2.mp4")
