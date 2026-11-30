"""Som do teaser: chuva, zumbido de estática, papel, carimbo, copo arrastando, vela, sussurros, as duas vozes e o grave do título.
Estéreo, 48 kHz, tudo sintetizado aqui (vozes com Kokoro offline)."""
import subprocess
from pathlib import Path

import numpy as np
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt

SR = 48000; TOTAL = 45.0
N = int(SR * TOTAL)
MODELOS = Path(__file__).resolve().parents[2] / "assets" / "modelos"
r = np.random.default_rng(4471)


def db(x): return 10 ** (x / 20)


def filt(x, tipo, f, ordem=2):
    return sosfilt(butter(ordem, f, tipo, fs=SR, output="sos"), x).astype(np.float32)


def env(n, a=0.01, d=0.2):
    e = np.ones(n, np.float32); na, nd = int(a * SR), int(d * SR)
    if na: e[:na] = np.linspace(0, 1, na)
    if nd: e[-nd:] *= np.linspace(1, 0, nd)
    return e


class Mix:
    def __init__(self):
        self.L = np.zeros(N, np.float32); self.R = np.zeros(N, np.float32)

    def add(self, x, t, g_db=0.0, pan=0.0):
        i = int(t * SR)
        if i >= N: return
        x = x[: N - i] * db(g_db)
        self.L[i:i + len(x)] += x * np.sqrt((1 - pan) / 2) * 1.414
        self.R[i:i + len(x)] += x * np.sqrt((1 + pan) / 2) * 1.414


def rms_norm(x, alvo_db):
    return x / (np.sqrt(np.mean(x ** 2)) + 1e-9) * db(alvo_db)


def reverb(x, dur=1.6, mix=0.3, brilho=4000):
    n = int(dur * SR)
    ir = r.standard_normal(n).astype(np.float32) * np.exp(-np.arange(n) / (dur * SR / 6))
    ir = filt(ir, "lowpass", brilho)
    mol = fftconvolve(x, ir)[: len(x) + n] / np.sqrt(np.sum(ir ** 2)) * 0.18
    seco = np.pad(x, (0, n))
    mol = np.pad(mol, (0, max(0, len(seco) - len(mol))))[: len(seco)]
    return (seco * (1 - mix) + mol * mix).astype(np.float32)


# ------------------------------------------------------------------ vozes
def kokoro(texto, voz, vel):
    from kokoro_onnx import Kokoro
    k = Kokoro(str(MODELOS / "kokoro-v1.0.int8.onnx"), str(MODELOS / "voices-v1.0.bin"))
    a, sr = k.create(texto, voice=voz, speed=vel, lang="en-us")
    a = resample_poly(a.astype(np.float32), SR, sr).astype(np.float32)
    nz = np.nonzero(np.abs(a) > 0.01)[0]
    return a[max(0, nz[0] - 200): nz[-1] + 2000] if len(nz) else a


def tom(x, fator):
    """Sobe o tom (e encurta) por reamostragem."""
    return resample_poly(x, 100, int(round(100 * fator))).astype(np.float32)


# ------------------------------------------------------------------ sons
def ruido(n): return r.standard_normal(n).astype(np.float32)


def chuva():
    x = filt(filt(ruido(N), "highpass", 400), "lowpass", 5000)
    lento = np.interp(np.arange(N), np.linspace(0, N, 30), r.uniform(0.7, 1.0, 30)).astype(np.float32)
    x *= lento
    gotas = np.zeros(N, np.float32)
    for i in r.integers(0, N - 2000, 900):
        gotas[i:i + 400] += ruido(400) * np.exp(-np.arange(400) / 60) * r.uniform(0.2, 1)
    return rms_norm(x + filt(gotas, "bandpass", [1500, 6000]) * 0.6, -30)


def zumbido():
    t = np.arange(N) / SR
    h = sum(np.sin(2 * np.pi * 50 * k * t + k) / k ** 1.3 for k in (1, 2, 3, 5)).astype(np.float32)
    chiado = filt(ruido(N), "highpass", 3000) * 0.25
    estalo = np.zeros(N, np.float32)
    for i in r.integers(0, N - 300, 160):
        estalo[i:i + 120] += ruido(120) * r.uniform(0.3, 1.5)
    return rms_norm(h + chiado + filt(estalo, "highpass", 2000), -36)


