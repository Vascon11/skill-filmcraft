#!/usr/bin/env python3
"""Desenha as figuras de filmcraft/midia/imagens (PNG transparente). Nada foi copiado de memes existentes.

  uv run --no-project --with pillow python ferramentas/gerar_imagens.py FONTE.ttf

As figuras publicadas usam a fonte Comic Relief Bold (licença OFL).
"""
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SAIDA = Path(__file__).resolve().parent.parent / "filmcraft" / "midia" / "imagens"
E = 3
PRETO, BRANCO, VERMELHO, AMARELO, AZUL, VERDE = "#000000", "#ffffff", "#f0202c", "#ffe61e", "#39b8ff", "#35d04a"


def tela(l, a): im = Image.new("RGBA", (l * E, a * E)); return im, ImageDraw.Draw(im)
def p(*v): return [tuple(c * E for c in q) for q in v]
def salva(im, nome):
    im = im.crop(im.getbbox())
    im = im.resize((round(im.width / E), round(im.height / E)), Image.LANCZOS)
    im.save(SAIDA / f"{nome}.png", optimize=True)
def forma(d, pts, cor, borda=12):
    pts = p(*pts)
    d.line(pts + pts[:2], fill=PRETO, width=borda * 2 * E, joint="curve")
    d.polygon(pts, fill=cor)
def bola(d, x, y, r, cor, borda=0, ry=None):
    ry = ry or r
    if borda: d.ellipse([(x - r - borda) * E, (y - ry - borda) * E, (x + r + borda) * E, (y + ry + borda) * E], fill=PRETO)
    d.ellipse([(x - r) * E, (y - ry) * E, (x + r) * E, (y + ry) * E], fill=cor)
def arco(d, x, y, rx, ry, a, b, larg, cor=PRETO):
    d.arc([(x - rx) * E, (y - ry) * E, (x + rx) * E, (y + ry) * E], a, b, fill=cor, width=larg * E)
def palavra(nome, texto, cor, tam=200, giro=0, moldura=None):
    f = ImageFont.truetype(sys.argv[1], tam * E)
    b = f.getbbox(texto, stroke_width=18 * E); m = 70 * E
    im = Image.new("RGBA", (b[2] - b[0] + 2 * m, b[3] - b[1] + 2 * m)); d = ImageDraw.Draw(im)
    if moldura:
        d.rounded_rectangle([20 * E, 20 * E, im.width - 20 * E, im.height - 20 * E], 40 * E, fill=BRANCO, outline=moldura, width=18 * E)
        d.text((m - b[0], m - b[1]), texto, font=f, fill=cor, stroke_width=4 * E, stroke_fill=cor)
    else:
        d.text((m - b[0], m - b[1] + 8 * E), texto, font=f, fill=PRETO, stroke_width=18 * E, stroke_fill=PRETO)
        d.text((m - b[0], m - b[1]), texto, font=f, fill=cor, stroke_width=18 * E, stroke_fill=PRETO)
        d.text((m - b[0], m - b[1]), texto, font=f, fill=cor, stroke_width=4 * E, stroke_fill=cor)
    salva(im.rotate(giro, expand=True, resample=Image.BICUBIC), nome)
def cara(cor=AMARELO):
    im, d = tela(640, 640); bola(d, 320, 320, 270, cor, 14); return im, d


