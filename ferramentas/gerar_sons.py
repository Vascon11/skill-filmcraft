#!/usr/bin/env python3
"""Cria os efeitos sonoros de filmcraft/midia/sons, só com matemática (nada foi gravado nem baixado).

  uv run --no-project --with numpy python ferramentas/gerar_sons.py
"""
import wave
from pathlib import Path

import numpy as np

R = 48000
SAIDA = Path(__file__).resolve().parent.parent / "filmcraft" / "midia" / "sons"
rng = np.random.default_rng(7)


def t(s): return np.arange(int(R * s)) / R
def onda(f): return np.sin(2 * np.pi * np.cumsum(f) / R)
def cai(x, k): return np.exp(-x * k)
def ruido(s): return rng.uniform(-1, 1, int(R * s))
def bandas(x, baixo, alto):
    f = np.fft.rfft(x)
    h = np.fft.rfftfreq(len(x), 1 / R)
    return np.fft.irfft(f * (1 / (1 + (h / alto) ** 4)) * (1 - 1 / (1 + (h / max(baixo, 1)) ** 4)), len(x))
def nota(f, s, k=6, harm=(1, .4, .2)):
    x = t(s)
    return sum(a * np.sin(2 * np.pi * f * (i + 1) * x) for i, a in enumerate(harm)) * cai(x, k)
def metal(f0, f1, s, vib=0):
    x = t(s)
    f = np.linspace(f0, f1, len(x)) * (1 + vib * np.sin(2 * np.pi * 6 * x))
    fase = 2 * np.pi * np.cumsum(f) / R
    return sum(np.sin(fase * n) / n for n in range(1, 9)) * np.minimum(1, x / .03) * np.minimum(1, (s - x) / .06)
def junta(*partes):
    fim = max(int(i * R) + len(p) for i, p in partes)
    y = np.zeros(fim)
    for i, p in partes: y[int(i * R):int(i * R) + len(p)] += p
    return y
def varre(s, sobe):
    n = 24
    x = ruido(s)
    y = np.zeros(len(x))
    pos = np.linspace(0, 1, len(x))
    for i in range(n):
        c = i / (n - 1)
        faixa = 250 * 2 ** (5 * c)
        y += bandas(x, faixa * .8, faixa * 1.25) * np.exp(-(((pos if sobe else 1 - pos) - c) * 5) ** 2)
    return y * np.sin(np.pi * pos) ** 1.5


def sons():
    x = t(.14); yield "pop", onda(350 + 700 * x / .14) * cai(x, 22)
    x = t(.05); yield "clique", bandas(ruido(.05), 1500, 7000) * cai(x, 130)
    yield "vush", varre(.45, True)
    yield "vush-volta", varre(.45, False)
    x = t(1.6); yield "impacto", onda(38 + 110 * cai(x, 14)) * cai(x, 3) + .5 * bandas(ruido(1.6), 30, 900) * cai(x, 14)
    x = t(.5); yield "soco", onda(60 + 160 * cai(x, 40)) * cai(x, 14) + .9 * bandas(ruido(.5), 300, 4000) * cai(x, 45)
    yield "sino", nota(1318, 1.4, 4, (1, .5, .25, .12))
    yield "acertou", junta((0, nota(784, .5, 7)), (.12, nota(1047, .5, 7)), (.24, nota(1568, .9, 5)))
    yield "errou", junta((0, metal(160, 158, .28)), (.34, metal(120, 116, .6)))
    yield "trombone-triste", junta((0, metal(294, 290, .32)), (.36, metal(277, 273, .32)), (.72, metal(262, 258, .32)), (1.08, metal(247, 205, 1.1, .03)))
    x = t(.7); yield "mola", onda(180 + 420 * x + 90 * np.sin(2 * np.pi * 13 * x)) * cai(x, 4)
    x = t(.9); yield "queda", onda(1500 * np.exp(-x * 2.2)) * np.minimum(1, (.9 - x) / .1)
    yield "censura", np.sin(2 * np.pi * 1000 * t(.6)) * np.minimum(1, np.minimum(t(.6), .6 - t(.6)) / .005)
    x = t(.55); yield "disco-riscado", bandas(ruido(.55), 500, 5000) * np.abs(np.sin(2 * np.pi * (3 + 5 * x) * x)) * cai(x, 2) + .4 * onda(500 + 900 * np.sin(2 * np.pi * 5 * x)) * cai(x, 3)
    x = t(2.0); yield "suspense", (onda(np.full(len(x), 55.)) + .8 * onda(np.full(len(x), 58.3)) + .4 * onda(np.full(len(x), 82.4))) * np.minimum(1, x / .8) * np.minimum(1, (2 - x) / .5)
    x = t(1.8); yield "subida", (.6 * onda(110 * 2 ** (3 * x / 1.8)) + .5 * bandas(ruido(1.8), 800, 9000)) * (x / 1.8) ** 2 * np.minimum(1, (1.8 - x) / .02)
    batidas = np.cumsum(np.linspace(.075, .04, 28))
    caixa = bandas(ruido(.12), 200, 6000) * cai(t(.12), 35) + .5 * onda(np.full(int(R * .12), 190.)) * cai(t(.12), 30)
    prato = bandas(ruido(1.2), 3000, 14000) * cai(t(1.2), 4)
    yield "tambores", junta(*[(b, caixa * (.35 + .65 * i / 27)) for i, b in enumerate(batidas)], (batidas[-1] + .12, caixa * 1.4), (batidas[-1] + .12, prato))
    b = lambda f: onda(f + 80 * cai(t(.18), 30)) * cai(t(.18), 16)
    yield "piada", junta((0, b(180)), (.16, b(140)), (.42, caixa), (.42, prato * .8))
    blocos = np.repeat(rng.uniform(200, 2400, 22), int(R * .018))
    yield "falha", np.sign(onda(blocos)) * np.repeat(rng.integers(0, 2, 22), int(R * .018)) * .6 + .1 * ruido(len(blocos) / R)[:len(blocos)]
    yield "moeda", junta((0, nota(988, .08, 2)), (.08, nota(1319, .6, 6)))
    yield "alerta", junta(*[(i * .32, metal(880, 880, .16)) for i in range(3)])
    yield "digitando", junta(*[(i, bandas(ruido(.03), 1200, 6500) * cai(t(.03), 180) * a) for i, a in zip(np.cumsum(rng.uniform(.06, .13, 12)), rng.uniform(.6, 1, 12))])


def main():
    SAIDA.mkdir(parents=True, exist_ok=True)
    for nome, y in sons():
        y = y - y.mean()
        n = min(len(y), int(R * .004))
        y[-n:] *= np.linspace(1, 0, n)
        y[:48] *= np.linspace(0, 1, 48)
        y = y / np.abs(y).max() * 10 ** (-3 / 20)
        with wave.open(str(SAIDA / f"{nome}.wav"), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(R)
            w.writeframes((y * 32767).astype("<i2").tobytes())
        rms = 20 * np.log10(np.sqrt((y ** 2).mean()))
        print(f"{nome:16s} {len(y) / R:4.2f} s  rms {rms:5.1f} dB")


if __name__ == "__main__":
    main()