def drone():
    t = np.arange(N) / SR
    x = (np.sin(2 * np.pi * 55 * t) * 0.6 + np.sin(2 * np.pi * 55.4 * t) * 0.5 + np.sin(2 * np.pi * 82.6 * t + np.sin(t * 0.2)) * 0.3
         + np.sin(2 * np.pi * 164.8 * t) * 0.08).astype(np.float32)
    banda = filt(ruido(N), "bandpass", [180, 420]) * (0.5 + 0.5 * np.sin(t * 0.37)).astype(np.float32)
    x = x + banda * 0.8
    # curva: entra devagar, sobe na vela apagando, some antes do "leave?", corta no kit
    pts = [(0, -60), (3, -42), (9, -36), (15, -33), (21, -31), (27, -29), (28.5, -23), (33, -24), (35.4, -30),
           (35.8, -60), (36.3, -60), (36.6, -32), (37.9, -30), (38.0, -60), (42.0, -60), (42.95, -40), (45, -60)]
    curva = np.interp(t, [p[0] for p in pts], [p[1] for p in pts])
    return rms_norm(x, 0) * db(curva).astype(np.float32)


def papel_arrasta(d):
    n = int(d * SR)
    x = filt(ruido(n), "bandpass", [700, 6000]) * env(n, 0.08, 0.25)
    x *= (0.6 + 0.4 * np.abs(np.sin(np.arange(n) / SR * 23))).astype(np.float32)
    return x


def folha(d=0.35):
    n = int(d * SR)
    x = filt(ruido(n), "bandpass", [1200, 8000]) * np.exp(-np.arange(n) / (0.09 * SR)).astype(np.float32)
    return x


def baque(freq=70, d=0.4):
    n = int(d * SR); t = np.arange(n) / SR
    x = np.sin(2 * np.pi * freq * t * (1 - t)) * np.exp(-t * 14) + filt(ruido(n), "lowpass", 900) * np.exp(-t * 40) * 0.6
    return x.astype(np.float32)


def copo_arrasta(d):
    """Vidro arrastando no papel: atrito irregular (stick-slip) + ressonância do vidro."""
    n = int(d * SR); t = np.arange(n) / SR
    slip = (np.abs(np.sin(2 * np.pi * (14 + 6 * np.sin(t * 3)) * t)) ** 6).astype(np.float32)
    x = filt(ruido(n), "bandpass", [900, 4200]) * (0.35 + slip)
    res = (np.sin(2 * np.pi * 2350 * t) * 0.05 + np.sin(2 * np.pi * 3510 * t) * 0.03).astype(np.float32) * slip
    return (x + res) * env(n, 0.03, 0.08)


def clique(freq=3000, d=0.08):
    n = int(d * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * freq * t) * np.exp(-t * 60) + ruido(n) * np.exp(-t * 120) * 0.5).astype(np.float32)


def sopro(d=0.6):
    n = int(d * SR)
    return filt(ruido(n), "bandpass", [300, 2500]) * np.sin(np.linspace(0, np.pi, n)).astype(np.float32) ** 2


def sub_hit():
    n = int(4.0 * SR); t = np.arange(n) / SR
    x = np.tanh(2.2 * np.sin(2 * np.pi * (42 * t - 4 * t ** 2)) * np.exp(-t * 1.1)) + filt(ruido(n), "lowpass", 300) * np.exp(-t * 8) * 0.5
    return x.astype(np.float32)


def subida(d=0.75):
    n = int(d * SR); t = np.arange(n) / SR
    return (filt(ruido(n), "bandpass", [200, 2000]) * (t / d) ** 3).astype(np.float32)