def main():
    SAIDA.mkdir(parents=True, exist_ok=True)
    im, d = tela(800, 460); forma(d, [(40, 230), (300, 40), (300, 150), (760, 150), (760, 310), (300, 310), (300, 420)], VERMELHO); salva(im, "seta")
    im, d = tela(700, 560)
    d.ellipse([20 * E, 20 * E, 680 * E, 540 * E], outline=PRETO, width=46 * E); d.ellipse([31 * E, 31 * E, 669 * E, 529 * E], outline=VERMELHO, width=24 * E); salva(im, "circulo")
    im, d = tela(560, 560)
    for a, b in (((80, 80), (480, 480)), ((480, 80), (80, 480))):
        d.line(p(a, b), fill=PRETO, width=110 * E)
    for a, b in (((94, 94), (466, 466)), ((466, 94), (94, 466))):
        d.line(p(a, b), fill=VERMELHO, width=76 * E)
    salva(im, "xis")
    im, d = tela(640, 520); forma(d, [(50, 270), (130, 190), (240, 300), (510, 50), (590, 135), (240, 460)], VERDE); salva(im, "certo")
    im, d = tela(900, 900)
    def estrela(r, s, cor): d.polygon(p(*[(450 + math.cos(i * math.pi / 14) * (r if i % 2 else s), 450 + math.sin(i * math.pi / 14) * (r if i % 2 else s)) for i in range(28)]), fill=cor)
    estrela(440, 270, PRETO); estrela(405, 255, VERMELHO); estrela(320, 205, "#ff9a1e"); estrela(225, 140, AMARELO); salva(im, "explosao")
    im, d = tela(900, 640); d.ellipse([30 * E, 30 * E, 870 * E, 480 * E], fill=PRETO); d.polygon(p((210, 420), (140, 620), (400, 455)), fill=PRETO)
    d.ellipse([44 * E, 44 * E, 856 * E, 466 * E], fill=BRANCO); d.polygon(p((232, 415), (168, 588), (378, 445)), fill=BRANCO); salva(im, "balao-vazio")
    # carinhas
    im, d = cara()
    for x in (225, 415): bola(d, x, 250, 42, BRANCO, 8, 62); bola(d, x, 270, 20, PRETO)
    d.chord([170 * E, 250 * E, 470 * E, 520 * E], 0, 180, fill=PRETO); d.chord([195 * E, 385 * E, 445 * E, 545 * E], 190, 350, fill=VERMELHO)
    d.rectangle([188 * E, 385 * E, 452 * E, 412 * E], fill=BRANCO)
    for x, s in ((128, -1), (512, 1)): d.polygon(p((x, 290), (x + 38 * s, 390), (x - 14 * s, 400)), fill=AZUL); bola(d, x + 12 * s, 395, 28, AZUL)
    salva(im, "carinha-rindo")
    im, d = cara()
    for x in (215, 425): bola(d, x, 240, 72, BRANCO, 10); bola(d, x, 240, 16, PRETO)
    bola(d, 320, 440, 58, PRETO, 0, 82); salva(im, "carinha-chocada")
    im, d = cara(VERMELHO)
    for x, s in ((220, 1), (420, -1)): bola(d, x, 285, 44, BRANCO, 8); bola(d, x + 8 * s, 292, 18, PRETO); d.line(p((x - 75 * s, 180), (x + 60 * s, 245)), fill=PRETO, width=30 * E)
    d.rounded_rectangle([190 * E, 390 * E, 450 * E, 490 * E], 22 * E, fill=BRANCO, outline=PRETO, width=12 * E)
    for x in (255, 320, 385): d.line(p((x, 396), (x, 484)), fill=PRETO, width=9 * E)
    d.line(p((196, 440), (444, 440)), fill=PRETO, width=9 * E); salva(im, "carinha-brava")
    im, d = cara()
    for x in (215, 425): bola(d, x, 270, 58, BRANCO, 9, 50); bola(d, x + 24, 272, 20, PRETO); d.pieslice([(x - 70) * E, 208 * E, (x + 70) * E, 330 * E], 180, 360, fill=AMARELO); d.line(p((x - 66, 268), (x + 66, 268)), fill=PRETO, width=11 * E)
    d.line(p((215, 445), (430, 430)), fill=PRETO, width=18 * E); salva(im, "carinha-desconfiada")
    im, d = cara("#9fd3ff")
    for x, s in ((215, 1), (425, -1)): bola(d, x, 270, 40, PRETO); bola(d, x + 12, 256, 13, BRANCO); d.line(p((x - 60 * s, 205), (x + 45 * s, 165)), fill=PRETO, width=20 * E)
    arco(d, 320, 500, 105, 75, 200, 340, 18)
    d.polygon(p((195, 320), (165, 410), (228, 410)), fill=AZUL); bola(d, 196, 412, 32, AZUL); salva(im, "carinha-chorando")
    im, d = cara(); d.polygon(p((95, 215), (545, 215), (525, 330), (365, 330), (330, 255), (310, 255), (275, 330), (115, 330)), fill=PRETO)
    for x in (165, 400): d.polygon(p((x, 235), (x + 40, 235), (x + 10, 300), (x - 20, 300)), fill="#5a5a5a")
    arco(d, 330, 400, 110, 70, 10, 150, 18); salva(im, "carinha-oculos")
    im, d = tela(620, 680)
    d.rounded_rectangle([186 * E, 400 * E, 434 * E, 610 * E], 40 * E, fill=PRETO); bola(d, 310, 290, 240, BRANCO, 16, 220); d.rounded_rectangle([202 * E, 400 * E, 418 * E, 594 * E], 28 * E, fill=BRANCO)
    for x in (215, 405): bola(d, x, 300, 66, PRETO)
    d.polygon(p((310, 370), (280, 430), (340, 430)), fill=PRETO)
    for x in (256, 310, 364): d.line(p((x, 500), (x, 594)), fill=PRETO, width=13 * E)
    salva(im, "caveira")
    for a in (("ladrao", "LADRÃO!", AMARELO, 220, 5), ("morreu", "MORREU", VERMELHO, 220, 4, VERMELHO), ("confia", "CONFIA", VERDE, 220, -4), ("calma", "CALMA...", BRANCO, 200, 0), ("socorro", "SOCORRO!", VERMELHO, 210, -5), ("ulti", "ULTI!", AZUL, 260, 6), ("de-novo", "DE NOVO?!", AMARELO, 200, 3), ("fonte-confia", "Fonte: confia", BRANCO, 130, 0), ("interrogacoes", "???", AMARELO, 300, 0), ("exclamacoes", "!!!", VERMELHO, 300, 0), ("f", "F", BRANCO, 340, 0), ("aprovado", "APROVADO", VERDE, 190, -6, VERDE)):
        palavra("texto-" + a[0], *a[1:])


if __name__ == "__main__":
    main()
