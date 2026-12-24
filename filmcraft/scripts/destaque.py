#!/usr/bin/env python3
"""Gera comandos do FilmCraft (.jsonl) para zoom e para abaixar o volume.

  destaque.py zoom CLIPE INICIO FIM [--base 100] [--escala 150]
  destaque.py lento CLIPE INICIO FIM [--base 100] [--escala 108]
  destaque.py abaixar CLIPE INICIO FIM [INICIO FIM ...] [--base 0] [--db -11] [--juntar 1]

`zoom` entra seco e volta. `lento` cresce de INICIO a FIM e fica lá.
INICIO e FIM em segundos da linha do tempo. CLIPE vem do `inspect sequence`.
Em `abaixar`, passe TODAS as falas do clipe de uma vez: as que estão a menos de
--juntar segundos viram uma só, para o volume não subir no meio da conversa.
Ele refaz o volume do clipe do zero: se o clipe já tinha outro volume, passe-o em --base.

Com --saida edicao.jsonl, acrescenta as linhas no fim do arquivo em vez de mostrá-las.
Prefira isso ao `>>`: o do PowerShell grava de um jeito que o FilmCraft não lê.
"""
import argparse
import json
import sys

TICKS = 254016000000
ENTRADA, SAIDA = 0.2, 0.35


def quadros(clipe, efeito, parametro, pontos):
    return [{"id": "effects.setParam", "params": {
        "clip": clipe, "effect": efeito, "param": parametro,
        "value": valor, "time": round(t * TICKS), "keyframe": True}} for t, valor in pontos]


def entregar(comandos, saida):
    texto = "".join(json.dumps(c) + "\n" for c in comandos)
    if saida:
        with open(saida, "a", encoding="utf-8", newline="\n") as f:
            f.write(texto)
    else:
        print(texto, end="")


def juntar_falas(falas, distancia):
    juntas = []
    for inicio, fim in sorted(falas):
        if juntas and inicio - juntas[-1][1] < distancia:
            juntas[-1][1] = max(juntas[-1][1], fim)
        else:
            juntas.append([inicio, fim])
    return juntas


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="modo", required=True)
    for nome, escala in (("zoom", 150), ("lento", 108)):
        z = sub.add_parser(nome)
        z.add_argument("clipe", type=int)
        z.add_argument("inicio", type=float)
        z.add_argument("fim", type=float)
        z.add_argument("--base", type=float, default=100)
        z.add_argument("--escala", type=float, default=escala)
    b = sub.add_parser("abaixar")
    b.add_argument("clipe", type=int)
    b.add_argument("tempos", type=float, nargs="+", metavar="INICIO FIM")
    b.add_argument("--base", type=float, default=0)
    b.add_argument("--db", type=float, default=-11)
    b.add_argument("--juntar", type=float, default=1)
    for s in sub.choices.values():
        s.add_argument("--saida", metavar="ARQUIVO")
    a = p.parse_args()
    if a.modo != "abaixar":
        if a.inicio < 0 or a.fim - a.inicio < 0.5:
            p.error("INICIO não pode ser negativo e o trecho precisa ter pelo menos 0,5 s")
        volta = [(a.inicio + 0.15, a.escala), (a.fim - 0.2, a.escala), (a.fim, a.base)]
        entregar(quadros(a.clipe, "motion", "scale", [
            (a.inicio, a.base), *(volta if a.modo == "zoom" else [(a.fim, a.escala)])]), a.saida)
        return
    falas = list(zip(a.tempos[::2], a.tempos[1::2]))
    if len(a.tempos) % 2 or any(i < 0 or f <= i for i, f in falas):
        p.error("passe pares INICIO FIM, com INICIO a partir de 0 e FIM maior que INICIO")
    # Apaga os pontos de uma vez anterior, para não misturar com os novos.
    # Desligar a animação é o que limpa tudo (o resetParam só cria mais um ponto). O primeiro
    # comando garante que ela esteja ligada, senão o segundo ligaria em vez de desligar.
    comandos = [*quadros(a.clipe, "volume", "level", [(0, a.base)]),
                {"id": "effects.toggleAnimation", "params": {"clip": a.clipe, "effect": "volume", "param": "level"}}]
    # Mais perto que isso, a subida de uma fala cruzaria a descida da próxima.
    for inicio, fim in juntar_falas(falas, max(a.juntar, ENTRADA + SAIDA + 0.05)):
        antes = [(inicio - ENTRADA, a.base)] if inicio >= ENTRADA else []
        comandos += quadros(a.clipe, "volume", "level", [*antes, (inicio, a.db), (fim, a.db), (fim + SAIDA, a.base)])
    entregar(comandos, a.saida)


if __name__ == "__main__":
    main()
