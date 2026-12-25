# Receitas testadas (FilmCraft 0.21.1)

`fc` é o `scripts/fc.py` e `PASTA_DA_SKILL` é a pasta onde está o `SKILL.md`, que mostra o caminho completo. Mantenha as aspas: o caminho pode ter espaço. Um comando por linha num arquivo `.jsonl`; troque os IDs pelos que os comandos devolvem ou pelos do `inspect sequence`.
**Tempo em ticks: 1 segundo = 254016000000.** Nas receitas abaixo, `time` é o tempo na linha do tempo.

## Criar o projeto (antes de abrir a janela)
```bash
fc solto probe video.mp4
fc solto exec file.newSequence name=Corte width=1920 height=1080 fps=60 video=5 audio=4 --save-as "$P"
```

## Com a janela aberta (o normal)
Tudo passa pela janela. **Não** use `fc arquivo ... --save` no mesmo projeto: uma edição apagaria a outra.
```bash
fc abrir "$P"
fc janela exec file.import '{"paths":["/abs/video.mp4","/abs/pop.wav","/abs/meme.png"]}'
fc janela run /abs/edicao.jsonl
fc janela exec file.save
fc arquivo "$P" render --seconds 3 --out quadro.png      # só lê; salve antes, senão mostra a versão antiga
fc janela export /abs/final.mp4 --settings '{"hardwareEncoding":"auto","burnCaptions":true}' --gpu-rendering auto
```
`render` não funciona pela janela, por isso lê o arquivo salvo.

## Sem janela
```bash
fc arquivo "$P" --save exec file.import '{"paths":["/abs/video.mp4"]}'
fc arquivo "$P" --save run edicao.jsonl
fc arquivo "$P" render --seconds 3 --out quadro.png
fc arquivo "$P" export /abs/final.mp4 --settings '{"hardwareEncoding":"auto","burnCaptions":true}' --gpu-rendering auto
```
`fc solto export --list-presets` mostra os formatos.

## Exportar rápido (placa de vídeo)
Na linha de comando, a placa vem **desligada**. São duas opções, e o ganho grande só aparece com **as duas juntas**:
- `--settings '{"hardwareEncoding":"auto"}'`: a placa codifica o vídeo.
- `--gpu-rendering auto`: a placa monta os quadros.

Medido em 1080p60 H.264, com legendas, num Ryzen 7 5700X e RTX 3060 (trechos de 10 a 30 s):

| Modo | Quadros por segundo |
|---|---|
| Nenhuma das duas | 24 |
| Só `hardwareEncoding` | 34 |
| **As duas** | **113 a 179** |
| As duas, 2 pedaços ao mesmo tempo | 193 no total |
| ProRes com `--gpu-rendering auto` | 49 |

- Confira na saída: `"encoder": "NVENC"` é a placa NVIDIA; `"software"` é o processador. Com `auto`, ele volta ao processador se a placa não servir.
- A imagem saiu praticamente idêntica (SSIM 0,992) e o som, igual. Mesmo assim, olhe alguns quadros antes de publicar.
- Três pedaços ao mesmo tempo não ganharam nada: o limite passa a ser o codificador da placa.
- Exportar em ProRes para converter depois foi mais lento e ocupa uns 55 MB por segundo de vídeo.
- Só testado em NVIDIA. Lento mesmo com as duas, no Linux? Rode `flatpak update`: depois de atualizar o driver, o Flatpak precisa da extensão NVIDIA da mesma versão.

## Colocar um trecho (o jeito mais seguro de cortar)
```json
{"id":"timeline.place","params":{"item":10,"track":"V1","audioTrack":"A1","seconds":0,"sourceIn":{"seconds":62.5},"duration":{"seconds":4}}}
```

