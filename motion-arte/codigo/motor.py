"""Motor de motion para a arte (vermelho, preto e creme, grafismos tribais).

Primitivas pensadas para o estilo:
  desenhar()   o traço "se desenha" seguindo a linha, como uma caneta (write-on geodésico)
  ferver()     line boil: o traço treme de leve em 12 fps, cara de animação à mão
  colar()      cola uma peça RGBA com escala, rotação, opacidade e posição
  pop()        entrada com exagero (overshoot), estilo sticker
  pisar()      tempo "em degraus" (stop-motion, 12 fps) para qualquer animação
  texto_kin()  palavra que bate na tela, com tremida stop-motion
  tremer()     sacudida de câmera no impacto
  rgb_split()  separação de cor no impacto
"""
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
ARTES = Path("/tmp/claude-0/rec/artes_ref/Artes")
FONTES = Path("/tmp/claude-0/rec/canal-dark-terror/assets/fontes")
VERM, PRETO, CREME = (232, 6, 6), (8, 6, 6), (251, 238, 236)


# ---------------------------------------------------------------- carregar
@lru_cache(None)
def carregar(nome, larg=None, alt=None, chave_branco=False):
    """RGBA float32 0..1 (não pré-multiplicado). chave_branco: tinta preta sobre branco vira transparente."""
    im = Image.open(ARTES / nome).convert("RGBA")
    if larg or alt:
        if larg and alt:
            s = max(larg / im.width, alt / im.height)
        else:
            s = (larg / im.width) if larg else (alt / im.height)
        im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32) / 255
    if chave_branco:
        lum = a[..., :3].mean(2)
        a = a.copy(); a[..., 3] = np.clip((0.92 - lum) / 0.6, 0, 1) * a[..., 3]; a[..., :3] = 0.03
    return a


def recolorir(rgba, cor):
    out = rgba.copy(); out[..., :3] = np.array(cor, np.float32) / 255; return out


def fundo(cor):
    return np.ones((H, W, 3), np.float32) * (np.array(cor, np.float32) / 255)


# ---------------------------------------------------------------- tempo
def pisar(t, fps=12):
    """Tempo em degraus: animação 'on twos' (12 fps), cara de stop-motion."""
    return np.floor(t * fps) / fps


def suave(x):
    x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


def sai_rapido(x):  # ease-out forte
    x = np.clip(x, 0, 1); return 1 - (1 - x) ** 4


def overshoot(x, s=2.2):  # passa do ponto e volta (back-out)
    x = np.clip(x, 0, 1) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2


