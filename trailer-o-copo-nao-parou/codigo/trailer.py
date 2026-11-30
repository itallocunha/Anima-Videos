"""Teaser "THE GLASS DIDN'T STOP" (O Copo Não Parou), caso 4471 do LIMIAR. 45 s, 24 fps.

    python trailer.py 16x9            -> saida/trailer_glass_16x9.mp4
    python trailer.py 9x16            -> saida/trailer_glass_9x16.mp4
    python trailer.py quadros 16x9 3.0 6.8 ...   (quadros soltos para conferir)
    python trailer.py capa            -> capas nos dois formatos

Tudo é montado a partir das páginas reais do kit (PDF) sobre uma mesa de madeira, à luz de velas.
Câmera na mão, foco raso, granulação, sem rostos, sem sangue.
"""
import math
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

AQUI = Path(__file__).resolve().parent
PAG = AQUI / "pdf" / "alta"
REF = AQUI / "referencias"
FONTES = AQUI.parent.parent / "assets" / "fontes"
SAIDA = AQUI / "saida"; SAIDA.mkdir(exist_ok=True)
FPS, TOTAL = 24, 45.0

SANGUE = np.array([0x9A, 0x2B, 0x1F], np.float32) / 255
VERDE = np.array([0x2F, 0x5D, 0x57], np.float32) / 255
OSSO = np.array([0.86, 0.81, 0.70], np.float32)
QUENTE = np.array([1.0, 0.76, 0.50], np.float32)

W, H = 1920, 1080  # trocados por configurar()


def configurar(fmt):
    global W, H
    W, H = (1920, 1080) if fmt == "16x9" else (1080, 1920)


# =============================================================== utilidades
def ss(a, b, x):
    x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)


def ruido1(t, semente, freq=1.0):
    """Ruído suave 1D (soma de senos com fases aleatórias)."""
    r = np.random.default_rng(semente)
    f = r.uniform(0.6, 1.4, 4) * freq; ph = r.uniform(0, 6.28, 4)
    return float(np.sum(np.sin(t * f * 6.28 + ph) / np.arange(1, 5)) / 1.6)


@lru_cache(None)
def fonte(nome, tam):
    return ImageFont.truetype(str(FONTES / nome), tam)


def fonte_var(nome, tam, peso):
    f = ImageFont.truetype(str(FONTES / nome), tam)
    try:
        f.set_variation_by_axes([peso])
    except Exception:
        pass
    return f