## Imagem ou meme por cima, com efeito sonoro
```json
{"id":"timeline.place","params":{"item":12,"track":"V3","seconds":1,"duration":{"seconds":1.2}}}
{"id":"effects.setParam","params":{"clip":19,"effect":"motion","param":"scale","value":80}}
{"id":"timeline.place","params":{"item":11,"track":"A3","seconds":1}}
{"id":"timeline.setTrack","params":{"track":"A3","name":"Efeitos","volumeDb":-6}}
```
Este é o jeito rápido, para um efeito só. Com vários, siga o `biblioteca.md`, que acerta o tempo e iguala o volume; nele, a faixa fica em 0 dB. Sons e figuras prontos: `midia/LISTA.md`.

## Legenda de todas as falas
O FilmCraft 0.21.1 mostra `transcript.generate`, mas vem **sem** reconhecimento de fala. Transcreva por fora com o Whisper e traga o resultado. Uma pessoa por arquivo de voz, já importado e na linha do tempo:
```bash
ffmpeg -i gravacao.mkv -map 0:a:1 voz-eu.wav        # confira com ffprobe qual faixa é qual
whisper voz-eu.wav --model small --language pt --word_timestamps True --output_format json
python3 "PASTA_DA_SKILL/scripts/transcricao.py" 12 voz-eu.json --pessoa Eu --corrigir uti=ult --saida legenda.jsonl
```
O `12` é o item do arquivo de voz no projeto. `--corrigir` aceita várias trocas, também de mais de uma palavra: `--corrigir uti=ult "counter straique=Counter-Strike"`. Depois de cada `transcript.set`, acrescente ao `.jsonl`:
```json
{"id":"transcript.createCaptions","params":{"maxChars":38,"lines":1,"name":"Eu"}}
{"id":"transcript.delete","params":{"items":[12]}}
```
O `delete` faz a próxima pessoa ganhar uma faixa só dela; as legendas já criadas ficam. Por fim, o visual de cada faixa, com `margin` diferente para uma não cobrir a outra:
```json
{"id":"captions.setStyle","params":{"track":"C1","size":64,"color":"#ffffff","background":false,"outline":6,"outlineColor":"#000000","anchor":"bottom","margin":0.08}}
```
- A faixa **mais nova** é a C1 e empurra as outras. Confira os nomes com `captions.list`.
- Crie as legendas **depois** dos cortes: elas seguem a linha do tempo daquele momento.
- **Ao exportar, a legenda não aparece no vídeo** sem `"burnCaptions":true` no `--settings`. Para um arquivo separado: `captions.export` com `path` terminando em `.srt`.
- Já tem um SRT com os tempos do vídeo editado? Use `captions.import` com `path` e `name`.

## Fala gigante
`track` aqui é o índice da faixa de vídeo **contando do zero** (3 = V4). `newClip` evita que o texto entre num gráfico já existente.
```json
{"id":"graphics.newText","params":{"text":"LADRÃO!","position":[960,600],"size":260,"font":"Comic Relief","fontStyle":"Bold","seconds":1,"track":3,"time":635040000000,"newClip":true}}
{"id":"graphics.set","params":{"clip":22,"props":{"align":"center","fill_color":"#ffe61e","stroke":true,"stroke_color":"#000000","stroke_width":22,"rotation":-4}}}
```
A fonte precisa estar instalada no sistema.

## Zoom rápido e volume que abaixa na fala
`scripts/destaque.py` gera as linhas:
```bash
python3 "PASTA_DA_SKILL/scripts/destaque.py" zoom 14 2.4 3.5 --escala 160 --saida edicao.jsonl       # clipe, início, fim
python3 "PASTA_DA_SKILL/scripts/destaque.py" abaixar 15 1.0 2.0 2.3 3.0 6.5 8.0 --saida edicao.jsonl  # clipe do jogo, início e fim de cada fala
```
`zoom` é seco e volta. Para o zoom suave dos estilos `resenha`, `cinema` e `tutorial`, que cresce e fica:
```bash
python3 "PASTA_DA_SKILL/scripts/destaque.py" lento 14 2.4 8.0 --escala 108 --saida edicao.jsonl
```
Em `abaixar`, passe **todas as falas de uma vez**; cada chamada refaz o volume do clipe do zero e apaga a anterior. Falas a menos de 1 s viram uma só.
O zoom é no centro. Para mirar outro ponto, anime também `motion` / `position` nos mesmos tempos do zoom, com `"keyframe":true`. A posição final, por eixo, é:

