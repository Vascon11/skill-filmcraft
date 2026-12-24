#!/usr/bin/env python3
"""Leva a transcrição do Whisper (.json com o tempo de cada palavra) para o FilmCraft.

  transcricao.py ITEM voz.json [--pessoa Ana] [--corrigir errado=certo ...] [--saida legenda.jsonl]

ITEM é o arquivo de voz importado no projeto (vem do `file.import` ou do `inspect project`).
O resultado é uma linha de .jsonl; com --saida, ela vai para o fim do arquivo. Os tempos são os do arquivo de voz, não os da
linha do tempo: o FilmCraft acha onde cada palavra foi parar depois dos cortes.
"""
import argparse
import json
import sys

TICKS = 254016000000


def palavras(dados, correcoes):
    for trecho in dados.get("segments", []):
        for p in trecho.get("words", []):
            texto = p.get("word", p.get("text", "")).strip()
            if not texto or "start" not in p or "end" not in p:
                continue
            miolo = texto.strip(".,!?;:\"'()")
            if miolo.lower() in correcoes:
                texto = texto.replace(miolo, correcoes[miolo.lower()])
            yield {"text": texto, "start": round(p["start"] * TICKS), "end": round(p["end"] * TICKS), "speaker": 0}


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("item", type=int)
    a.add_argument("arquivo")
    a.add_argument("--pessoa", default="Pessoa 1")
    a.add_argument("--corrigir", nargs="+", default=[], metavar="ERRADO=CERTO")
    a.add_argument("--saida", metavar="ARQUIVO")
    a = a.parse_args()
    correcoes = {}
    for c in a.corrigir:
        errado, igual, certo = c.partition("=")
        if not errado or not igual or not certo:
            sys.exit(f"transcricao.py: use ERRADO=CERTO, não {c!r}")
        correcoes[errado.lower()] = certo
    with open(a.arquivo, encoding="utf-8") as f:
        dados = json.load(f)
    lista = list(palavras(dados, correcoes))
    if not lista:
        sys.exit("transcricao.py: nenhuma palavra com tempo. Rode o Whisper com --word_timestamps True")
    linha = json.dumps({"id": "transcript.set", "params": {"item": a.item, "transcript": {
        "language": dados.get("language", "pt"), "speakers": [{"name": a.pessoa}], "words": lista}}})
    if a.saida:
        with open(a.saida, "a", encoding="utf-8", newline="\n") as f:
            f.write(linha + "\n")
    else:
        print(linha)


if __name__ == "__main__":
    main()