# ---------------------------------------------------------------- colar
def colar(dst, rgba, cx, cy, esc=1.0, rot=0.0, op=1.0, ancora=(0.5, 0.5)):
    """Cola rgba com o ponto 'ancora' (fração da peça) em (cx, cy) da tela."""
    if op <= 0.002 or esc <= 0.002:
        return dst
    h, w = rgba.shape[:2]
    M = cv2.getRotationMatrix2D((w * ancora[0], h * ancora[1]), rot, esc)
    M[0, 2] += cx - w * ancora[0]; M[1, 2] += cy - h * ancora[1]
    # recorta só a área ocupada, para ficar rápido
    cantos = np.array([[0, 0, 1], [w, 0, 1], [0, h, 1], [w, h, 1]], np.float32) @ M.T
    x0, y0 = np.floor(cantos.min(0)).astype(int); x1, y1 = np.ceil(cantos.max(0)).astype(int)
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if x1 <= x0 or y1 <= y0:
        return dst
    M2 = M.copy(); M2[0, 2] -= x0; M2[1, 2] -= y0
    pedaco = cv2.warpAffine(rgba, M2, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    a = pedaco[..., 3:4] * op
    reg = dst[y0:y1, x0:x1]
    reg[:] = reg * (1 - a) + pedaco[..., :3] * a
    return dst


def pop(t, t0, dur=0.35):
    """Escala de entrada de sticker: 0 -> passa de 1 -> 1."""
    return max(0.0, overshoot((t - t0) / dur)) if t >= t0 else 0.0


# ---------------------------------------------------------------- line boil
@lru_cache(None)
def _campo(h, w, semente, amp):
    r = np.random.default_rng(semente)
    pequeno = r.standard_normal((max(2, h // 60), max(2, w // 60), 2)).astype(np.float32)
    d = cv2.resize(pequeno, (w, h), interpolation=cv2.INTER_CUBIC) * amp
    gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    return gx + d[..., 0], gy + d[..., 1]


def ferver(rgba, t, amp=2.2, fps=12, quadros=3):
    """Line boil: alterna 3 deformações leves a 12 fps (o traço 'respira' como desenho à mão)."""
    k = int(t * fps) % quadros
    mx, my = _campo(rgba.shape[0], rgba.shape[1], 11 + k, amp)
    return cv2.remap(rgba, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))


# ---------------------------------------------------------------- write-on
@lru_cache(None)
def _ordem_traco(nome, larg, alt, chave_branco, red=3):
    """Para cada pixel de tinta, 'quando' a caneta passa ali (0..1): crescimento geodésico ao longo do traço.
    Quando um pedaço termina, a caneta pula para o pedaço não desenhado mais próximo (da esquerda para a direita)."""
    rgba = carregar(nome, larg, alt, chave_branco)
    m = (rgba[..., 3] > 0.25).astype(np.uint8)
    pm = cv2.resize(m, (m.shape[1] // red, m.shape[0] // red), interpolation=cv2.INTER_AREA)
    pm = cv2.dilate((pm > 0).astype(np.uint8), np.ones((2, 2), np.uint8))
    dist = np.full(pm.shape, -1, np.int32)
    ker = np.ones((3, 3), np.uint8); passo = 0
    falta = pm.copy()
    while falta.any():
        ys, xs = np.nonzero(falta)
        i = np.argmin(xs * 4 + ys * 0.5)  # semente: tinta mais à esquerda
        frente = np.zeros_like(pm); frente[ys[i], xs[i]] = 1
        while frente.any():
            dist[frente > 0] = passo; falta[frente > 0] = 0; passo += 1
            frente = cv2.dilate(frente, ker) & falta
    d = dist.astype(np.float32); d[d < 0] = passo
    d = cv2.resize(d, (m.shape[1], m.shape[0]), interpolation=cv2.INTER_NEAREST)
    return d / max(1, passo)


def desenhar(nome, p, larg=None, alt=None, chave_branco=False, borda=0.02):
    """Peça com o traço revelado até a fração p (0..1)."""
    rgba = carregar(nome, larg, alt, chave_branco)
    if p >= 1:
        return rgba
    ordem = _ordem_traco(nome, larg, alt, chave_branco)
    vis = np.clip((p - ordem) / borda + 1, 0, 1)
    out = rgba.copy(); out[..., 3] *= vis
    return out


# ---------------------------------------------------------------- máscaras e transições
def mascara_diagonal(p, ang=-18, suav=6):
    """Cortina diagonal (como as colagens em faixa): 1 onde já passou."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    s, c = np.sin(np.radians(ang)), np.cos(np.radians(ang))
    proj = xx * c + yy * s
    lo, hi = proj.min(), proj.max()
    lim = lo + (hi - lo + 200) * p - 100
    return np.clip((lim - proj) / suav, 0, 1)[..., None]


def tremer(img, forca, semente):
    if forca <= 0.3:
        return img
    r = np.random.default_rng(semente)
    dx, dy = r.uniform(-forca, forca, 2)
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    return cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)


def rgb_split(img, px):
    if px < 1:
        return img
    out = img.copy(); px = int(px)
    out[:, px:, 0] = img[:, :-px, 0]; out[:, :-px, 2] = img[:, px:, 2]
    return out


def grao(img, t, forca=0.035):
    r = np.random.default_rng(int(pisar(t) * 12))
    n = r.standard_normal((H // 3, W // 3, 1)).astype(np.float32)
    return img + cv2.resize(n, (W, H), interpolation=cv2.INTER_NEAREST)[..., None] * forca


# ---------------------------------------------------------------- texto
@lru_cache(None)
def _fonte(nome, tam):
    return ImageFont.truetype(str(FONTES / nome), tam)


@lru_cache(None)
def texto_rgba(txt, tam=150, cor=CREME, contorno=PRETO, borda=10, fonte="Anton-Regular.ttf", semente=0):
    """Palavra com contorno grosso e leve inclinação aleatória por letra (cara de recorte)."""
    f = _fonte(fonte, tam)
    r = np.random.default_rng(semente)
    larg = int(sum(f.getlength(c) for c in txt) + borda * 4 + len(txt) * 4)
    im = Image.new("RGBA", (larg, int(tam * 1.5)), (0, 0, 0, 0))
    x = borda * 2
    for c in txt:
        letra = Image.new("RGBA", (int(f.getlength(c)) + borda * 4, int(tam * 1.5)), (0, 0, 0, 0))
        ImageDraw.Draw(letra).text((borda * 2, tam * 0.1), c, font=f, fill=cor, stroke_width=borda, stroke_fill=contorno)
        letra = letra.rotate(r.uniform(-5, 5), resample=Image.BICUBIC)
        im.alpha_composite(letra, (int(x - borda * 2), int(r.uniform(-6, 6))))
        x += f.getlength(c) + 4
    return np.asarray(im).astype(np.float32) / 255


def texto_kin(dst, txt, cx, cy, t, t0, tam=150, cor=CREME, contorno=PRETO, rot=-4, dur=0.18):
    """A palavra bate na tela (escala 1.6 -> 1 em ~5 quadros) e depois treme em stop-motion."""
    if t < t0:
        return dst
    k = sai_rapido((t - t0) / dur)
    esc = 1.6 - 0.6 * k
    tp = pisar(t)
    r = np.random.default_rng(int(tp * 12) + hash(txt) % 1000)
    j = r.uniform(-3, 3, 3)
    rgba = texto_rgba(txt, tam, cor, contorno, semente=hash(txt) % 97)
    return colar(dst, rgba, cx + j[0], cy + j[1], esc, rot + j[2] * 0.4, min(1, (t - t0) / 0.06))


# ================================================================ v2: novas primitivas
def branquear(rgba, lim=0.80, sat=0.14):
    """Troca o creme/papel da peça por branco puro (para a line art ganhar destaque no fundo branco)."""
    out = rgba.copy(); rgb = out[..., :3]
    claro = (rgb.mean(2) > lim) & (rgb.max(2) - rgb.min(2) < sat)
    rgb[claro] = 1.0
    return out


def matriz(rgba_shape, cx, cy, esc=1.0, rot=0.0, ancora=(0.5, 0.5)):
    h, w = rgba_shape[:2]
    M = cv2.getRotationMatrix2D((w * ancora[0], h * ancora[1]), rot, esc)
    M[0, 2] += cx - w * ancora[0]; M[1, 2] += cy - h * ancora[1]
    return M


def ponta_caneta(nome, p, larg=None, alt=None, chave_branco=False):
    """Onde está a 'caneta' quando o traço está em p (coordenadas da peça), ou None."""
    if p <= 0.003 or p >= 0.995:
        return None
    ordem = _ordem_traco(nome, larg, alt, chave_branco)[::3, ::3]
    a = carregar(nome, larg, alt, chave_branco)[::3, ::3, 3]
    ys, xs = np.nonzero((np.abs(ordem - p) < 0.012) & (a > 0.25))
    if len(xs) == 0:
        return None
    return float(xs.mean() * 3), float(ys.mean() * 3)


def desenhar_com_caneta(dst, nome, p, cx, cy, esc=1.0, rot=0.0, larg=None, alt=None, chave_branco=False, t=0.0, boil=2.0, cor_ponta=VERM):
    """Write-on + line boil + um ponto de tinta vermelho na ponta da caneta."""
    peca = desenhar(nome, p, larg, alt, chave_branco)
    if boil:
        peca = ferver(peca, t, boil)
    colar(dst, peca, cx, cy, esc, rot)
    pt = ponta_caneta(nome, p, larg, alt, chave_branco)
    if pt is not None:
        M = matriz(peca.shape, cx, cy, esc, rot)
        x, y = M @ np.array([pt[0], pt[1], 1.0])
        cor = np.array(cor_ponta, np.float32) / 255
        cv2.circle(dst, (int(x), int(y)), 22, tuple(float(c) * 0.6 + 0.4 for c in cor), -1, cv2.LINE_AA)
        cv2.circle(dst, (int(x), int(y)), 12, tuple(float(c) for c in cor), -1, cv2.LINE_AA)
    return dst


@lru_cache(None)
def _ruido_baixo(semente, escala=90, amp=1.0):
    r = np.random.default_rng(semente)
    p = r.standard_normal((H // escala + 2, W // escala + 2)).astype(np.float32)
    return cv2.resize(p, (W, H), interpolation=cv2.INTER_CUBIC) * amp


def mascara_pincel(p, ang=62, semente=1, aspereza=70):
    """Cortina diagonal com borda áspera de pincel. Devolve (máscara, faixa da borda)."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    s, c = np.sin(np.radians(ang)), np.cos(np.radians(ang))
    proj = xx * c + yy * s + _ruido_baixo(semente) * aspereza + _ruido_baixo(semente + 7, 14) * 10
    lo, hi = proj.min(), proj.max()
    lim = lo - 260 + (hi - lo + 520) * p
    mk = np.clip((lim - proj) / 4, 0, 1)
    borda = np.clip((lim + 150 - proj) / 4, 0, 1) - mk
    return mk[..., None], np.clip(borda, 0, 1)[..., None]


def mancha_tinta(p, cx, cy, semente=3):
    """Tinta que se espalha a partir de um ponto, com borda orgânica (transição 'ink bleed')."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    d = d * (1 + 0.28 * _ruido_baixo(semente, 120)) + _ruido_baixo(semente + 3, 20) * 18
    rmax = np.hypot(max(cx, W - cx), max(cy, H - cy)) * 1.5
    return np.clip((p * rmax - d) / 3, 0, 1)[..., None]


@lru_cache(None)
def recorte(nome, larg=None, alt=None, chave_branco=False, borda=20):
    """Peça como recorte de papel branco, com sombra. Bom para colagem stop-motion."""
    a = carregar(nome, larg, alt, chave_branco)
    pad = borda * 3
    a = np.pad(a, ((pad, pad), (pad, pad), (0, 0)))
    el = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))
    base = cv2.dilate((a[..., 3] > 0.2).astype(np.float32), el(borda * 2 + 1))
    base = cv2.GaussianBlur(cv2.morphologyEx(base, cv2.MORPH_CLOSE, el(borda * 4 + 1)), (0, 0), 1.0)
    sombra = cv2.GaussianBlur(np.roll(np.roll(base, 14, 0), 10, 1), (0, 0), 6) * 0.35
    alfa = np.maximum(base, sombra)
    arte = a[..., :3] * a[..., 3:] + (1 - a[..., 3:])  # arte sobre papel branco
    rgb = arte * (base / np.maximum(alfa, 1e-6))[..., None]
    return np.dstack([rgb, alfa]).astype(np.float32)


def meio_tom(valor, celula=26, escala=1.0, ang=15):
    """Retícula (halftone): 'valor' HxW (0..1) vira bolinhas cujo raio segue o valor."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    s, c = np.sin(np.radians(ang)), np.cos(np.radians(ang))
    u, v = xx * c + yy * s, -xx * s + yy * c
    fu, fv = (u % celula) - celula / 2, (v % celula) - celula / 2
    raio = np.sqrt(np.clip(valor, 0, 1)) * celula * 0.62 * escala
    return np.clip(raio - np.sqrt(fu ** 2 + fv ** 2) + 0.5, 0, 1)


def riso(img, t, desloc=6, papel=(0.985, 0.975, 0.955)):
    """Filtro de impressão risográfica: separa tinta vermelha e preta, desalinha a vermelha e imprime no papel."""
    r, g, b = img[..., 0], img[..., 1], img[..., 2]
    aK = np.clip(1 - np.maximum(r, np.maximum(g, b)) * 1.05, 0, 1)
    aR = np.clip((r - np.maximum(g, b)) * 1.15, 0, 1)
    rng = np.random.default_rng(int(pisar(t) * 12))
    dx, dy = rng.integers(-desloc, desloc + 1, 2)
    aR = np.roll(np.roll(aR, int(dy), 0), int(dx), 1)
    tex = 0.86 + 0.14 * cv2.resize(rng.random((H // 4, W // 4)).astype(np.float32), (W, H))
    aR, aK = aR * tex, aK * (0.94 + 0.06 * tex)
    tinta_r = np.array([0.95, 0.10, 0.12], np.float32)
    papel = np.array(papel, np.float32)
    out = papel * (1 - aR[..., None] * (1 - tinta_r)) * (1 - aK[..., None] * (1 - 0.06))
    return out


# ---------------------------------------------------------------- camada de texto (sempre por cima)
@lru_cache(None)
def etiqueta_rgba(txt, tam=120, cor=CREME, fundo_cor=PRETO, fonte="Anton-Regular.ttf", pad=(34, 18), rot_sem=0):
    """Texto dentro de uma etiqueta sólida (sempre legível, sobre qualquer fundo)."""
    f = _fonte(fonte, tam)
    x0, y0, x1, y1 = f.getbbox(txt)
    w, h = int(x1 - x0 + pad[0] * 2), int(y1 - y0 + pad[1] * 2)
    im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((26, 30, 26 + w, 30 + h), 14, fill=(0, 0, 0, 90))  # sombra
    d.rounded_rectangle((14, 14, 14 + w, 14 + h), 14, fill=fundo_cor + (255,))
    d.text((14 + pad[0] - x0, 14 + pad[1] - y0), txt, font=f, fill=cor)
    return np.asarray(im).astype(np.float32) / 255


class Textos:
    """Lista de textos do vídeo. É desenhada no fim de cada quadro, depois de cenas, transições e efeitos."""
    def __init__(self):
        self.itens = []

    def add(self, txt, t0, t1, x, y, tam=120, cor=CREME, fundo_cor=PRETO, rot=-3):
        self.itens.append(dict(txt=txt, t0=t0, t1=t1, x=x, y=y, tam=tam, cor=cor, fundo=fundo_cor, rot=rot))

    def desenhar(self, img, t):
        for it in self.itens:
            if not (it["t0"] <= t < it["t1"]):
                continue
            ent = overshoot((t - it["t0"]) / 0.25)
            sai = 1 - suave((t - (it["t1"] - 0.15)) / 0.15)
            j = np.random.default_rng(int(pisar(t) * 12) + len(it["txt"])).uniform(-2, 2, 3)
            rgba = etiqueta_rgba(it["txt"], it["tam"], it["cor"], it["fundo"])
            colar(img, rgba, it["x"] + j[0], it["y"] + j[1], max(0.0, ent * sai), it["rot"] + j[2] * 0.5)
        return img
