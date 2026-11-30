"""Teste de motion com a arte: 20 s, vertical, cortes na batida (120 BPM = 1 batida a cada 0,5 s)."""
import subprocess
from functools import lru_cache

import cv2
import numpy as np
from scipy.signal import butter, sosfilt

import motor as m
from motor import W, H, FPS, VERM, PRETO, CREME

BPM = 120; BEAT = 60 / BPM; TOTAL = 20.0; SR = 44100
CORTES = [0.0, 3.0, 7.0, 11.0, 15.0, 18.0, TOTAL]
TRANS = 0.3  # duração da cortina entre cenas


# ---------------------------------------------------------------- peças preparadas
@lru_cache(None)
def portal_vazado():
    """O 'Portal orgânico' com o miolo creme recortado (vira uma janela para a cena de dentro)."""
    a = m.carregar("Portal orgânico em vermelho e preto-3.png", W).copy()
    rgb = (a[..., :3] * 255).astype(np.uint8)
    creme = (np.abs(rgb.astype(int) - [253, 239, 240]).sum(2) < 60).astype(np.uint8)
    n, rot = cv2.connectedComponents(creme)
    centro = rot[a.shape[0] // 2, a.shape[1] // 2]
    buraco = (rot == centro).astype(np.float32)
    buraco = cv2.GaussianBlur(cv2.dilate(buraco, np.ones((5, 5))), (0, 0), 2)
    a[..., 3] = 1 - buraco
    return a


def faixa_loop(img, nome, cx, vel, t, chave=True, cor=None, larg=None):
    peca = m.carregar(nome, larg, H + 200 if not larg else None, chave)
    if cor:
        peca = m.recolorir(peca, cor)
    peca = m.ferver(peca, t, 1.6)
    h = peca.shape[0]
    off = (m.pisar(t) * vel) % h
    for k in (-1, 0, 1):
        m.colar(img, peca, cx, off + k * h, ancora=(0.5, 0.0))
    return img


# ---------------------------------------------------------------- cenas (recebem o tempo local)
def cena_gancho(t):
    img = m.fundo(VERM)
    lab = m.carregar("Fundo 4.png", W + 300, H + 300)  # vermelho com o labirinto vazado
    base = m.fundo(PRETO)
    m.colar(base, lab, W / 2 + 40 * np.sin(t * 0.8), H / 2 - m.pisar(t) * 30, rot=m.pisar(t) * 2)
    img = base
    p = m.sai_rapido(t / 1.4)
    logo = m.desenhar("Ilustração_Sem_Título 6.png", p, alt=1400)
    logo = m.ferver(logo, t)
    esc = 1.0 + (0.08 * np.exp(-(t - 1.5) * 6) if t > 1.5 else 0)
    m.colar(img, logo, W / 2, H * 0.34, esc * 0.92, rot=-3)
    m.texto_kin(img, "ARTE QUE", W / 2, H * 0.70, t, 2.0, 140, CREME, PRETO)
    m.texto_kin(img, "SE MEXE", W / 2, H * 0.78, t, 2.5, 170, PRETO, CREME, rot=3)
    return img


def cena_traco(t):
    col = m.carregar("Colagem diagonal com espirais vermelhas-3.png", W, H)  # preenche a tela
    img = m.fundo(CREME)
    # a colagem entra em duas metades que deslizam de lados opostos
    k = m.sai_rapido(t / 0.35)
    h = col.shape[0]
    cima = col.copy(); cima[int(h * 0.36):, :, 3] = 0
    baixo = col.copy(); baixo[: int(h * 0.62), :, 3] = 0
    m.colar(img, cima, W / 2 - (1 - k) * W * 1.1, H / 2)
    m.colar(img, baixo, W / 2 + (1 - k) * W * 1.1, H / 2)
    # na faixa creme, o grafismo se desenha como caneta e depois "ferve"
    p1 = m.suave((t - 0.4) / 1.4); p2 = m.suave((t - 1.5) / 1.4)
    l1 = m.ferver(m.desenhar("36.png", p1, larg=1050), t)
    l2 = m.ferver(m.desenhar("37.png", p2, larg=1000), t + 0.3)
    m.colar(img, l1, W / 2, H * 0.43 + 8 * np.sin(t * 3), rot=-14)
    m.colar(img, l2, W / 2, H * 0.55 + 8 * np.sin(t * 3 + 1), rot=-14)
    m.texto_kin(img, "TRAÇO VIVO", W / 2, H * 0.30, t, 2.9, 130, VERM, PRETO, rot=-14)
    return img


def cena_colunas(t):
    beat = int(t / BEAT)
    esquema = [(PRETO, CREME), (VERM, PRETO), (CREME, PRETO), (PRETO, VERM)][beat % 4]  # troca de cor a cada batida
    img = m.fundo(esquema[0])
    faixa_loop(img, "Ilustração_Sem_Título 2.png", W * 0.2, 260, t, cor=esquema[1])
    faixa_loop(img, "Ilustração_Sem_Título 3.png", W * 0.5, -380, t, cor=esquema[1])
    faixa_loop(img, "Ilustração_Sem_Título 4.png", W * 0.8, 320, t, cor=esquema[1])
    if t > 2.0:
        cx = W / 2
        m.colar(img, m.recolorir(m.carregar("Fundo 5.png", alt=1300), esquema[0]), cx, H / 2, m.pop(t, 2.0) * 1.0, rot=8 * np.sin(m.pisar(t) * 3))
        m.colar(img, m.ferver(m.carregar("Fundo 5.png", alt=1300), t), cx, H / 2, m.pop(t, 2.0) * 0.96, rot=8 * np.sin(m.pisar(t) * 3))
    m.texto_kin(img, "NO RITMO", W / 2, H * 0.84, t, 3.0, 160, VERM if esquema[0] != VERM else CREME, PRETO)
    return img


def cena_portal(t):
    dentro = m.fundo(CREME)
    masc = m.desenhar("ChatGPT Image 5 de fev. de 2026, 13_59_05.png", m.suave((t - 0.5) / 1.3), alt=1100)
    masc = m.ferver(masc, t, 2.6)
    pulo = abs(np.sin(m.pisar(t) * np.pi * 2)) * 30 if t > 1.9 else 0  # quica na batida
    sq = 1 + (0.06 * np.cos(m.pisar(t) * np.pi * 4) if t > 1.9 else 0)
    m.colar(dentro, masc, W / 2, H * 0.5 - pulo, sq, rot=4 * np.sin(m.pisar(t) * 2))
    m.texto_kin(dentro, "PERSONAGEM", W / 2, H * 0.78, t, 2.2, 120, VERM, PRETO)
    port = portal_vazado()
    esc = 1.0 + 3.5 * (1 - m.sai_rapido(t / 0.9))  # a câmera sai de dentro do portal
    img = dentro
    portal_fit = m.carregar("Portal orgânico em vermelho e preto-3.png", W, H)  # só para medir a escala de cobertura
    cobre = max(W / port.shape[1], H / port.shape[0])
    m.colar(img, m.ferver(port, t, 1.5), W / 2, H / 2, esc * cobre, rot=m.pisar(t) * 4 - 6)
    return img


def cena_stickers(t):
    img = m.fundo(VERM)
    fundo = m.carregar("Vermelho vibrante com grafismos abstratos pretos-1.png", W, H)
    m.colar(img, m.ferver(fundo, t, 1.2), W / 2, H / 2, 1.04)
    pecas = [("Imagem_do_WhatsApp_de_2024-06-20_à_s__22.14.35_e55e5729-removebg-preview.png", 0.30, 0.25, 1.4, -12, 0.0),
             ("Fundo 6.png", 0.72, 0.30, 0.38, 14, 0.5),
             ("34.png", 0.50, 0.55, 1.15, 0, 1.0),
             ("Imagem_do_WhatsApp_de_2024-06-20_à_s__22.14.56_1247f160-removebg-preview.png", 0.74, 0.74, 1.2, 10, 1.5),
             ("Fundo 5.png", 0.24, 0.77, 0.32, -10, 2.0)]
    for nome, fx, fy, esc, rot, t0 in pecas:
        if t < t0:
            continue
        peca = m.carregar(nome)
        if nome == "34.png":  # o busto em linha preta ganha fundo creme de sticker
            peca = m.desenhar("34.png", m.suave((t - t0) / 0.8))
            base = m.carregar("34.png").copy(); base[..., :3] = np.array(CREME) / 255
            base[..., 3] = cv2.GaussianBlur(cv2.dilate(base[..., 3], cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (45, 45))), (0, 0), 1.2)
            m.colar(img, base, W * fx, H * fy, esc * m.pop(t, t0), rot)
        p = m.pop(t, t0)
        r = rot + 6 * np.sin(m.pisar(t) * 2 + fx * 9)
        m.colar(img, m.ferver(peca, t, 1.8), W * fx, H * fy, esc * p, r)
    return img