# ------------------------------------------------------------------ montagem
def gerar(destino):
    m = Mix()
    ch = chuva(); m.add(ch * np.interp(np.arange(N) / SR, [0, 4, 6, 37.9, 38.0, 45], [1.3, 1.1, 0.6, 0.6, 0.15, 0.1]).astype(np.float32), 0, 0, -0.1)
    m.add(chuva(), 0, -3, 0.2)
    zb = zumbido(); m.add(zb * np.interp(np.arange(N) / SR, [0, 4, 37.9, 38, 42.9, 43, 45], [1.4, 0.8, 0.8, 0.2, 0.2, 0.9, 0.0]).astype(np.float32), 0)
    m.add(drone(), 0, 0, 0)
    # abertura: a chama acende
    m.add(sopro(0.5), 1.15, -24, 0)
    m.add(filt(ruido(int(0.12 * SR)), "highpass", 2000) * np.exp(-np.arange(int(0.12 * SR)) / 1500).astype(np.float32), 1.12, -26)
    # envelope deslizando e carimbo
    m.add(papel_arrasta(1.6), 4.0, -20, 0.3)
    m.add(baque(80), 6.55, -10, 0); m.add(folha(0.2), 6.56, -20, 0)
    # cortes de documentos
    for tc, p in ((9.0, -0.2), (10.0, 0.2), (10.9, -0.1), (11.8, 0.15), (12.4, 0)):
        m.add(folha(0.4), tc - 0.05, -18, p)
    m.add(clique(2600, 0.05), 10.0, -16, 0.1)  # obturador do celular
    m.add(papel_arrasta(1.3) * 0.5, 12.9, -24, -0.2)  # dedo descendo no papel
    m.add(clique(900, 0.05), 14.45, -20, 0)  # toque no 00:44
    # copo arrastando até o D
    for t0, t1 in ((22.0, 22.2), (22.2, 23.0), (23.0, 23.6), (23.6, 24.3), (24.3, 24.8)):
        m.add(copo_arrasta(t1 - t0 + 0.05), t0, -15, -0.05)
    m.add(sopro(0.35), 25.6, -22, 0.4); m.add(sopro(0.35), 25.65, -22, -0.4)  # mãos saltam
    # vela apaga, sobe um nível, sussurros
    m.add(sopro(0.45), 28.35, -16, 0)
    m.add(subida(1.2), 27.6, -22, 0)
    sus = [("Camila...", "af_nicole", 0.8, 29.2, -0.7), ("who's there", "af_sky", 0.8, 30.1, 0.7),
           ("one of us", "af_nicole", 0.75, 31.0, -0.4), ("it's still moving", "af_bella", 0.8, 31.7, 0.5)]
    for txt, voz, vel, t0, pan in sus:
        v = kokoro(txt, voz, vel)
        v = filt(filt(tom(v, 0.9), "highpass", 900), "lowpass", 6500)
        v = reverb(v * 0.6 + filt(ruido(len(v)), "bandpass", [2000, 6000]) * np.abs(v).mean() * 2, 2.0, 0.6)
        m.add(rms_norm(v, -34), t0, 0, pan)
    # as vozes
    v1 = kokoro("Which one of us is going to...", "af_heart", 0.8)
    v1 = reverb(filt(v1, "highpass", 110), 1.2, 0.22, 5000)
    m.add(rms_norm(v1, -19), 33.35, 0, 0)
    v2 = kokoro("...leave?", "af_nicole", 0.78)
    v2 = tom(v2, 1.07)
    v2 = filt(v2, "highpass", 160) + filt(v2, "bandpass", [2500, 6000]) * 0.6  # presença de microfone colado
    m.add(rms_norm(np.tanh(v2 * 3) / 3, -16), 36.35, 0, 0.12)
    # corte seco no kit: papel assentando; o copo virado pousa
    m.add(folha(0.5), 38.0, -20, 0); m.add(clique(3200, 0.12) * 0.6, 40.85, -22, 0)
    # título: subida invertida e o grave
    m.add(subida(0.8), 42.15, -18, 0)
    m.add(sub_hit(), 42.95, -4, 0)
    m.add(clique(1200, 0.04), 44.05, -28, 0)
    st = np.stack([m.L, m.R], 1)
    st[-int(0.4 * SR):] *= np.linspace(1, 0, int(0.4 * SR))[:, None]
    st = st / (np.abs(st).max() + 1e-9) * 0.95
    tmp = Path(destino).with_suffix(".bruto.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", str(tmp)],
                   input=st.astype(np.float32).tobytes(), check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(tmp), "-af", "loudnorm=I=-16:TP=-1.5:LRA=14", "-ar", str(SR), str(destino)], check=True)
    tmp.unlink()
    print("✔ trilha", destino)


if __name__ == "__main__":
    gerar(Path(__file__).resolve().parent / "saida" / "trilha.wav")
