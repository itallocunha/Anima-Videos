"""Monta "A Casa da Frente": quadros pintados com p5.brush + narração do LIMIAR + legendas + som.

    python montar.py      (usa os quadros de quadros/ gerados por render_hist.js)
"""
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.signal import butter, sosfilt

AQUI = Path(__file__).resolve().parent
RAIZ = Path("/tmp/claude-0/rec/canal-dark-terror")
sys.path.insert(0, str(RAIZ / "projetos" / "limiar"))
from limiar import Vozes, duracao  # noqa: E402

W, H, FPS, SR = 1080, 1920, 30, 44100
FONTE = ImageFont.truetype(str(RAIZ / "assets" / "fontes" / "Anton-Regular.ttf"), 92)
VERM = (226, 30, 50)
SAIDA = AQUI / "saida"; SAIDA.mkdir(exist_ok=True)

# (cena, [frases]); *palavra* sai em vermelho. A última etapa da cena 6 (os olhos) entra na última frase.
ROTEIRO = [
    (1, ["Toda noite, às três da manhã,", "a janela da casa da frente *acende*."]),
    (2, ["Ninguém mora lá há *vinte* *anos*."]),
    (3, ["Ontem, alguém *acenou* para mim."]),
    (4, ["E eu acenei *de* *volta*."]),
    (5, ["Hoje, a janela de lá ficou *escura*."]),
    (6, ["E a luz acendeu *aqui*.", "No meu quarto.", "*Atrás* *de* *mim*."]),
]
NARRADOR = {"provedor": "edge", "voz": "pt-BR-AntonioNeural", "velocidade": "+0%", "tom": "-10Hz", "tratamento": "arquivista",
            "reserva": {"provedor": "kokoro", "voz": "pm_santa", "velocidade": 1.0, "tratamento": "arquivista"}}


def carregar_audio(arq):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(arq), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


