#!/usr/bin/env python3
"""Biblioteca de memes e efeitos sonoros da pessoa, com um catálogo que diz quando usar cada um.

  biblioteca.py criar [PASTA]     cria imagens/, sons/ e catalogo.md, e guarda onde a biblioteca está
                                  (sem PASTA: ~/.config/skill-filmcraft/midia)
  biblioteca.py atualizar         põe no catálogo uma ficha em branco para cada arquivo novo
  biblioteca.py conferir          mostra as medidas de cada arquivo e o que falta no catálogo
  biblioteca.py medir ARQUIVO...  mostra só as medidas, de qualquer arquivo (serve para o midia/ da skill)

Nenhuma ficha é apagada nem mudada: `atualizar` só acrescenta as novas no fim do catálogo.
"""
import array
import json
import math
import re
import subprocess
import sys
from pathlib import Path

CONFIG = Path.home() / ".config" / "skill-filmcraft"
ONDE = CONFIG / "biblioteca.txt"
PADRAO = CONFIG / "midia"
TIPOS = {
    "imagens": {".png", ".jpg", ".jpeg", ".webp", ".gif", ".mp4", ".mov", ".webm"},
    "sons": {".mp3", ".wav", ".ogg", ".opus", ".m4a", ".flac"},
}
INICIO = """# Catálogo da biblioteca

Uma ficha por arquivo. O mais importante é **Usar quando**: escreva quantos momentos quiser, um por linha.
Ficha com "Usar quando" vazio não é usada.

Exemplo de ficha preenchida (os arquivos do exemplo não existem):

> **gato-julgando.png**
> - O que é: gato encarando a câmera, sério
> - Usar quando:
>   - alguém fala uma besteira
>   - alguém põe a culpa no jogo
> - Não usar: momento tenso ou triste
> - Combina com: grilo.mp3
"""
FICHA = """
## {nome}
- O que é:
- Usar quando:
  -
- Não usar:
- Combina com:
"""


def erro(texto):
    sys.exit(f"biblioteca.py: {texto}")


def pasta():
    p = Path(ONDE.read_text(encoding="utf-8-sig").strip()) if ONDE.is_file() else PADRAO
    if not p.is_dir():
        erro(f"não achei a pasta {p}. Mudou de lugar? Use: criar PASTA" if ONDE.is_file()
             else "ainda não há biblioteca. Use: criar [PASTA]")
    if not (p / "catalogo.md").is_file():
        erro(f"há uma pasta em {p}, mas sem catálogo. Use: criar \"{p}\" (os arquivos dela ficam como estão)")
    return p


def arquivos(base):
    for tipo, extensoes in TIPOS.items():
        for a in sorted((base / tipo).rglob("*")):
            if a.is_file() and a.suffix.lower() in extensoes:
                yield tipo, a, a.relative_to(base / tipo).as_posix()


def ler_catalogo(base):
    bruto = (base / "catalogo.md").read_bytes()
    if bruto.startswith((b"\xff\xfe", b"\xfe\xff")):
        texto = bruto.decode("utf-16")
    else:
        try:
            texto = bruto.decode("utf-8-sig")
        except UnicodeDecodeError:
            texto = bruto.decode("cp1252", "replace")  # "ANSI" do Bloco de Notas
    return texto.replace("\r\n", "\n")


def fora_do_lugar(base):
    """Memes e sons que não estão em imagens/ nem em sons/, ou estão na pasta trocada."""
    todas = set().union(*TIPOS.values())
    certos = {a for _, a, _ in arquivos(base)}
    return [a for a in sorted(base.rglob("*")) if a.suffix.lower() in todas and a.is_file() and a not in certos]


def fichas(base):
    texto = ler_catalogo(base)
    partes = re.split(r"^## +(.+?) *$", texto, flags=re.M)
    return dict(zip((n.strip("`") for n in partes[1::2]), partes[2::2]))


def tem_uso(ficha):
    # Aceita maiúsculas ou minúsculas, negrito e -, * ou + como marcador.
    ficha = ficha.replace("**", "")
    achado = re.search(r"^[-*+] *usar quando *:(.*?)(?=^[-*+] |^#|\Z)", ficha, flags=re.M | re.S | re.I)
    return bool(achado and achado.group(1).strip(" \t\r\n-*+"))


