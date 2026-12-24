#!/usr/bin/env python3
"""Conversa com o FilmCraft. Cada chamada funciona sozinha: a porta e o token ficam guardados.

  fc.py abrir PROJETO [--porta 47800]     abre a janela pronta para receber comandos
  fc.py janela ARGUMENTOS...              comando na janela aberta
  fc.py arquivo PROJETO ARGUMENTOS...     comando no arquivo .fcproj, sem janela
  fc.py solto ARGUMENTOS...               comando que não usa projeto (probe, commands, describe)

Exemplos:
  fc.py janela inspect sequence
  fc.py janela run edicao.jsonl
  fc.py arquivo corte.fcproj --save run edicao.jsonl

No Linux usa o Flatpak. No Windows procura o FilmCraft, nesta ordem: na pasta escrita em
~/.config/skill-filmcraft/programa.txt (versão portátil), no PATH e onde o instalador gravou.
FILMCRAFT_CLI e FILMCRAFT_APP apontam para outros executáveis em qualquer sistema.
"""
import json
import os
import secrets
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path

APP = "ai.storyteller.filmcraft"
ESTADO = Path.home() / ".cache" / "skill-filmcraft"
SESSAO = ESTADO / "sessao.json"
PROGRAMA = Path.home() / ".config" / "skill-filmcraft" / "programa.txt"
WINDOWS = os.name == "nt"


def pastas_do_instalador():
    import winreg
    for raiz in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
        try:
            with winreg.OpenKey(raiz, r"Software\FilmCraft") as chave:
                yield Path(winreg.QueryValueEx(chave, "InstallDir")[0])
        except OSError:
            pass
    for variavel, resto in (("LOCALAPPDATA", "Programs/ArtCraft/FilmCraft"), ("ProgramFiles", "ArtCraft/FilmCraft")):
        if os.environ.get(variavel):
            yield Path(os.environ[variavel]) / resto


def no_windows(nome):
    pastas = []
    if PROGRAMA.is_file():
        # utf-8-sig: o PowerShell 5.1 e o Bloco de Notas podem gravar um BOM no começo.
        pastas.append(Path(PROGRAMA.read_text(encoding="utf-8-sig").strip()))
    achado = shutil.which(nome)
    if achado:
        pastas.append(Path(achado).parent)
    for pasta in [*pastas, *pastas_do_instalador()]:
        if (pasta / f"{nome}.exe").is_file():
            return [str(pasta / f"{nome}.exe")]
    erro(f"não achei o {nome}.exe. Escreva a pasta do FilmCraft em {PROGRAMA}")


def cli():
    if os.environ.get("FILMCRAFT_CLI"):
        return [os.environ["FILMCRAFT_CLI"]]
    if WINDOWS:
        return no_windows("filmcraft-cli")
    return ["flatpak", "run", "--command=filmcraft-cli", APP]


def janela():
    if os.environ.get("FILMCRAFT_APP"):
        return [os.environ["FILMCRAFT_APP"]]
    if WINDOWS:
        return no_windows("filmcraft")
    return ["flatpak", "run", APP]


def erro(texto):
    sys.exit(f"fc.py: {texto}")


def ambiente(sessao):
    # O token vai pelo ambiente: na linha de comando ele apareceria na lista de processos.
    return {**os.environ, "FILMCRAFT_CONTROL_TOKEN": sessao["token"]}


def porta_ocupada(porta):
    with socket.socket() as s:
        s.settimeout(1)
        return s.connect_ex(("127.0.0.1", porta)) == 0


def ponte(sessao, argumentos, **opcoes):
    comando = [*cli(), "--bridge", f"127.0.0.1:{sessao['porta']}", *argumentos]
    return subprocess.run(comando, env=ambiente(sessao), **opcoes)


def na_tela(sessao):
    """O projeto que a janela mostra agora. None se ela não responde, "" se ainda não foi salvo."""
    if not porta_ocupada(sessao["porta"]):
        return None
    r = ponte(sessao, ["inspect", "project"], capture_output=True)
    try:
        return json.loads(r.stdout)["path"] or "" if r.returncode == 0 else None
    except (ValueError, KeyError):
        return None


