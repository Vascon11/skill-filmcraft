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


PONTUACAO = ".,!?;:\"'()"


def palavras(dados):
    for trecho in dados.get("segments", []):
        for p in trecho.get("words", []):
            texto = p.get("word", p.get("text", "")).strip()
            if texto and "start" in p and "end" in p:
                yield {"text": texto, "start": round(p["start"] * TICKS), "end": round(p["end"] * TICKS), "speaker": 0}


def corrigir(lista, errado, certo):
    """Troca uma ou mais palavras seguidas, mantendo a pontuação das pontas. Devolve quantas trocou."""
    alvo = errado.lower().split()
    trocas = i = 0
    while i <= len(lista) - len(alvo):
        grupo = lista[i:i + len(alvo)]
        if [p["text"].strip(PONTUACAO).lower() for p in grupo] == alvo:
            primeira, ultima = grupo[0]["text"], grupo[-1]["text"]
            antes = primeira[:len(primeira) - len(primeira.lstrip(PONTUACAO))]
            depois = ultima[len(ultima.rstrip(PONTUACAO)):]
            lista[i:i + len(alvo)] = [{**grupo[0], "text": antes + certo + depois, "end": grupo[-1]["end"]}]
            trocas += 1
        i += 1
    return trocas


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("item", type=int)
    a.add_argument("arquivo")
    a.add_argument("--pessoa", default="Pessoa 1")
    a.add_argument("--corrigir", nargs="+", default=[], metavar="ERRADO=CERTO")
    a.add_argument("--saida", metavar="ARQUIVO")
    a = a.parse_args()
    correcoes = [c.split("=", 1) for c in a.corrigir]
    for c in correcoes:
        if len(c) != 2 or not c[0].strip() or not c[1].strip():
            sys.exit(f"transcricao.py: use ERRADO=CERTO, não {'='.join(c)!r}")
    with open(a.arquivo, encoding="utf-8") as f:
        dados = json.load(f)
    lista = list(palavras(dados))
    if not lista:
        sys.exit("transcricao.py: nenhuma palavra com tempo. Rode o Whisper com --word_timestamps True")
    for errado, certo in correcoes:
        if not corrigir(lista, errado, certo):
            print(f"transcricao.py: não achei {errado!r} na transcrição", file=sys.stderr)
    linha = json.dumps({"id": "transcript.set", "params": {"item": a.item, "transcript": {
        "language": dados.get("language", "pt"), "speakers": [{"name": a.pessoa}], "words": lista}}})
    if a.saida:
        with open(a.saida, "a", encoding="utf-8", newline="\n") as f:
            f.write(linha + "\n")
    else:
        print(linha)


if __name__ == "__main__":
    main()