def legenda(txt, alfa):
    """Frase em maiúsculas, contorno preto, palavras marcadas em vermelho. Quebra em até 2 linhas."""
    pal = [(p.replace("*", "").upper(), "*" in p) for p in txt.split()]
    linhas, atual = [], []
    for p in pal:
        teste = " ".join(w for w, _ in atual + [p])
        if atual and FONTE.getlength(teste) > W * 0.84:
            linhas.append(atual); atual = []
        atual.append(p)
    linhas.append(atual)
    img = Image.new("RGBA", (W, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    for i, ln in enumerate(linhas):
        larg = FONTE.getlength(" ".join(w for w, _ in ln)); x = (W - larg) / 2; y = 20 + i * 112
        for w, v in ln:
            d.text((x + 5, y + 7), w, font=FONTE, fill=(0, 0, 0, 160))
            d.text((x, y), w, font=FONTE, fill=VERM if v else (245, 240, 230), stroke_width=7, stroke_fill=(0, 0, 0))
            x += FONTE.getlength(w + " ")
    a = np.array(img).astype(np.float32); a[..., 3] *= alfa
    return a


def main():
    vozes = Vozes({"narrador": NARRADOR}, SAIDA)
    cenas, t = [], 0.6  # 0,6 s de silêncio no começo
    for n, frases in ROTEIRO:
        falas = []
        for f in frases:
            arq, d = vozes.narrador(f.replace("*", ""))
            falas.append((t, d, arq, f)); t += d + 0.35
        fim = t + (0.9 if n < 6 else 2.2)
        cenas.append({"n": n, "ini": falas[0][0] - (0.6 if n == 1 else 0.25), "fim": fim, "falas": falas}); t = fim
    total = t + 0.4
    print(f"duração: {total:.1f}s, voz: {vozes.ativo['voz']}")
    for k in range(len(cenas) - 1):
        cenas[k + 1]["ini"] = cenas[k]["fim"]
    cenas[0]["ini"] = 0.0

    # ---------- áudio ----------
    n = int(total * SR); voz = np.zeros(n, np.float32)
    for c in cenas:
        for t0, d, arq, _ in c["falas"]:
            a = carregar_audio(arq); i = int(t0 * SR); voz[i:i + len(a)] += a[:n - i]
    r = np.random.default_rng(3); tt = np.arange(n) / SR
    drone = 0.5 * np.sin(2 * np.pi * 49 * tt) + 0.3 * np.sin(2 * np.pi * 73.4 * tt + np.sin(tt * 0.3)) + 0.2 * np.sin(2 * np.pi * 98.3 * tt)
    vento = sosfilt(butter(2, [200, 900], "bandpass", fs=SR, output="sos"), r.standard_normal(n)) * (0.6 + 0.4 * np.sin(tt * 0.5))
    chuva = sosfilt(butter(2, 3000, "highpass", fs=SR, output="sos"), r.standard_normal(n)) * 0.25
    amb = drone * 0.5 + vento * 1.2 + chuva
    amb *= 10 ** (-34 / 20) / (np.sqrt(np.mean(amb ** 2)) + 1e-9)
    env = np.convolve(np.abs(voz), np.ones(int(0.25 * SR)) / int(0.25 * SR), "same")
    amb *= 1 - 0.5 * np.clip(env / (env.max() + 1e-9) * 6, 0, 1)  # abaixa quando a voz fala
    hit_t = cenas[-1]["falas"][-1][0]; i = int(hit_t * SR); m = int(2.5 * SR)
    th = np.arange(m) / SR
    hit = (np.sin(2 * np.pi * (60 - 25 * th) * th) * np.exp(-th * 1.6) * 0.9
           + sosfilt(butter(2, 2500, "highpass", fs=SR, output="sos"), r.standard_normal(m)) * np.exp(-th * 3) * 0.35)
    amb[i:i + m] += (hit * 10 ** (-14 / 20))[: n - i]
    amb[i + m:] *= np.linspace(1, 0.2, n - i - m) if n > i + m else 1
    mix = voz + amb.astype(np.float32)
    wav = SAIDA / "audio.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", str(wav)],
                   input=mix.astype(np.float32).tobytes(), check=True)

    # ---------- vídeo ----------
    etapas = {c["n"]: sorted((AQUI / "quadros").glob(f"c{c['n']}_e*.png"), key=lambda p: int(re.search(r"_e(\d+)", p.name)[1])) for c in cenas}
    imgs = {k: [np.array(Image.open(p).convert("RGB")).astype(np.float32) for p in v] for k, v in etapas.items()}
    yy, xx = np.mgrid[0:H, 0:W]; vinheta = (1 - 0.55 * np.clip(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.7)) ** 2, 0, 1))[..., None]
    grao_r = np.random.default_rng(5)
    video = SAIDA / "video_sem_audio.mp4"
    proc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                             "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", str(video)], stdin=subprocess.PIPE)
    for f in range(int(total * FPS)):
        tg = f / FPS
        c = next((c for c in cenas if c["ini"] <= tg < c["fim"]), cenas[-1])
        st = imgs[c["n"]]; dur = c["fim"] - c["ini"]; tl = tg - c["ini"]
        if c["n"] == 6:  # a coisa e os olhos só no "Atrás de mim"
            hit = cenas[-1]["falas"][-1][0] - c["ini"]
            tempos = [0.0, 0.5, 1.1, 1.8, hit]
        else:
            pint = min(dur * 0.4, 0.28 * len(st)); tempos = [k * pint / len(st) for k in range(len(st))]
        q = st[0].copy()
        for k in range(1, len(st)):
            a = np.clip((tl - tempos[k]) / (0.08 if (c["n"] == 6 and k == len(st) - 1) else 0.4), 0, 1)
            if a > 0: q = q * (1 - a) + st[k] * a
        z = 1.0 + 0.06 * tl / dur  # zoom lento
        if c["n"] == 6 and tl > tempos[-1]: z += 0.05 * min(1, (tl - tempos[-1]) / 0.3)
        hh, ww = int(H / z), int(W / z); y0, x0 = (H - hh) // 2, (W - ww) // 2
        q = np.array(Image.fromarray(q[y0:y0 + hh, x0:x0 + ww].astype(np.uint8)).resize((W, H), Image.BILINEAR)).astype(np.float32)
        q *= vinheta
        q += grao_r.normal(0, 7, (H // 4, W // 4, 1)).repeat(4, 0).repeat(4, 1)
        if c["n"] == 6 and 0 <= tl - tempos[-1] < 0.12: q = q * 0.3 + 255 * 0.7  # flash do susto
        for t0, d, _, txt in c["falas"]:
            if t0 - 0.05 <= tg < t0 + d + 0.25:
                a = min(1, (tg - t0 + 0.05) / 0.12); leg = legenda(txt, a); y = int(H * 0.70)
                al = leg[..., 3:] / 255; q[y:y + 300] = q[y:y + 300] * (1 - al) + leg[..., :3] * al
        fd = min(1, tg / 0.5, (total - tg) / 0.6); q *= max(0, fd)
        proc.stdin.write(np.clip(q, 0, 255).astype(np.uint8).tobytes())
    proc.stdin.close(); proc.wait()
    final = AQUI / "a_casa_da_frente.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(video), "-i", str(wav), "-af", "loudnorm=I=-14:TP=-1.5",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", str(final)], check=True)
    print("✔", final)


if __name__ == "__main__":
    main()