def ler_sessao():
    try:
        return json.loads(SESSAO.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def guardar_sessao(sessao):
    ESTADO.mkdir(parents=True, exist_ok=True)
    SESSAO.unlink(missing_ok=True)
    # Só o dono lê o arquivo, já na criação.
    with os.fdopen(os.open(SESSAO, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w", encoding="utf-8") as f:
        json.dump(sessao, f)


def abrir(argumentos):
    porta = 47800
    if len(argumentos) == 3 and argumentos[1] == "--porta" and argumentos[2].isdigit():
        porta = int(argumentos[2])
    elif len(argumentos) != 1:
        erro("use: abrir PROJETO [--porta 47800]")
    projeto = Path(argumentos[0]).resolve()
    if not projeto.is_file():
        erro(f"não achei o projeto {projeto}")
    anterior = ler_sessao()
    teste = subprocess.run([*cli(), "--project", str(projeto), "inspect", "project"], capture_output=True)
    if teste.returncode:
        erro(f"o FilmCraft não conseguiu ler o projeto:\n{teste.stderr.decode('utf-8', 'replace').strip()}")
    aberto = na_tela(anterior) if anterior else None
    if aberto is not None:
        erro(f"já há uma janela aberta por aqui, com {aberto or 'um projeto novo'}. Use `janela` ou feche-a antes.")
    if porta_ocupada(porta):
        erro(f"a porta {porta} está em uso. Tente --porta {porta + 1}")
    sessao = {"porta": porta, "token": secrets.token_hex(32), "projeto": str(projeto)}
    guardar_sessao(sessao)
    registro = ESTADO / "janela.log"
    # A janela continua aberta depois que este script termina.
    separado = ({"creationflags": subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP}
                if WINDOWS else {"start_new_session": True})
    with open(registro, "w", encoding="utf-8") as saida:
        processo = subprocess.Popen(
            [*janela(), "--control", str(porta), str(projeto)], env=ambiente(sessao),
            stdin=subprocess.DEVNULL, stdout=saida, stderr=saida, **separado)
    for _ in range(60):
        mostrado = na_tela(sessao)
        if mostrado and Path(mostrado).resolve() == projeto:
            print(f"Janela aberta com {projeto}")
            return 0
        if processo.poll() not in (None, 0):
            break
        time.sleep(1)
    erro(f"a janela não mostrou o projeto. Veja o que aparece nela e o registro em {registro}")


def na_janela(argumentos):
    sessao = ler_sessao()
    if not sessao or not porta_ocupada(sessao["porta"]):
        erro("nenhuma janela aberta por aqui. Use `abrir PROJETO` primeiro.")
    return ponte(sessao, argumentos).returncode


def comandos_pedidos(argumentos):
    """Os pares (comando, parâmetros) de um `exec` ou das linhas de um `run`."""
    if "exec" in argumentos:
        comando, *resto = argumentos[argumentos.index("exec") + 1:] or [""]
        parametros = {}
        for r in resto:
            if r.startswith("{"):
                parametros.update(json.loads(r))
            elif "=" in r and not r.startswith("--"):
                chave, _, valor = r.partition("=")
                parametros[chave] = valor
        yield comando, parametros
    elif "run" in argumentos:
        for nome in argumentos[argumentos.index("run") + 1:]:
            if Path(nome).is_file():
                for linha in Path(nome).read_text(encoding="utf-8-sig").splitlines():
                    if linha.strip() and not linha.lstrip().startswith("#"):
                        dados = json.loads(linha)
                        yield dados.get("id", ""), dados.get("params") or {}


def proteger(argumentos, projeto=None):
    """Para antes de gravar, por fora, no projeto que está aberto na janela."""
    sessao = ler_sessao()
    if not sessao or not porta_ocupada(sessao["porta"]):
        return
    # A pessoa pode ter aberto outro projeto pela própria janela. Sem resposta, vale o do `abrir`.
    aberto = na_tela(sessao)
    aberto = Path(sessao["projeto"] if aberto is None else aberto).resolve() if aberto != "" else None
    aviso = "este projeto está aberto na janela, e gravar por aqui faria uma edição apagar a outra. Use `janela`."
    if projeto and projeto == aberto and ("--save" in argumentos or "exec" in argumentos or "run" in argumentos):
        erro(aviso)
    destinos = [argumentos[i + 1] for i, a in enumerate(argumentos[:-1]) if a == "--save-as"]
    try:
        destinos += [p["path"] for c, p in comandos_pedidos(argumentos) if c.startswith("file.save") and p.get("path")]
    except (ValueError, AttributeError):
        pass  # Comando mal escrito: o próprio FilmCraft explica o erro.
    if any(Path(d).resolve() == aberto for d in destinos):
        erro(aviso)


def no_arquivo(argumentos):
    if len(argumentos) < 2:
        erro("use: arquivo PROJETO ARGUMENTOS...")
    projeto = Path(argumentos[0]).resolve()
    proteger(argumentos[1:], projeto)
    return subprocess.run([*cli(), "--project", str(projeto), *argumentos[1:]]).returncode


def solto(argumentos):
    proteger(argumentos)
    return subprocess.run([*cli(), *argumentos]).returncode


def main():
    # Sem isto, os acentos saem trocados no terminal do Windows.
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    modos = {"abrir": abrir, "janela": na_janela, "arquivo": no_arquivo, "solto": solto}
    if len(sys.argv) < 3 or sys.argv[1] not in modos:
        print(__doc__)
        return 0 if sys.argv[1:] in (["-h"], ["--help"]) else 2
    try:
        return modos[sys.argv[1]](sys.argv[2:])
    except FileNotFoundError as e:
        erro(f"não achei o programa {e.filename or cli()[0]}")


if __name__ == "__main__":
    sys.exit(main())