def cena_final(t):
    img = m.fundo(PRETO)
    rup = m.carregar("Ruptura diagonal com espirais abstratas-2.png", W, H)
    k = m.sai_rapido(t / 0.4)
    m.colar(img, m.ferver(rup, t, 1.4), W / 2 + (1 - k) * 300, H / 2 - (1 - k) * 600, 1.06)
    logo = m.recolorir(m.desenhar("35.png", m.suave((t - 0.2) / 0.8), larg=1900), CREME)
    m.colar(img, m.ferver(logo, t, 2.5), W / 2, H * 0.43, 1.0, rot=-8)
    m.texto_kin(img, "SEGUE PRA MAIS", W / 2, H * 0.62, t, 1.0, 120, VERM, PRETO, rot=-8)
    return img


CENAS = [cena_gancho, cena_traco, cena_colunas, cena_portal, cena_stickers, cena_final]
IMPACTOS = [1.5, 3.0, 7.0, 11.0, 15.0, 18.0]


def quadro(t):
    k = max(i for i in range(len(CENAS)) if CORTES[i] <= t)
    img = CENAS[k](t - CORTES[k] + (TRANS if k else 0))  # cada cena já começou durante a cortina
    if k + 1 < len(CENAS) and t > CORTES[k + 1] - TRANS:  # cortina diagonal preta com borda vermelha
        p = (t - (CORTES[k + 1] - TRANS)) / TRANS
        prox = CENAS[k + 1](t - (CORTES[k + 1] - TRANS))
        mk = m.mascara_diagonal(m.sai_rapido(p), ang=-62 if k % 2 else 62)
        borda = np.clip(m.mascara_diagonal(min(1, m.sai_rapido(p) + 0.05), ang=-62 if k % 2 else 62) - mk, 0, 1)
        img = img * (1 - mk) + prox * mk
        img = img * (1 - borda) + np.array(VERM, np.float32) / 255 * borda
    # impacto: sacudida + separação de cor por ~5 quadros
    for ti in IMPACTOS:
        d = t - ti
        if 0 <= d < 0.18:
            f = 1 - d / 0.18
            img = m.tremer(img, 22 * f, int(t * FPS)); img = m.rgb_split(img, 10 * f)
            if d < 1 / FPS:
                img = img * 0.4 + 0.6
    img = m.grao(img, t, 0.03)
    return np.clip(img * 255, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- som
def trilha():
    n = int(TOTAL * SR); out = np.zeros(n, np.float32); r = np.random.default_rng(1)
    def add(sig, t, g):
        i = int(t * SR); j = min(n, i + len(sig)); out[i:j] += sig[: j - i] * g
    tt = np.arange(int(0.45 * SR)) / SR
    kick = np.sin(2 * np.pi * (45 * tt + 80 / 18 * (1 - np.exp(-tt * 18)))) * np.exp(-tt * 9)
    sn = sosfilt(butter(2, [900, 6000], "bandpass", fs=SR, output="sos"), r.standard_normal(len(tt))) * np.exp(-tt * 18) + 0.4 * np.sin(2 * np.pi * 190 * tt) * np.exp(-tt * 25)
    hat = sosfilt(butter(2, 7000, "highpass", fs=SR, output="sos"), r.standard_normal(int(0.05 * SR))) * np.exp(-np.arange(int(0.05 * SR)) / SR * 80)
    notas = [41.2, 41.2, 49.0, 36.7]  # mi, mi, sol, ré (graves)
    for b in range(int(TOTAL / BEAT)):
        t = b * BEAT
        if t >= 19.5: break
        intro = t < 1.5
        add(kick, t, 0.9 if not intro else 0.5)
        if b % 2 == 1 and not intro: add(sn, t, 0.45)
        for h_ in (0, 0.5): add(hat, t + h_ * BEAT, 0.18 if not intro else 0.08)
        f = notas[(b // 4) % 4]; tb = np.arange(int(BEAT * SR)) / SR
        baixo = np.tanh(2.5 * np.sin(2 * np.pi * f * tb)) * np.exp(-tb * 3)
        if not intro: add(baixo, t, 0.35)
    # caneta riscando nos write-on
    for t0, d in [(0.0, 1.4), (3.4, 2.6), (11.5, 1.3), (18.2, 0.8)]:
        k = int(d * SR); risco = sosfilt(butter(2, [2500, 7000], "bandpass", fs=SR, output="sos"), r.standard_normal(k))
        risco *= (0.5 + 0.5 * np.abs(np.sin(np.arange(k) / SR * 9))); add(risco.astype(np.float32), t0, 0.12)
    # whoosh antes de cada corte e impacto grave
    for c in CORTES[1:-1]:
        k = int(0.35 * SR); w = r.standard_normal(k)
        w = sosfilt(butter(2, [400, 3000], "bandpass", fs=SR, output="sos"), w) * np.linspace(0, 1, k) ** 2
        add(w.astype(np.float32), c - 0.35, 0.5)
    ti = np.arange(int(0.8 * SR)) / SR
    boom = np.sin(2 * np.pi * (55 * ti - 15 * ti ** 2)) * np.exp(-ti * 4)
    for c in IMPACTOS: add(boom, c, 0.8)
    out[-int(0.5 * SR):] *= np.linspace(1, 0, int(0.5 * SR))
    return out / (np.abs(out).max() + 1e-9) * 0.9


def main(saida="teste_motion_arte.mp4", so_quadros=None):
    if so_quadros:
        import PIL.Image as I
        for t in so_quadros:
            I.fromarray(quadro(t)).save(f"/tmp/claude-0/-home-user/49285ffb-7f0d-5d3e-b525-b06b6e4f7f75/scratchpad/mq_{t:05.2f}.jpg")
        return
    wav = "/tmp/claude-0/-home-user/49285ffb-7f0d-5d3e-b525-b06b6e4f7f75/scratchpad/trilha.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", wav], input=trilha().astype(np.float32).tobytes(), check=True)
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
                          "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-af", "loudnorm=I=-14:TP=-1.5",
                          "-c:a", "aac", "-b:a", "192k", "-shortest", saida], stdin=subprocess.PIPE)
    for f in range(int(TOTAL * FPS)):
        p.stdin.write(quadro(f / FPS).tobytes())
    p.stdin.close(); p.wait(); print("✔", saida)


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        main(so_quadros=[float(x) for x in sys.argv[1:]])
    else:
        main()
