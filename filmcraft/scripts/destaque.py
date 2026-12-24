#!/usr/bin/env python3
"""Gera comandos do FilmCraft (.jsonl) para zoom rápido e para abaixar o volume.

  destaque.py zoom CLIPE INICIO FIM [--base 100] [--escala 150]
  destaque.py abaixar CLIPE INICIO FIM [--base 0] [--db -11]

INICIO e FIM em segundos da linha do tempo. CLIPE vem de `fc inspect sequence`.
"""
import argparse
import json

TICKS = 254016000000


def quadros(clipe, efeito, parametro, pontos):
    for t, valor in pontos:
        print(json.dumps({"id": "effects.setParam", "params": {
            "clip": clipe, "effect": efeito, "param": parametro,
            "value": valor, "time": round(t * TICKS), "keyframe": True}}))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="modo", required=True)
    for nome in ("zoom", "abaixar"):
        s = sub.add_parser(nome)
        s.add_argument("clipe", type=int)
        s.add_argument("inicio", type=float)
        s.add_argument("fim", type=float)
        s.add_argument("--base", type=float, default=100 if nome == "zoom" else 0)
        if nome == "zoom":
            s.add_argument("--escala", type=float, default=150)
        else:
            s.add_argument("--db", type=float, default=-11)
    a = p.parse_args()
    if a.inicio < 0 or a.fim - a.inicio < 0.5:
        p.error("INICIO não pode ser negativo e o trecho precisa ter pelo menos 0,5 s")
    if a.modo == "zoom":
        quadros(a.clipe, "motion", "scale", [
            (a.inicio, a.base), (a.inicio + 0.15, a.escala), (a.fim - 0.2, a.escala), (a.fim, a.base)])
    else:
        quadros(a.clipe, "volume", "level", [
            (max(0, a.inicio - 0.2), a.base), (a.inicio, a.db), (a.fim, a.db), (a.fim + 0.35, a.base)])


if __name__ == "__main__":
    main()
