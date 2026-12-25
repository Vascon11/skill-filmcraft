---
name: filmcraft
description: Editar vídeo (principalmente gameplay) no FilmCraft (Linux ou Windows), com o projeto .fcproj aberto na janela e um estilo de edição à escolha (caótico, resenha, cinema, narrador, competitivo, tutorial, shorts). Usar quando citarem o FilmCraft ou um arquivo .fcproj, ou pedirem para editar ou montar um vídeo ou gameplay com cortes, legendas, memes ou efeitos. Não usar para tarefas de um comando só, como converter, comprimir ou aparar um arquivo, nem quando pedirem outro editor.
---

# Editar vídeo no FilmCraft (Linux ou Windows)

## Regra principal
O resultado é o **projeto aberto na janela**, com cada plano como clipe e cada coisa na sua faixa, para a pessoa mexer junto.
- Não gere o vídeo final por fora com ffmpeg/Python. Scripts servem para **preparar material** (transcrição, efeito sonoro, limpeza de áudio) e para gerar a lista de comandos.
- Exporte só quando pedirem. Para conferir, salve, use `render --seconds` e **olhe a imagem**.
- Nunca altere a gravação original. Antes de editar um projeto que já existe: `cp p.fcproj p_AAAA-MM-DD_HHMM.fcproj`.
- Depois de cada bloco: salve, diga o que mudou e espere a pessoa olhar.

## Passo a passo
1. **Pergunte o estilo**, se a pessoa não disse. Sem resposta ou com "tanto faz", use `resenha`. Leia só o arquivo escolhido em `estilos/`. Estilos criados pela pessoa ficam em `~/.config/skill-filmcraft/estilos/`; olhe lá também:

| Estilo | Para quê |
|---|---|
| `resenha` | Jogar com amigos; as falas mandam. **Padrão** |
| `caotico` | Memes, zoom, efeitos e falas gigantes, inclusive em vídeo longo |
| `cinema` | Jogo bonito ou com história; planos longos, pouco texto |
| `narrador` | Contar uma história com começo, meio e fim |
| `competitivo` | Melhores jogadas, replay e câmera lenta |
| `tutorial` | Ensinar algo, calmo e claro |
| `shorts` | Vertical, até 60 s |

   Dá para misturar ("resenha com um pouco de caótico"): use a base do primeiro e só os enfeites do segundo.
   Se o estilo e o `licoes.md` discordarem (duração dos trechos, abertura, texto), **vale o estilo**.
2. **Analise a gravação** (`licoes.md`, parte 1): faixas de áudio, transcrição, momentos bons **pela fala e pela imagem**.
   Se existir `~/.config/skill-filmcraft/biblioteca.txt`, a pessoa tem memes e efeitos próprios: leia `biblioteca.md` e proponha onde usar. Leia também quando ela quiser guardar ou descrever memes e sons.
3. **Monte um primeiro corte** e mostre. Para estilo novo, faça antes um **teste de 2 minutos**.
4. **Refine** com o que a pessoa disser. Anote as preferências dela em `~/.config/skill-filmcraft/preferencias.md` e leia esse arquivo no começo de cada vídeo, se existir.
5. **Confira** (lista no fim de `licoes.md`) e exporte quando pedirem. Sempre com as duas opções da placa ("Exportar rápido", em `receitas.md`): fica várias vezes mais rápido.

Comandos prontos e testados: `receitas.md`. Leia antes de montar.

Sons, figuras e memes prontos: `midia/LISTA.md`. Olhe lá, e em `~/.config/skill-filmcraft/midia/` (os da pessoa), antes de criar ou procurar outros.

## Falar com o FilmCraft
Use sempre `scripts/fc.py`. Ele guarda a porta e o token da sessão, então cada comando funciona sozinho: variáveis e funções do terminal **não** passam de um comando para o outro.

Nesta skill, `fc` é abreviação de `python3 "${CLAUDE_SKILL_DIR}/scripts/fc.py"`. Escreva o comando inteiro ao rodar. No Windows, troque `python3` por `py -3` em todos os arquivos desta skill: lá o `python3` costuma ser só um atalho para a loja.
```bash
fc abrir "$P"                     # abre a janela com o projeto
fc janela inspect sequence        # leia antes de CADA bloco: a pessoa pode ter mexido
fc janela run /caminho/edicao.jsonl
fc janela exec file.save
```
Quando a pessoa estiver mexendo, espere o "pode". Se já houver outra janela do FilmCraft, não mexa nela: use outra porta (`fc abrir "$P" --porta 47801`). Não mostre o token.

## Sem janela (SSH, pessoa ausente)
```bash
fc arquivo "$P" --save run edicao.jsonl
```
Sem `--save` a alteração se perde. Se o projeto estiver aberto numa janela que não foi aberta pelo `fc abrir`, avise: salvar pela janela apaga o que foi feito por aqui.

## Limites
- **Linux:** o Flatpak enxerga a home, `/mnt` e `/media`, mas **não `/tmp`**. Use caminhos absolutos.
- **Windows:** dentro de JSON, escreva os caminhos com barra normal (`C:/Users/ana/Videos/partida.mp4`). Se a pessoa usa a versão portátil, a pasta do programa vai em `~/.config/skill-filmcraft/programa.txt`.
- **Windows:** o Bash do Claude Code entende `/tmp` e `/c/...`, mas o FilmCraft não. Passe `C:/...` para ele.
- Não adivinhe parâmetros: `fc solto commands` lista tudo e `fc solto describe <id>` explica um comando.
- Memes, músicas e áudios famosos podem ter direitos autorais. Prefira material próprio ou de uso livre, guarde o link de origem e avise a pessoa.
- Não publique nem envie o vídeo a lugar nenhum sem a pessoa pedir.