`centro da sequência + (centro da gravação - ponto) x escala / 100`

Exemplo: gravação 1920x1080 em sequência 1920x1080, mirando o ponto (1200, 700) com escala 200: `[480, 220]`. Confira o quadro.

**Escala 100 é o tamanho original em pixels**, não "caber na tela". Gravação 2560x1440 numa sequência 1920x1080 precisa de escala 75; passe `--base 75` e aumente a `--escala` na mesma proporção.

## Abaixar o jogo sozinho, pelo som da voz
O FilmCraft escuta a voz e cria os pontos de volume. Precisa de jogo e voz em faixas separadas:
```json
{"id":"essentialSound.setType","params":{"clips":[16],"type":"dialogue"}}
{"id":"essentialSound.setType","params":{"clips":[15],"type":"ambience"}}
{"id":"essentialSound.set","params":{"clips":[15],"values":{"ducking.reduceDb":-11,"ducking.fadeS":0.3}}}
{"id":"essentialSound.generateDucking","params":{"clips":[15]}}
```
`16` é a voz e `15` é o jogo; passe todos os clipes de cada um. Rode depois dos cortes: a resposta traz os trechos encontrados em `regions`.
- Ele troca os pontos de volume que o clipe já tinha.
- Só junta pausas de até 0,25 s. Se o volume ficar subindo e descendo, ou se o microfone tiver ruído, use o `destaque.py abaixar` com os tempos da transcrição.

## Vertical com fundo desfocado (shorts)
A mesma gravação duas vezes: embaixo ampliada e desfocada, em cima inteira. Crie a sequência com `width=1080 height=1920`.
```json
{"id":"timeline.place","params":{"item":10,"track":"V1","seconds":0,"audio":false,"sourceIn":{"seconds":62.5},"duration":{"seconds":4}}}
{"id":"timeline.place","params":{"item":10,"track":"V2","audioTrack":"A1","seconds":0,"sourceIn":{"seconds":62.5},"duration":{"seconds":4}}}
{"id":"effects.apply","params":{"clips":[25],"effect":"gaussian_blur"}}
{"id":"effects.setParam","params":{"clip":25,"effect":"gaussian_blur","param":"blurriness","value":60}}
{"id":"effects.setParam","params":{"clip":25,"effect":"gaussian_blur","param":"repeat_edge","value":true}}
{"id":"effects.setParam","params":{"clip":25,"effect":"motion","param":"scale","value":178}}
{"id":"effects.setParam","params":{"clip":26,"effect":"motion","param":"scale","value":56.25}}
```
`25` é o clipe da V1 e `26` o da V2. As escalas são para gravação 1920x1080; para outros tamanhos, use `1920 / altura x 100` no fundo e `1080 / largura x 100` na frente.

## Câmera lenta (replay)
```json
{"id":"clip.speedDuration","params":{"clips":[17,18],"speed":50,"ripple":true,"maintainPitch":true}}
```
Passe o vídeo **e** o áudio do trecho, senão eles se separam. Gravação em 60 qps aguenta 50%; abaixo disso fica travado.

## Congelar o quadro
```json
{"id":"clip.insertFrameHoldSegment","params":{"clip":14,"time":762048000000,"seconds":1}}
```
Faça **antes** de pôr textos e zoom: ele empurra tudo, parte em dois o texto que estiver no ponto e o quadro congelado sai **sem o zoom**.

## Pegadinhas
- `seconds` muda de sentido: em `timeline.place` é **onde** o clipe entra; em `graphics.newText` é **quanto dura** o texto (o lugar vai em `time`, em ticks).
- `timeline.razor` só aceita `time` em ticks, e com `track` corta só aquela faixa (corte V1 **e** A1).
- `timeline.delete` com `ripple` falha se outra faixa atrapalhar a sincronia. Ponha textos e efeitos por último.
- Deu erro no `run`? Use `inspect` antes de repetir, para não duplicar clipes.
- Muitos clipes: um `.jsonl` só é muito mais rápido que um comando por vez.