def medir_som(arquivo):
    # Taxa cheia e canais separados: reduzir a taxa apaga os agudos, e somar os canais pode anular o som.
    taxa = 48000
    canais = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=channels",
                                 "-of", "csv=p=0", str(arquivo)], capture_output=True, check=True, text=True).stdout)
    bruto = subprocess.run(["ffmpeg", "-v", "error", "-i", str(arquivo), "-map", "0:a:0", "-ar", str(taxa), "-f", "s16le", "-"],
                           capture_output=True, check=True).stdout
    amostras = array.array("h", bruto[:len(bruto) // 2 * 2])
    pico = max((abs(v) for v in amostras), default=0)
    if not pico:
        return "sem som"
    batida = next(i for i, v in enumerate(amostras) if abs(v) >= pico / 2) / canais / taxa
    return f"{len(amostras) / canais / taxa:.2f} s, batida em {batida:.2f} s, pico {20 * math.log10(pico / 32768):.0f} dB"


def medir_imagem(arquivo):
    saida = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                            "stream=width,height:format=duration", "-of", "json", str(arquivo)],
                           capture_output=True, check=True, text=True).stdout
    dados = json.loads(saida)
    video = dados["streams"][0]
    duracao = float(dados.get("format", {}).get("duration") or 0)
    # Imagem parada também vem com uma duração minúscula.
    return f"{video['width']}x{video['height']}" + (f", {duracao:.2f} s" if duracao > 0.1 else "")


def medida(arquivo):
    try:
        return medir_som(arquivo) if arquivo.suffix.lower() in TIPOS["sons"] else medir_imagem(arquivo)
    except FileNotFoundError:
        erro("não achei o ffmpeg")
    except (subprocess.CalledProcessError, KeyError, IndexError, ValueError):
        return "não consegui ler o arquivo"


def medir(nomes):
    for nome in nomes:
        arquivo = Path(nome)
        print(f"  {arquivo.name}  ({medida(arquivo) if arquivo.is_file() else 'não existe'})")


def criar(destino):
    base = Path(destino).expanduser().resolve()
    for tipo in TIPOS:
        (base / tipo).mkdir(parents=True, exist_ok=True)
    catalogo = base / "catalogo.md"
    if not catalogo.exists():
        catalogo.write_text(INICIO, encoding="utf-8")
    ONDE.parent.mkdir(parents=True, exist_ok=True)
    ONDE.write_text(str(base), encoding="utf-8")
    print(f"Biblioteca em {base}")


def atualizar():
    base = pasta()
    existentes = fichas(base)
    novos = [nome for _, _, nome in arquivos(base) if nome not in existentes]
    if novos:
        # Regrava inteiro em UTF-8, para não misturar duas codificações no mesmo arquivo.
        texto = ler_catalogo(base).rstrip("\n") + "\n" + "".join(FICHA.format(nome=n) for n in novos)
        novo = base / "catalogo.novo"
        novo.write_text(texto, encoding="utf-8")
        novo.replace(base / "catalogo.md")
    print(f"{len(novos)} ficha(s) nova(s)" + "".join(f"\n  {n}" for n in novos))


def conferir():
    base = pasta()
    catalogo = fichas(base)
    print(f"Biblioteca em {base}")
    vistos = set()
    for tipo, arquivo, nome in arquivos(base):
        if nome in vistos:
            print(f"  ATENÇÃO  {nome}: há uma imagem e um som com o mesmo nome; renomeie um")
        vistos.add(nome)
        situacao = "ok" if tem_uso(catalogo.get(nome, "")) else "SEM FICHA" if nome not in catalogo else "FALTA O USO"
        print(f"  {situacao:<11}  {tipo}/{nome}  ({medida(arquivo)})")
    for arquivo in fora_do_lugar(base):
        print(f"  FORA DO LUGAR  {arquivo.relative_to(base).as_posix()}: mova para imagens/ ou sons/")
    for nome in catalogo.keys() - vistos:
        print(f"  SEM ARQUIVO  {nome}")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    argumentos = sys.argv[1:]
    if argumentos[:1] == ["criar"] and len(argumentos) <= 2:
        criar(argumentos[1] if len(argumentos) == 2 else PADRAO)
    elif argumentos == ["atualizar"]:
        atualizar()
    elif argumentos == ["conferir"]:
        conferir()
    elif argumentos[:1] == ["medir"] and len(argumentos) > 1:
        medir(argumentos[1:])
    else:
        print(__doc__)
        return 0 if argumentos in (["-h"], ["--help"]) else 2


if __name__ == "__main__":
    sys.exit(main())
