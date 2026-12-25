# skill-filmcraft

Skill para o [Claude Code](https://claude.com/claude-code) editar vídeos, principalmente gameplays, no [FilmCraft](https://getartcraft.com/apps/filmcraft). Funciona no **Linux** e no **Windows**.

O Claude monta o projeto **na janela do FilmCraft**, com tudo em faixas separadas, e você mexe junto. Não é um gerador que cospe um vídeo pronto.

## Instalar no Linux
Precisa do Claude Code, do FilmCraft em **Flatpak**, do `ffmpeg` e do Python 3. Para legendar, também do [Whisper](https://github.com/openai/whisper).
```bash
git clone https://github.com/Vascon11/skill-filmcraft
cd skill-filmcraft
./instalar.sh
```
Abra uma sessão nova do Claude Code. Para remover: `rm -r ~/.claude/skills/filmcraft`.

## Instalar no Windows
Precisa do Claude Code, do [FilmCraft](https://getartcraft.com/apps/filmcraft) (instalado ou portátil), do Git, do `ffmpeg` e do [Python 3](https://www.python.org/downloads/). No PowerShell:
```powershell
git clone https://github.com/Vascon11/skill-filmcraft
cd skill-filmcraft
powershell -ExecutionPolicy Bypass -File .\instalar.ps1
```
Na versão portátil do FilmCraft, diga onde ela está:
```powershell
powershell -ExecutionPolicy Bypass -File .\instalar.ps1 -FilmCraft "C:\caminho\da\pasta"
```
Para remover: `Remove-Item -Recurse ~\.claude\skills\filmcraft`.

## Usar
> Edita a gravação ~/Vídeos/partida.mp4 no estilo caótico. Faz um teste de 2 minutos primeiro.

## Personalidades
| Estilo | Em uma frase | Situação |
|---|---|---|
| **resenha** | Deixa a conversa rolar. O jogo é a desculpa. | Usado em vídeo publicado |
| **caotico** | Se passou 8 segundos e nada aconteceu, eu faço acontecer. | Experimental |
| **cinema** | Deixa a imagem falar. | Experimental |
| **narrador** | Tudo começou com uma péssima ideia. | Experimental |
| **competitivo** | Mostra a jogada. Agora mostra de novo, devagar. | Experimental |
| **tutorial** | Primeiro o resultado, depois o caminho. | Experimental |
| **shorts** | Um lance. Um motivo para ver de novo. | Experimental |

Dá para misturar ou [criar o seu](filmcraft/estilos/COMO-CRIAR.md).

## Memes e sons
A skill já vem com [sons e figuras de uso livre](filmcraft/midia/LISTA.md). Para usar também os seus:

### Sua biblioteca
Você pode ter uma pasta com seus memes e efeitos sonoros e dizer **quando** usar cada um. Peça:
> Cria minha biblioteca de memes em ~/Vídeos/Biblioteca

1. Jogue os arquivos em `imagens/` e `sons/`.
2. Diga "atualiza a biblioteca" e descreva quando usar cada um. Pode ser mais de um momento.
3. Ao editar, o Claude sugere onde cada meme e som entra, e você aprova antes.

A biblioteca fica no seu computador. Cuidado ao compartilhar: memes e áudios podem ter dono.

## O que tem dentro
- [`SKILL.md`](filmcraft/SKILL.md): o jeito de trabalhar
- [`receitas.md`](filmcraft/receitas.md): comandos testados no FilmCraft 0.21.1
- [`licoes.md`](filmcraft/licoes.md): o que aprendemos com vídeos de verdade
- [`biblioteca.md`](filmcraft/biblioteca.md): como escolher e colocar memes e sons, os seus e os prontos
- [`estilos/`](filmcraft/estilos): as personalidades
- [`midia/`](filmcraft/midia/LISTA.md): sons, figuras e memes de uso livre, prontos para usar

## Dica para gravar
Separe jogo, microfone e Discord em **faixas de áudio diferentes** no OBS. É o que mais muda a qualidade da edição.

Projeto pessoal, sem ligação com o FilmCraft nem com a Anthropic.
