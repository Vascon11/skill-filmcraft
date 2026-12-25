# Memes, figuras e efeitos sonoros

São duas fontes:
- **Biblioteca da pessoa:** o que ela escolheu, com um `catalogo.md` dizendo **quando usar** cada um. Fica no computador dela, fora da skill.
- **Prontos da skill:** `midia/LISTA.md`, de uso livre, com o momento de cada um. Servem mesmo sem biblioteca.
```bash
python3 "PASTA_DA_SKILL/scripts/biblioteca.py" conferir     # onde está, medidas e o que falta no catálogo
python3 "PASTA_DA_SKILL/scripts/biblioteca.py" atualizar    # ficha em branco para cada arquivo novo
python3 "PASTA_DA_SKILL/scripts/biblioteca.py" criar "PASTA"  # só se ainda não houver uma e a pessoa quiser
python3 "PASTA_DA_SKILL/scripts/biblioteca.py" medir "PASTA_DA_SKILL/midia/sons/tambores.wav"   # um pronto
```

## Preencher o catálogo com a pessoa
- **Imagem:** olhe o arquivo e proponha "O que é". **Som:** você não ouve; pergunte. Não deduza pelo nome do arquivo.
- "Usar quando" é da pessoa. Um arquivo pode servir para vários momentos, um por linha. Sugira, mas só grave o que ela confirmar.
- Não mude nem apague fichas prontas sem ela pedir.

## Escolher
1. Se houver biblioteca, rode `conferir` e leia o `catalogo.md` inteiro. Só vale ficha `ok`; avise quais ficaram de fora. Leia também o `midia/LISTA.md`.
2. Com a transcrição e as imagens da gravação, procure momentos que **combinem com um "Usar quando"** da biblioteca ou com um momento da lista. Se os dois servirem, **prefira o da pessoa**. Confira o quadro: a fala sozinha engana.
3. Na dúvida entre dois arquivos, use o que ainda não apareceu no vídeo. Não repita, a não ser que a pessoa queira uma piada recorrente.
4. Nada combina? Não ponha nada. Lance sem graça não melhora com meme.
5. A quantidade é a do estilo escolhido. "Não usar" vale sempre.

**Mostre a lista e espere o ok antes de montar:**

| Tempo | O que acontece | Imagem | Som | Por quê |
|---|---|---|---|---|
| 2:14 | cai sozinho do telhado | `gato-julgando.png` (dela) | `trombone-triste` (pronto) | "erro bobo" |

Se ela cortar uma sugestão da biblioteca, anote o motivo em "Não usar", com o ok dela. Se for um pronto, anote em `~/.config/skill-filmcraft/preferencias.md`; os arquivos da skill não guardam gosto pessoal.

## Colocar
Importe com `file.import` só o que foi aprovado. Faixas: V3 para memes, A3 para efeitos.
```json
{"id":"timeline.place","params":{"item":12,"track":"V3","audio":false,"seconds":134.2,"duration":{"seconds":1.2}}}
{"id":"effects.setParam","params":{"clip":19,"effect":"motion","param":"scale","value":162}}
{"id":"timeline.place","params":{"item":11,"track":"A3","seconds":133.7}}
```
- **Som no tempo certo:** o `conferir` (ou o `medir`, para os prontos) mostra a **batida**, onde o som fica forte. Coloque em `momento - batida`: lance em 134,2 s e batida em 0,5 s dão 133,7 s.
- **Tamanho:** `altura desejada / altura da imagem x 100`. Para 45% de uma tela de 1080, uma imagem de 300 px de altura pede 162. Muito acima de 200 fica borrado.
- **Lugar:** não cubra a legenda, a vida, o placar nem o próprio lance.
- **Não abafe a fala:** ponha o som logo depois dela.
- GIF e vídeo curto também servem; use no máximo a duração deles.
- **Meme em vídeo com som próprio:** o `"audio":false` acima o deixa mudo. Para ouvi-lo, troque por `"audioTrack":"A4"`, sem outro efeito por cima, e inclua o clipe de som no ajuste de volume abaixo. Na dúvida, pergunte se ela quer o som.

**Volume igual para todos** (sons baixados vêm em alturas bem diferentes). Rode no fim, com todos os clipes de efeito:
```json
{"id":"timeline.setTrack","params":{"track":"A3","volumeDb":0}}
{"id":"essentialSound.setType","params":{"clips":[23,24],"type":"sfx"}}
{"id":"essentialSound.autoMatch","params":{"clips":[23,24],"target":-21}}
```
O primeiro comando desfaz o `volumeDb` -6 de "Imagem ou meme por cima", em `receitas.md`; os dois juntos deixariam os efeitos baixos demais.

Sons com menos de 0,4 s voltam como `"skipped":"silent"`. Neles, ajuste à mão com `-17 - pico` (o pico está no `conferir` ou no `medir`): pico de -6 dB pede -11.
```json
{"id":"effects.setParam","params":{"clip":25,"effect":"volume","param":"level","value":-11}}
```
**Não deixe estourar.** O `autoMatch` olha a média, então som de pancada (`explosao`, `tiro`, `tambores`) pode passar do limite e distorcer. Some o `gainDb` da resposta com o pico: se passar de -6, ponha a diferença no `level`. Pico de -3 dB com `gainDb` 7 dá 4, então o `level` é -10.

Se a voz sumir ou o efeito não aparecer, mude o `target` e avise a pessoa: você mede o volume, mas quem ouve é ela.