# =============================================================== texturas
@lru_cache(None)
def madeira(w, h, semente=1, escura=1.0, tabuas=0):
    r = np.random.default_rng(semente)
    base = cv2.resize(r.standard_normal((h // 40 + 2, 6)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    xx = np.arange(w, dtype=np.float32)[None, :]
    veio = np.sin(xx * 0.004 + base * 3.0) * 0.5 + np.sin(xx * 0.019 + base * 9) * 0.25
    fino = cv2.resize(r.standard_normal((h // 2, w // 60 + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR)
    v = (veio + 0.35 * fino)[..., None]
    if tabuas:
        lin = (np.arange(h) % tabuas < 4).astype(np.float32)[:, None, None]
        v = v - lin * 2.5
    cor_a = np.array([0.16, 0.095, 0.055]); cor_b = np.array([0.30, 0.19, 0.11])
    img = cor_a + (cor_b - cor_a) * np.clip(0.5 + v * 0.35, 0, 1)
    img = img * escura
    return img.astype(np.float32).transpose(1, 0, 2) if False else img.astype(np.float32)


@lru_cache(None)
def pagina(nome, larg):
    """Página do PDF como RGBA. Bordas queimadas pretas (ligadas à borda) viram transparentes."""
    im = Image.open(PAG / f"{nome}.png").convert("RGB")
    im = im.resize((larg, round(im.height * larg / im.width)), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32) / 255
    escuro = (a.mean(2) < 0.10).astype(np.uint8)
    n, rot = cv2.connectedComponents(escuro)
    borda = set(np.unique(np.concatenate([rot[0], rot[-1], rot[:, 0], rot[:, -1]]))) - {0}
    fora = np.isin(rot, list(borda)) if borda else np.zeros_like(escuro, bool)
    alfa = cv2.GaussianBlur((~fora).astype(np.float32), (0, 0), 1.2)
    # papel um pouco "vivo": leve textura
    r = np.random.default_rng(larg)
    tex = cv2.resize(r.standard_normal((a.shape[0] // 6, a.shape[1] // 6)).astype(np.float32), (a.shape[1], a.shape[0]))
    a = np.clip(a * (1 + 0.025 * tex[..., None]), 0, 1)
    return np.dstack([a, alfa]).astype(np.float32)


def colar(dst, rgba, cx, cy, rot=0.0, esc=1.0, op=1.0, sombra=0.55):
    """Cola rgba no plano com sombra suave (papel sobre a mesa)."""
    h, w = rgba.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2, h / 2), rot, esc)
    M[0, 2] += cx - w / 2; M[1, 2] += cy - h / 2
    cant = np.array([[0, 0, 1], [w, 0, 1], [0, h, 1], [w, h, 1]], np.float32) @ M.T
    pad = 40
    x0, y0 = np.floor(cant.min(0)).astype(int) - pad; x1, y1 = np.ceil(cant.max(0)).astype(int) + pad
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(dst.shape[1], x1), min(dst.shape[0], y1)
    if x1 <= x0 or y1 <= y0:
        return
    M2 = M.copy(); M2[0, 2] -= x0; M2[1, 2] -= y0
    p = cv2.warpAffine(rgba, M2, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    reg = dst[y0:y1, x0:x1]
    if sombra:
        s = cv2.GaussianBlur(np.roll(np.roll(p[..., 3], 12, 0), 9, 1), (0, 0), 9) * sombra * op
        reg *= (1 - s[..., None])
    a = p[..., 3:4] * op
    reg[:] = reg * (1 - a) + p[..., :3] * a


# =============================================================== objetos
@lru_cache(None)
def carimbo(texto, larg_lin=3, tam=46, rot=-6, cor=tuple(SANGUE)):
    f = fonte("CourierPrime-Regular.ttf", tam)
    linhas = texto.split("\n")
    lw = max(f.getlength(l) for l in linhas); lh = tam * 1.25
    w, h = int(lw + 60), int(lh * len(linhas) + 50)
    im = Image.new("L", (w, h), 0); d = ImageDraw.Draw(im)
    d.rectangle((6, 6, w - 7, h - 7), outline=255, width=larg_lin + 2)
    d.rectangle((14, 14, w - 15, h - 15), outline=255, width=larg_lin - 1)
    for i, l in enumerate(linhas):
        d.text(((w - f.getlength(l)) / 2, 24 + i * lh), l, font=f, fill=255, stroke_width=1, stroke_fill=255)
    im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    a = np.asarray(im).astype(np.float32) / 255
    r = np.random.default_rng(5)
    falha = cv2.resize(r.random((a.shape[0] // 3, a.shape[1] // 3)).astype(np.float32), (a.shape[1], a.shape[0]))
    a = a * np.clip((falha - 0.18) * 2.5, 0.25, 1) * 0.92
    rgb = np.ones(a.shape + (3,), np.float32) * np.array(cor, np.float32)
    return np.dstack([rgb, a]).astype(np.float32)


@lru_cache(None)
def fita(w, h, semente=0):
    """Fita crepe: bege translúcida com pontas rasgadas."""
    r = np.random.default_rng(semente)
    a = np.ones((h, w), np.float32) * 0.78
    for lado in (0, 1):
        dente = (r.random(h) * 10).astype(int)
        for y in range(h):
            if lado == 0: a[y, : dente[y]] = 0
            else: a[y, w - dente[y]:] = 0
    rgb = np.ones((h, w, 3), np.float32) * np.array([0.88, 0.82, 0.64], np.float32)
    rgb *= (0.95 + 0.05 * cv2.resize(r.random((h // 4 + 1, w // 4 + 1)).astype(np.float32), (w, h)))[..., None]
    return np.dstack([rgb, a]).astype(np.float32)


def mao(dst, x, y, ang, esc=1.0, pose="aberta", sombra=True, pele=(0.20, 0.13, 0.095)):
    """Mão vista de cima (silhueta com volume). ang: direção para onde os dedos apontam (graus, 0 = para cima)."""
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    def P(px, py):  # local -> plano (y negativo = para a frente)
        return (x + (px * c - py * s) * esc, y + (px * s + py * c) * esc)
    mk = np.zeros(dst.shape[:2], np.float32)
    ant = [P(-48, 60), P(48, 60), P(70, 900), P(-70, 900)]  # antebraço saindo de quadro
    cv2.fillPoly(mk, [np.int32(ant)], 1.0, cv2.LINE_AA)
    palma = [P(-55, -55), P(55, -55), P(58, 20), P(45, 65), P(-45, 65), P(-58, 20)]
    cv2.fillPoly(mk, [np.int32(palma)], 1.0, cv2.LINE_AA)
    if pose == "aponta":
        dedos = [(-36, -55, -40, -150, 26), (-12, -55, -14, -95, 26), (12, -55, 14, -88, 25), (34, -52, 36, -80, 22)]
        dedos[0] = (-12, -55, -14, -190, 26)  # indicador esticado
        dedos[1] = (-36, -50, -40, -95, 24)
    else:
        dedos = [(-38, -55, -46, -150, 24), (-13, -58, -15, -168, 25), (12, -58, 13, -160, 24), (36, -52, 42, -130, 21)]
    for x0, y0, x1, y1, e in dedos:
        a, b = P(x0, y0), P(x1, y1)
        cv2.line(mk, (int(a[0]), int(a[1])), (int(b[0]), int(b[1])), 1.0, max(2, int(e * esc)), cv2.LINE_AA)
    a, b = P(-55, 10), P(-105, -45)  # polegar
    cv2.line(mk, (int(a[0]), int(a[1])), (int(b[0]), int(b[1])), 1.0, max(2, int(26 * esc)), cv2.LINE_AA)
    mk = cv2.GaussianBlur(mk, (0, 0), 3.2 * esc)
    if sombra:
        sh = cv2.GaussianBlur(np.roll(np.roll(mk, int(30 * esc), 0), int(22 * esc), 1), (0, 0), 16 * esc)
        dst *= (1 - 0.6 * sh[..., None])
    # volume: borda mais escura, centro mais claro
    dist = cv2.distanceTransform((mk > 0.5).astype(np.uint8), cv2.DIST_L2, 5)
    vol = np.clip(dist / (22 * esc), 0, 1)[..., None]
    cor = np.array(pele, np.float32) * (0.5 + 0.9 * vol)
    dst[:] = dst * (1 - mk[..., None]) + cor * mk[..., None]


def copo(dst, x, y, R, virado=False):
    """Copo de vidro visto de cima: lente leve, aro, brilho e sombra."""
    x, y, R = int(x), int(y), int(R)
    y0, y1, x0, x1 = max(0, y - R), min(dst.shape[0], y + R), max(0, x - R), min(dst.shape[1], x + R)
    if y1 <= y0 or x1 <= x0:
        return
    reg = dst[y0:y1, x0:x1].copy()
    hh, ww = reg.shape[:2]
    lente = cv2.resize(reg, None, fx=1.07, fy=1.07)
    oy, ox = (lente.shape[0] - hh) // 2, (lente.shape[1] - ww) // 2
    lente = lente[oy:oy + hh, ox:ox + ww]
    yy, xx = np.mgrid[y0:y1, x0:x1]
    d = np.sqrt((xx - x) ** 2 + (yy - y) ** 2)
    dentro = (d < R * 0.97).astype(np.float32)[..., None]
    lente = lente * 0.9 + np.array([0.06, 0.07, 0.065], np.float32)
    dst[y0:y1, x0:x1] = reg * (1 - dentro) + lente * dentro
    sombra = np.zeros(dst.shape[:2], np.float32)
    cv2.circle(sombra, (x + int(R * 0.18), y + int(R * 0.22)), R, 1.0, max(2, R // 9), cv2.LINE_AA)
    sombra = cv2.GaussianBlur(sombra, (0, 0), R / 10)
    dst *= (1 - 0.45 * sombra[..., None])
    aro = np.zeros(dst.shape[:2], np.float32)
    cv2.circle(aro, (x, y), R, 1.0, max(2, R // 14), cv2.LINE_AA)
    cv2.circle(aro, (x, y), int(R * (0.74 if virado else 0.9)), 0.55, max(1, R // 30), cv2.LINE_AA)
    cv2.ellipse(aro, (x, y), (int(R * 0.82), int(R * 0.82)), 0, 200, 250, 1.0, max(2, R // 12), cv2.LINE_AA)
    aro = cv2.GaussianBlur(aro, (0, 0), 1.2)[..., None]
    dst[:] = dst * (1 - aro * 0.55) + np.array([0.92, 0.92, 0.88], np.float32) * aro * 0.55


def vela_cima(dst, x, y, r, acesa=1.0, t=0.0, semente=0):
    """Vela vista de cima (cena do círculo)."""
    x, y, r = int(x), int(y), int(r)
    cv2.circle(dst, (x + 6, y + 8), r + 4, (0.02, 0.015, 0.01), -1, cv2.LINE_AA)
    cv2.circle(dst, (x, y), r, tuple(float(v) for v in OSSO * 0.95), -1, cv2.LINE_AA)
    cv2.circle(dst, (x, y), int(r * 0.7), tuple(float(v) for v in OSSO * 0.8), -1, cv2.LINE_AA)
    if acesa > 0.02:
        f = 0.85 + 0.15 * ruido1(t * 3, semente)
        cv2.circle(dst, (x, y), max(2, int(r * 0.28 * f)), (1.0 * acesa, 0.9 * acesa, 0.6 * acesa), -1, cv2.LINE_AA)


# =============================================================== luz
def mapa_luz(shape, velas, t, amb=0.07, verde=None):
    """velas: lista de (x, y, intensidade, raio, apagada_em). Devolve o multiplicador RGB no plano."""
    h, w = shape[:2]; q = 4
    yy, xx = np.mgrid[0:h // q, 0:w // q].astype(np.float32) * q
    L = np.zeros((h // q, w // q, 3), np.float32) + amb * np.array([0.75, 0.8, 0.85], np.float32)
    for i, v in enumerate(velas):
        vx, vy, I, rr = v[:4]
        apaga = v[4] if len(v) > 4 else None
        k = 1.0 if apaga is None else float(1 - ss(apaga, apaga + 0.35, t))
        if k <= 0:
            continue
        fl = 1 + 0.10 * ruido1(t * 2.2, 10 + i) + 0.05 * ruido1(t * 9, 30 + i)
        d2 = (xx - vx) ** 2 + (yy - vy) ** 2
        L += (I * k * fl * np.exp(-d2 / (2 * rr * rr)))[..., None] * QUENTE
    if verde is not None:
        gx, gy, gI, gr = verde
        d2 = (xx - gx) ** 2 + (yy - gy) ** 2
        L += (gI * np.exp(-d2 / (2 * gr * gr)))[..., None] * VERDE * 2.2
    return cv2.resize(L, (w, h), interpolation=cv2.INTER_LINEAR)


# =============================================================== câmera
def camera(plano, cx, cy, F, rot=0.0, incl=0.18, t=0.0, mao_livre=1.0, foco=(0.5, 0.55), dof=1.0, sem=0):
    """Projeta o plano da mesa na tela. F = tamanho (px do plano) que cabe na menor dimensão da tela.
    incl > 0 inclina a mesa (perspectiva 3/4). mao_livre = intensidade da câmera na mão."""
    dx = 9 * ruido1(t * 0.35, sem + 1) * mao_livre; dy = 7 * ruido1(t * 0.31, sem + 2) * mao_livre
    dr = 0.35 * ruido1(t * 0.27, sem + 3) * mao_livre
    s = F / min(W, H)
    hw, hh = W * s / 2, H * s / 2
    # quadrilátero no plano que aparece na tela (topo mais largo = mais longe)
    quad = np.array([[-hw * (1 + incl), -hh], [hw * (1 + incl), -hh], [hw, hh], [-hw, hh]], np.float32)
    a = math.radians(rot + dr); c, sn = math.cos(a), math.sin(a)
    quad = quad @ np.array([[c, sn], [-sn, c]], np.float32) + np.array([cx + dx * s, cy + dy * s], np.float32)
    tela = np.array([[0, 0], [W, 0], [W, H], [0, H]], np.float32)
    M = cv2.getPerspectiveTransform(tela, quad)
    img = cv2.warpPerspective(plano, M, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)
    if dof > 0:
        img = profundidade(img, foco, dof)
    return img


def profundidade(img, foco=(0.5, 0.55), forca=1.0):
    peq = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    bl = cv2.resize(cv2.GaussianBlur(peq, (0, 0), 3.2), (W, H), interpolation=cv2.INTER_LINEAR)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - foco[0] * W) / W) ** 2 * 0.35 + ((yy - foco[1] * H) / H) ** 2)
    m = (ss(0.10, 0.48, d) * forca)[..., None]
    return img * (1 - m) + bl * m


# =============================================================== vela de lado e fumaça (espaço de tela)
def vela_lado(img, x, y, esc, t, acesa=1.0, semente=0, fumaca_t=None):
    """Vela vista de lado: corpo de cera, pavio, chama tremendo e brilho. (x, y) = topo da vela."""
    hc, wc = int(320 * esc), int(70 * esc)
    corpo = np.zeros((H, W), np.float32)
    cv2.rectangle(corpo, (int(x - wc / 2), int(y)), (int(x + wc / 2), int(y + hc)), 1.0, -1)
    cv2.ellipse(corpo, (int(x), int(y)), (int(wc / 2), int(wc / 7)), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
    corpo = cv2.GaussianBlur(corpo, (0, 0), 1.2)[..., None]
    yy = np.arange(H, dtype=np.float32)[:, None, None]
    luz_corpo = np.clip(1.15 - (yy - y) / (hc * 1.1), 0.12, 1.15) * (0.25 + 0.75 * acesa)
    img[:] = img * (1 - corpo) + OSSO * 0.75 * luz_corpo * corpo
    cv2.line(img, (int(x), int(y)), (int(x + 2 * esc), int(y - 16 * esc)), (0.05, 0.04, 0.03), max(1, int(3 * esc)), cv2.LINE_AA)
    if acesa > 0.02:
        sway = 5 * esc * ruido1(t * 1.7, semente); alt = 72 * esc * (0.9 + 0.12 * ruido1(t * 5, semente + 3)) * acesa
        base_y = y - 14 * esc
        pts = []
        for k in np.linspace(0, 1, 24):
            larg = 13 * esc * math.sin(math.pi * min(1, k * 1.15)) * (1 - k) ** 0.35 * acesa
            pts.append((x + sway * k ** 2 + larg, base_y - alt * k))
        for k in np.linspace(1, 0, 24):
            larg = 13 * esc * math.sin(math.pi * min(1, k * 1.15)) * (1 - k) ** 0.35 * acesa
            pts.append((x + sway * k ** 2 - larg, base_y - alt * k))
        ch = np.zeros((H, W), np.float32)
        cv2.fillPoly(ch, [np.int32(pts)], 1.0, cv2.LINE_AA)
        ch = cv2.GaussianBlur(ch, (0, 0), 2.2 * esc + 0.5)
        nucleo = cv2.GaussianBlur(cv2.erode(ch, np.ones((int(7 * esc) + 1,) * 2, np.uint8)), (0, 0), 2)
        img += ch[..., None] * np.array([1.0, 0.55, 0.18]) * 0.9 + nucleo[..., None] * np.array([0.9, 0.85, 0.6])
        yy2, xx2 = np.mgrid[0:H, 0:W].astype(np.float32)
        d2 = ((xx2 - x) ** 2 + (yy2 - (base_y - alt * 0.4)) ** 2) / (260 * esc) ** 2
        img += (np.exp(-d2 * 2.2) * 0.22 * acesa)[..., None] * QUENTE
    if fumaca_t is not None and fumaca_t > 0:
        fum = np.zeros((H, W), np.float32)
        for fio in range(2):
            pts = []
            for k in np.linspace(0, 1, 80):
                sub = k * min(1.0, fumaca_t / 2.2) * 560 * esc
                onda = 40 * esc * k ** 1.5 * math.sin(k * 3.2 + fumaca_t * 0.9 + fio * 1.3) + 10 * esc * k * math.sin(k * 9 + fumaca_t * 2)
                pts.append((x + onda + fio * 5, y - 16 * esc - sub))
            cv2.polylines(fum, [np.int32(pts)], False, 0.7 - 0.25 * fio, max(1, int(4 * esc)), cv2.LINE_AA)
        fum = cv2.GaussianBlur(fum, (0, 0), 6 * esc) * max(0.0, 1 - fumaca_t / 5) * 1.6
        img += fum[..., None] * np.array([0.55, 0.55, 0.55]) * 0.7


# =============================================================== cenas
def plano_mesa(w=2400, h=2400, sem=1):
    return madeira(w, h, sem).copy()


def c0_abertura(t):
    """0-4: preto, chuva e zumbido. Uma chama acende."""
    img = np.zeros((H, W, 3), np.float32) + 0.004
    acende = ss(1.2, 1.9, t)
    if t > 1.15:
        es = min(W, H) / 1080 * 1.25
        cx, cy = W / 2, H * 0.62
        # mesa sugerida pela luz
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        mesa = (yy > cy + 300 * es).astype(np.float32)[..., None] * madeira(W, H, 3)[:H, :W]
        luz = np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * (520 * es) ** 2))[..., None] * QUENTE * acende
        img += mesa * luz * 1.6
        vela_lado(img, cx, cy, es, t, acende, semente=1)
        push = 1 + 0.04 * ss(1.5, 4.0, t)
        img = cv2.warpAffine(img, cv2.getRotationMatrix2D((cx, cy), 0, push), (W, H))
    return img


def c1_envelope(t):
    """4-9: mãos deslizam um envelope lacrado; carimbo vermelho bate."""
    pl = plano_mesa(sem=2)
    cx, cy = 1200, 1200
    colar(pl, pagina("kit_21", 820), 760, 1080, -14, op=0.95)  # carta por baixo
    k = ss(0.0, 1.5, t)
    ex = 2100 - (2100 - cx) * k; ey = 1300 - 100 * k
    env = pagina("kit_20", 900)
    colar(pl, env, ex, ey, 6 - 8 * k)
    if t < 2.4:  # mão empurrando o envelope, depois sai
        sai = ss(1.7, 2.4, t)
        mao(pl, ex + 380 + sai * 600, ey + 120 + sai * 200, -95, 1.55)
    if t > 2.55:  # carimbo bate
        q = ss(2.55, 2.68, t)
        c = carimbo("ONLY WHEN\nCONSULTATION 1\nSAYS SO", tam=50)
        colar(pl, c, cx + 110, cy + 260, -7, 1.35 - 0.35 * q, op=q, sombra=0)
    L = mapa_luz(pl.shape, [(500, 900, 1.25, 700), (1900, 1700, 0.9, 650), (1500, 500, 0.5, 500)], t)
    pl *= L
    F = 1250 - 160 * ss(0, 5, t)
    tremor = 6 * math.exp(-(t - 2.6) * 12) if t > 2.6 else 0
    return camera(pl, cx + tremor, cy + 60, F, rot=-3, incl=0.22, t=t, foco=(0.52, 0.55), sem=11)


def doc_close(t, nome, larg, cx, cy, F, rot, sem, extra=None, luz=None, verde=None, incl=0.16):
    pl = plano_mesa(sem=sem)
    colar(pl, pagina(nome, larg), 1200, 1200, rot)
    if extra:
        extra(pl)
    pl *= mapa_luz(pl.shape, luz or [(700, 800, 1.35, 750), (1800, 1500, 0.8, 600)], t, verde=verde)
    return camera(pl, cx, cy, F, rot=rot * 0.3, incl=incl, t=t, foco=(0.5, 0.5), sem=sem)


def c2_documentos(t):
    """9-15: cortes rápidos de documentos; um dedo percorre o horário 00:44."""
    if t < 1.0:  # boletim policial com tarja preta e fita
        def extra(pl):
            ox, oy = 1200 - 650, 1200 - 919  # canto da página (1300 px de largura)
            esc = 1300 / 1408
            for (x0, y0, x1) in [(420, 470, 900), (300, 505, 760), (560, 540, 1010), (300, 645, 620)]:
                cv2.rectangle(pl, (int(ox + x0 * esc), int(oy + y0 * esc)), (int(ox + x1 * esc), int(oy + (y0 + 26) * esc)), (0.02, 0.02, 0.02), -1)
            colar(pl, fita(260, 70, 1), ox + 120, oy + 40, -32, sombra=0.2)
            colar(pl, fita(240, 66, 2), ox + 1230, oy + 1790, -28, sombra=0.2)
        return doc_close(t, "kit_24", 1300, 1150 + 30 * t, 1050 + 40 * t, 1150, 3, 21, extra)
    if t < 1.9:  # mensagens, foto de celular com flash
        img = doc_close(t, "kit_25", 1300, 1200, 1100, 1250, -4, 22, luz=[(1200, 1150, 1.8, 900)])
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        flash = np.exp(-(((xx - W * 0.5) / W) ** 2 + ((yy - H * 0.45) / H) ** 2) * 3.0)[..., None]
        img = np.clip(img * (0.55 + 1.3 * flash) * np.array([0.95, 1.0, 1.08]), 0, 1.2)
        if t - 1.0 < 1 / FPS:
            img = img * 0.2 + 0.8
        return img
    if t < 2.8:  # relatório dos sensores, luz verde de monitor
        return doc_close(t, "kit_26", 1300, 1250, 1150 - 30 * (t - 1.9), 1100, 2, 23, verde=(2200, 600, 0.8, 900))
    if t < 3.4:  # capa do dossiê
        return doc_close(t, "kit_15", 1300, 1200, 1150, 1500, -2, 24)
    # log detalhado: o dedo desce até 00:44
    lt = t - 3.4
    larg = 1500; esc = larg / 1408
    ox, oy = 1200 - larg / 2, 1200 - 1991 * esc / 2
    alvo_y = oy + 598 * esc; col_x = ox + 220 * esc
    def extra(pl):
        y = oy + 500 * esc + (alvo_y - (oy + 500 * esc)) * ss(0.3, 1.6, lt)
        if lt > 1.75:
            cv2.line(pl, (int(ox + 190 * esc), int(alvo_y + 16)), (int(ox + 190 * esc + 70 * esc * ss(1.75, 2.0, lt)), int(alvo_y + 16)),
                     tuple(float(v) for v in SANGUE), 4, cv2.LINE_AA)
        mao(pl, col_x + 40, y + 205, -12, 1.25, "aponta")
    return doc_close(lt, "kit_42", larg, col_x + 260, alvo_y + 60 + 30 * (1 - ss(0, 2.4, lt)), 820 - 80 * ss(0, 2.6, lt), 0, 25, extra,
                     luz=[(col_x - 200, alvo_y - 300, 1.4, 650), (2100, 1700, 0.6, 600)], verde=(2300, 300, 0.5, 700))


# --- o círculo visto de cima
CIRC_C = (1200, 1200); CIRC_R = 560
LUGARES = [i * 60 - 90 for i in range(6)]  # 6 lugares; o vazio é o de baixo (índice 3, 90 graus)
VAZIO = 2


def cabeca(dst, x, y, ang, esc, resp):
    """Silhueta de quem está sentado, vista de cima e de costas: ombros e cabeça (cabelo)."""
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    def P(px, py): return (int(x + (px * c - py * s) * esc), int(y + (px * s + py * c) * esc))
    mk = np.zeros(dst.shape[:2], np.float32)
    cv2.ellipse(mk, P(0, 40), (int(150 * esc * resp), int(70 * esc)), ang, 0, 360, 1.0, -1, cv2.LINE_AA)
    cv2.ellipse(mk, P(0, -10), (int(62 * esc), int(72 * esc)), ang, 0, 360, 1.0, -1, cv2.LINE_AA)
    mk = cv2.GaussianBlur(mk, (0, 0), 3)
    sh = cv2.GaussianBlur(np.roll(np.roll(mk, 20, 0), 14, 1), (0, 0), 14)
    dst *= (1 - 0.6 * sh[..., None])
    dst[:] = dst * (1 - mk[..., None]) + np.array([0.06, 0.05, 0.05], np.float32) * mk[..., None]
    borda = np.clip(mk - cv2.erode(mk, np.ones((9, 9), np.uint8)), 0, 1)
    vx, vy = CIRC_C[0] - x, CIRC_C[1] - y; n = math.hypot(vx, vy) + 1e-6
    yy, xx = np.mgrid[0:dst.shape[0], 0:dst.shape[1]].astype(np.float32)
    lado = np.clip(((xx - x) * vx + (yy - y) * vy) / (n * 80 * esc), 0, 1)
    dst += (borda * lado * 0.5)[..., None] * np.array([0.55, 0.42, 0.3], np.float32)


def cadeira(dst, x, y, ang, esc):
    """Cadeira de madeira vista de cima: assento, encosto com ripas e sombra longa."""
    c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    def P(px, py): return [x + (px * c - py * s_) * esc, y + (px * s_ + py * c) * esc]
    sh = np.zeros(dst.shape[:2], np.float32)
    cv2.fillPoly(sh, [np.int32(np.float32([P(-110, -95), P(110, -95), P(125, 230), P(-125, 230)]))], 1.0, cv2.LINE_AA)
    dst *= (1 - 0.6 * cv2.GaussianBlur(sh, (0, 0), 18)[..., None])
    assento = np.float32([P(-100, -90), P(100, -90), P(108, 95), P(-108, 95)])
    cv2.fillPoly(dst, [np.int32(assento)], (0.46, 0.32, 0.20), cv2.LINE_AA)
    for k in range(-2, 3):
        a, b = P(k * 40, -88), P(k * 42, 93)
        cv2.line(dst, (int(a[0]), int(a[1])), (int(b[0]), int(b[1])), (0.30, 0.20, 0.12), 3, cv2.LINE_AA)
    for px in (-104, 104):  # pernas traseiras e montantes do encosto
        a, b = P(px, 95), P(px * 1.05, 150)
        cv2.line(dst, (int(a[0]), int(a[1])), (int(b[0]), int(b[1])), (0.34, 0.23, 0.14), int(16 * esc), cv2.LINE_AA)
    a, b = P(-118, 150), P(118, 150)
    cv2.line(dst, (int(a[0]), int(a[1])), (int(b[0]), int(b[1])), (0.40, 0.28, 0.17), int(22 * esc), cv2.LINE_AA)
    for k in (-50, 0, 50):
        a, b = P(k, 98), P(k, 142)
        cv2.line(dst, (int(a[0]), int(a[1])), (int(b[0]), int(b[1])), (0.32, 0.22, 0.13), int(9 * esc), cv2.LINE_AA)
    cv2.polylines(dst, [np.int32(assento)], True, (0.22, 0.14, 0.08), 3, cv2.LINE_AA)


def cadeira_lado(img, x, chao, es, luz=1.0):
    """Cadeira de madeira vazia vista de frente/lado, em tela. chao = y do piso."""
    cor = np.array([0.40, 0.27, 0.16], np.float32) * luz
    esc_ = np.array([0.20, 0.13, 0.08], np.float32) * luz
    mk = np.zeros((H, W), np.float32); mk2 = np.zeros((H, W), np.float32)
    def L(m, a, b, e, v=1.0): cv2.line(m, (int(x + a[0] * es), int(chao + a[1] * es)), (int(x + b[0] * es), int(chao + b[1] * es)), v, max(1, int(e * es)), cv2.LINE_AA)
    for px in (-130, 130):
        L(mk, (px, 0), (px * 0.92, -300), 18)            # pernas da frente
        L(mk2, (px * 0.78, -40), (px * 0.74, -320), 15)   # pernas de trás
        L(mk2, (px * 0.74, -320), (px * 0.70, -720), 17)  # montantes do encosto
    assento = np.float32([[x - 160 * es, chao - 300 * es], [x + 160 * es, chao - 300 * es], [x + 125 * es, chao - 345 * es], [x - 125 * es, chao - 345 * es]])
    cv2.fillPoly(mk, [np.int32(assento)], 1.0, cv2.LINE_AA)
    L(mk, (-160, -300), (160, -300), 22)
    L(mk2, (-100, -700), (100, -700), 34)                # travessa de cima
    for px in (-45, 0, 45):
        L(mk2, (px, -360), (px * 0.95, -690), 11)        # ripas
    yy = np.arange(H, dtype=np.float32)[:, None, None]
    grad = np.clip(0.55 + (yy - (chao - 600 * es)) / (900 * es), 0.3, 1.2)
    for m, c_ in ((mk2, esc_), (mk, cor)):
        m = cv2.GaussianBlur(m, (0, 0), 1.3)[..., None]
        img[:] = img * (1 - m) + c_ * grad * m
    sh = np.zeros((H, W), np.float32)
    cv2.ellipse(sh, (int(x + 40 * es), int(chao + 8 * es)), (int(230 * es), int(36 * es)), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
    img *= (1 - 0.6 * cv2.GaussianBlur(sh, (0, 0), 14 * es)[..., None])


def cena_circulo(t, apagadas=(), escuro=1.0):
    pl = madeira(2400, 2400, 7, 0.8, tabuas=150).copy()
    colar(pl, pagina("kit_51", 620), CIRC_C[0], CIRC_C[1], 0, sombra=0.4)
    copo(pl, CIRC_C[0] + 2, CIRC_C[1] + 105, 34)
    velas = []
    for i in range(5):
        a = math.radians(i * 72 - 54)
        vx, vy = CIRC_C[0] + 390 * math.cos(a), CIRC_C[1] + 390 * math.sin(a)
        apaga = 0.0 if i in apagadas else None
        vela_cima(pl, vx, vy, 30, 0.0 if i in apagadas else 1.0, t, i)
        velas.append((vx, vy, 1.0 * escuro, 520, apaga) if apaga is not None else (vx, vy, 1.0 * escuro, 520))
    for i, ang in enumerate(LUGARES):
        a = math.radians(ang)
        px, py = CIRC_C[0] + CIRC_R * 1.35 * math.cos(a), CIRC_C[1] + CIRC_R * 1.35 * math.sin(a)
        if i == VAZIO:
            cadeira(pl, px, py, ang - 90, 1.25)
        else:
            cabeca(pl, px, py, ang - 90, 1.25, 1 + 0.02 * math.sin(t * 1.4 + i))
    pl *= mapa_luz(pl.shape, velas, t, amb=0.035)
    return pl


def c3_circulo(t):
    pl = cena_circulo(t)
    a = math.radians(LUGARES[VAZIO])
    vx, vy = CIRC_C[0] + CIRC_R * 1.35 * math.cos(a), CIRC_C[1] + CIRC_R * 1.35 * math.sin(a)
    k = ss(0, 6, t)
    cx, cy = CIRC_C[0] + (vx - CIRC_C[0]) * 0.35 * k, CIRC_C[1] + (vy - CIRC_C[1]) * 0.35 * k
    return camera(pl, cx, cy, 1650 - 450 * k, rot=-8 + 10 * k, incl=0.05, t=t, mao_livre=0.6, foco=(0.5, 0.5), dof=0.5, sem=31)


def c4_tabuleiro(t):
    """21-27: o copo desliza até o D manchado; as mãos saltam para trás."""
    pl = plano_mesa(sem=4)
    larg = 1500; esc = larg / 1991
    ox, oy = 1200 - larg / 2, 1200 - 1408 * esc / 2
    colar(pl, pagina("kit_51", larg), 1200, 1200, 0, sombra=0.5)
    ini = (ox + 985 * esc, oy + 700 * esc); fim = (ox + 520 * esc, oy + 345 * esc)
    # deslize em solavancos
    passos = [(1.2, 0.18), (2.0, 0.42), (2.6, 0.55), (3.3, 0.86), (3.8, 1.0)]
    p = 0.0; tant = 1.0; pant = 0.0
    for tp, pp in passos:
        if t >= tp: p = pp; tant, pant = tp, pp
        else:
            p = pant + (pp - pant) * ss(tant, tp, t); break
    gx, gy = ini[0] + (fim[0] - ini[0]) * p, ini[1] + (fim[1] - ini[1]) * p
    R = 95
    copo(pl, gx, gy, R)
    solta = ss(4.6, 4.9, t)
    for ang, dist in ((180, 1.0), (60, 1.0), (-60, 1.0)):  # três mãos com o dedo no copo
        a = math.radians(ang - 90)
        fx, fy = gx + math.cos(a) * (R + 20) * (1 + solta * 4.5), gy + math.sin(a) * (R + 20) * (1 + solta * 4.5)
        mao(pl, fx + math.cos(a) * 190, fy + math.sin(a) * 190, ang + 180, 1.05 - 0.1 * solta, "aponta")
    L = mapa_luz(pl.shape, [(500, 700, 1.3, 650), (1950, 800, 1.1, 600), (1250, 1950, 1.0, 650)], t * (1 + 0.6 * ss(3, 5, t)))
    pl *= L
    k = ss(0, 6, t)
    return camera(pl, 1200 + (fim[0] - 1200) * 0.45 * k, 1180 + (fim[1] - 1180) * 0.45 * k, 1350 - 330 * k, rot=4, incl=0.25, t=t,
                  mao_livre=1.0 + 1.5 * solta, foco=(0.48, 0.48), sem=41)


def c5_vela_apaga(t):
    """27-33: uma vela apaga; sobe um fio de fumaça."""
    img = np.zeros((H, W, 3), np.float32)
    es = min(W, H) / 1080
    base_y = H * 0.66
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    mesa = madeira(W, H, 9)[:H, :W] * (yy > base_y + 250 * es)[..., None]
    apaga = 1 - ss(1.4, 1.75, t)
    luz = (np.exp(-((xx - W * 0.5) ** 2 + (yy - base_y) ** 2) / (2 * (480 * es) ** 2)) * (0.35 + 0.65 * apaga)
           + 0.8 * np.exp(-((xx - W * 0.5 + 330 * es) ** 2 + (yy - base_y) ** 2) / (2 * (380 * es) ** 2))
           + 0.8 * np.exp(-((xx - W * 0.5 - 330 * es) ** 2 + (yy - base_y) ** 2) / (2 * (380 * es) ** 2)))[..., None] * QUENTE
    img += mesa * luz * 1.3
    vela_lado(img, W * 0.5 - 330 * es, base_y - 40 * es, es * 0.85, t, 1.0, 5)
    vela_lado(img, W * 0.5 + 330 * es, base_y - 10 * es, es * 0.85, t, 1.0, 6)
    vela_lado(img, W * 0.5, base_y - 70 * es, es, t, apaga, 7, fumaca_t=(t - 1.6) if t > 1.6 else None)
    push = 1 + 0.06 * ss(0, 6, t)
    img = cv2.warpAffine(img, cv2.getRotationMatrix2D((W / 2, base_y - 80 * es), 0.4 * math.sin(t * 0.5), push), (W, H))
    return profundidade(img, (0.5, 0.45), 0.6)


def c6_cadeira(t):
    """33-38: quase escuro; a cadeira vazia de frente, velas no chão, costas desfocadas em primeiro plano."""
    es = min(W, H) / 1080
    img = np.zeros((H, W, 3), np.float32) + 0.006
    chao = H * 0.74
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    piso = madeira(W, H, 15, 0.9, tabuas=0)[:H, :W] * (yy > chao - 40 * es)[..., None]
    fl = 1 + 0.08 * ruido1(t * 2.5, 3) - 0.35 * (ss(3.3, 3.45, t) - ss(3.6, 4.0, t))
    luz = (0.9 * np.exp(-((xx - W * 0.5) ** 2 + (yy - chao) ** 2) / (2 * (520 * es) ** 2))
           + 0.25 * np.exp(-((xx - W * 0.5) ** 2 + (yy - (chao - 400 * es)) ** 2) / (2 * (600 * es) ** 2)))[..., None] * QUENTE * fl
    img += piso * luz * 1.4 + luz * 0.05
    push = ss(0, 5, t)
    cadeira_lado(img, W * 0.5, chao, es * (0.95 + 0.08 * push), luz=0.9 * fl)
    for vx, k in ((-360, 8), (380, 9)):
        vela_lado(img, W * 0.5 + vx * es, chao - 150 * es * 0.6, es * 0.55, t, 1.0, k)
    img = profundidade(img, (0.5, 0.55), 0.6)
    # costas de duas pessoas, desfocadas, nas bordas do quadro
    fg = np.zeros((H, W), np.float32)
    for sx in (-1, 1):
        cx_ = W * 0.5 + sx * (W * 0.5 - 60 * es) if W > H else W * 0.5 + sx * (W * 0.46)
        cv2.ellipse(fg, (int(cx_), int(H + 60 * es)), (int(330 * es), int(260 * es)), 0, 0, 360, 1.0, -1)
        cv2.circle(fg, (int(cx_ - sx * 40 * es), int(H - 250 * es)), int(120 * es), 1.0, -1)
    fg = cv2.GaussianBlur(fg, (0, 0), 30 * es)[..., None]
    img = img * (1 - fg * 0.95)
    z = 1 + 0.07 * push
    return cv2.warpAffine(img, cv2.getRotationMatrix2D((W / 2, chao - 300 * es), 0.3 * math.sin(t * 0.6), z), (W, H))


def c7_kit(t):
    """38-43: corte seco: o kit sobre a mesa; depois o copo virado sobre HELLO."""
    if t < 2.8:
        pl = madeira(2400, 2400, 12).copy()
        itens = [("kit_15", 560, 620, 760, -6), ("kit_20", 600, 1260, 700, 4), ("kit_24", 520, 1880, 820, -3),
                 ("kit_26", 520, 640, 1560, 5), ("kit_40", 520, 1240, 1500, -4), ("kit_21", 520, 1830, 1580, 3),
                 ("kit_60", 560, 1250, 2180, 0)]
        for nome, larg, x, y, r in itens:
            colar(pl, pagina(nome, larg), x, y, r, sombra=0.45)
        colar(pl, carimbo("CASE No. 4471", tam=40, rot=8), 1460, 980, 0, sombra=0)
        pl *= mapa_luz(pl.shape, [(1200, 1100, 1.25, 1300)], t, amb=0.25)
        return camera(pl, 1220, 1250, 1900 - 120 * ss(0, 2.8, t), rot=0, incl=0.02, t=t, mao_livre=0.3, dof=0.25, sem=71)
    lt = t - 2.8
    pl = plano_mesa(sem=13)
    larg = 1700; esc = larg / 1991
    ox, oy = 1200 - larg / 2, 1200 - 1408 * esc / 2
    colar(pl, pagina("kit_51", larg), 1200, 1200, 0, sombra=0.5)
    hx, hy = ox + 316 * esc, oy + 1236 * esc
    copo(pl, hx, hy - 10, 150, virado=True)
    pl *= mapa_luz(pl.shape, [(hx + 500, hy - 500, 1.4, 700), (hx - 600, hy + 300, 0.6, 500)], lt)
    return camera(pl, hx + 20, hy - 30, 760 - 60 * ss(0, 2.2, lt), rot=-2, incl=0.1, t=lt, mao_livre=0.5, foco=(0.5, 0.5), dof=0.7, sem=72)


def c8_titulo(t):
    img = np.zeros((H, W, 3), np.float32)
    return img


CENAS = [(0.0, c0_abertura), (4.0, c1_envelope), (9.0, c2_documentos), (15.0, c3_circulo), (21.0, c4_tabuleiro),
         (27.0, c5_vela_apaga), (33.0, c6_cadeira), (38.0, c7_kit), (42.8, c8_titulo)]

LEGENDAS = [(33.35, 35.6, "Which one of us is going to..."), (36.35, 37.75, "...leave?")]


# =============================================================== textos e acabamento
def texto_rgba(txt, f, cor=(1, 1, 1), sombra=True, espaco=0):
    larg = int(f.getlength(txt) + espaco * len(txt) + 40); alt = int(f.size * 1.6)
    im = Image.new("RGBA", (larg, alt), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x = 20
    for ch in txt:
        if sombra:
            d.text((x + 2, 14), ch, font=f, fill=(0, 0, 0, 200))
        d.text((x, 12), ch, font=f, fill=tuple(int(c * 255) for c in cor) + (255,))
        x += f.getlength(ch) + espaco
    return np.asarray(im).astype(np.float32) / 255


def por_texto(img, rgba, cx, cy, op=1.0):
    h, w = rgba.shape[:2]
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xb <= xa or yb <= ya:
        return
    p = rgba[ya - y0:yb - y0, xa - x0:xb - x0]
    a = p[..., 3:4] * op
    img[ya:yb, xa:xb] = img[ya:yb, xa:xb] * (1 - a) + p[..., :3] * a


def titulo(img, t):
    if t < 42.95:
        return
    lt = t - 42.95
    es = min(W, H) / 1080
    vert = H > W
    f1 = fonte_var("EBGaramond-var.ttf", int((92 if not vert else 84) * es), 500)
    linhas = ["THE GLASS DIDN'T STOP"] if not vert else ["THE GLASS", "DIDN'T STOP"]
    op = ss(0.0, 0.5, lt)
    y = H * (0.42 if not vert else 0.40)
    for i, l in enumerate(linhas):
        por_texto(img, texto_rgba(l, f1, OSSO, espaco=int(10 * es)), W / 2, y + i * 110 * es, op)
    y2 = y + len(linhas) * 110 * es + 10 * es
    f2 = fonte_var("EBGaramond-var.ttf", int(30 * es), 400)
    sub = ["A printable investigative horror game.", "3 to 6 players · 2h30 · 16+"]
    for i, l in enumerate(sub):
        por_texto(img, texto_rgba(l, f2, (0.72, 0.68, 0.60)), W / 2, y2 + i * 46 * es, ss(0.35, 0.9, lt))
    f3 = fonte("CourierPrime-Regular.ttf", int(28 * es))
    por_texto(img, texto_rgba("It did not end here.", f3, tuple(SANGUE * 1.35)), W / 2, y2 + 150 * es, ss(1.05, 1.45, lt))
    f4 = fonte("CourierPrime-Regular.ttf", int(20 * es))
    por_texto(img, texto_rgba("LIMIAR  ·  CASE No. 4471", f4, (0.45, 0.43, 0.40)), W / 2, H - 70 * es, ss(0.3, 0.8, lt) * 0.8)


def subtitulo(img, t):
    es = min(W, H) / 1080
    f = fonte_var("EBGaramond-var.ttf", int(46 * es), 500)
    for t0, t1, txt in LEGENDAS:
        if t0 <= t < t1:
            op = min(ss(t0, t0 + 0.15, t), 1 - ss(t1 - 0.2, t1, t))
            rg = texto_rgba(txt, f, (0.93, 0.90, 0.84))
            yb = H * (0.86 if W > H else 0.74)
            # faixa escura suave atrás para legibilidade
            hh = rg.shape[0]; y0 = int(yb - hh / 2)
            img[max(0, y0 - 10):y0 + hh + 10] *= (1 - 0.35 * op)
            por_texto(img, rg, W / 2, yb, op)
    if 2.2 < t < 3.9:  # identificação do caso, datilografada
        f2 = fonte("CourierPrime-Regular.ttf", int(26 * es))
        s = "LIMIAR  ·  CASE No. 4471"
        n = int(len(s) * ss(2.2, 3.0, t))
        por_texto(img, texto_rgba(s[:n], f2, (0.62, 0.58, 0.52)), W / 2, H * (0.16 if W > H else 0.2), 1 - ss(3.6, 3.9, t))


def acabamento(img, t):
    # gradação: pretos quase pretos, sombras puxando para o verde, papel cor de osso
    img = np.clip(img, 0, 1.6)
    lum = img.mean(2, keepdims=True)
    som = np.clip(1 - lum * 3.0, 0, 1)
    img = img + som * (VERDE - 0.18) * 0.06
    img = img / (1 + img * 0.35) * 1.18  # rolagem suave dos realces
    img = np.clip((img - 0.015) * 1.04, 0, 1)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    vin = 1 - 0.55 * np.clip((((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2), 0, 1) ** 1.3
    img *= vin[..., None]
    r = np.random.default_rng(int(t * FPS) + 7)
    gr = cv2.resize(r.standard_normal((H // 2, W // 2)).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
    img += gr[..., None] * (0.030 + 0.03 * (1 - img.mean(2, keepdims=True)))
    if r.random() < 0.25:  # poeira de película
        for _ in range(r.integers(1, 4)):
            cv2.circle(img, (int(r.integers(0, W)), int(r.integers(0, H))), int(r.integers(1, 3)), (0.8, 0.78, 0.7), -1, cv2.LINE_AA)
    # leve aberração cromática
    img[:, 2:, 0] = img[:, :-2, 0] * 0.5 + img[:, 2:, 0] * 0.5
    return np.clip(img, 0, 1)


def quadro(t, com_texto=True):
    k = max(i for i, (t0, _) in enumerate(CENAS) if t0 <= t)
    t0, f = CENAS[k]
    img = f(t - t0)
    img = acabamento(img, t)
    # cortes: 2 quadros de preto entre as cenas (corte seco), exceto o corte duro do kit
    for tc, _ in CENAS[1:]:
        if 0 <= tc - t < 1 / FPS and tc not in (38.0,):
            img *= 0.15
    if com_texto:
        subtitulo(img, t)
        titulo(img, t)
    return (np.clip(img, 0, 1) * 255).astype(np.uint8)


def render(fmt):
    configurar(fmt)
    import audio
    wav = SAIDA / "trilha.wav"
    if not wav.exists():
        audio.gerar(wav)
    destino = SAIDA / f"trailer_glass_{fmt}.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", str(wav), "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", str(destino)], stdin=subprocess.PIPE)
    for i in range(int(TOTAL * FPS)):
        p.stdin.write(quadro(i / FPS).tobytes())
        if i % 120 == 0:
            print(f"  {fmt} {i / FPS:.0f}s", flush=True)
    p.stdin.close(); p.wait(); print("✔", destino)


def capas():
    for fmt in ("16x9", "9x16"):
        configurar(fmt)
        img = quadro(34.9, com_texto=False).astype(np.float32) / 255
        Image.fromarray((img * 255).astype(np.uint8)).save(SAIDA / f"capa_circulo_{fmt}.jpg", quality=94)
        es = min(W, H) / 1080
        vert = H > W
        f1 = fonte_var("EBGaramond-var.ttf", int(84 * es), 500)
        linhas = ["THE GLASS DIDN'T STOP"] if not vert else ["THE GLASS", "DIDN'T STOP"]
        y = H * (0.14 if not vert else 0.12)
        img[: int(y + 230 * es)] *= np.linspace(0.35, 1, int(y + 230 * es))[:, None, None]
        for i, l in enumerate(linhas):
            por_texto(img, texto_rgba(l, f1, OSSO, espaco=int(9 * es)), W / 2, y + i * 100 * es)
        f3 = fonte("CourierPrime-Regular.ttf", int(26 * es))
        por_texto(img, texto_rgba("LIMIAR  ·  CASE No. 4471", f3, tuple(SANGUE * 1.4)), W / 2, y + len(linhas) * 100 * es + 10 * es)
        Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(SAIDA / f"capa_titulo_{fmt}.jpg", quality=94)
        print("✔ capas", fmt)


if __name__ == "__main__":
    if sys.argv[1] == "quadros":
        configurar(sys.argv[2])
        for t in map(float, sys.argv[3:]):
            Image.fromarray(quadro(t)).save(f"/tmp/claude-0/-home-user/49285ffb-7f0d-5d3e-b525-b06b6e4f7f75/scratchpad/trailer/q_{sys.argv[2]}_{t:05.2f}.jpg", quality=88)
    elif sys.argv[1] == "capa":
        capas()
    else:
        render(sys.argv[1])
