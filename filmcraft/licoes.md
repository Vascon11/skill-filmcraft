# Lições de vídeos de verdade

Aprendidas editando gameplays longas (a maior: quase 3 horas viraram 43 minutos) e com o que o público reclamou.

## 1. Analisar antes de cortar
- **Grave em faixas separadas:** jogo, seu microfone e Discord. Confira com `ffprobe`. Sem isso não dá para abaixar só o jogo.
- Confira **antes de gravar** o volume dentro do jogo e se o microfone está entrando na gravação.
- Transcreva cada faixa de voz com o tempo de cada palavra (Whisper serve; passo a passo em "Legenda de todas as falas", em `receitas.md`). Corrija nomes e termos do jogo: a transcrição erra muito neles.
- Escolha cenas **pela imagem também**: ulti, explosão, morte, vitória. Só pela transcrição, os lances mais legais ficam de fora.
- Olhe folhas de miniaturas da gravação inteira (`ffmpeg -vf "fps=1/10,scale=320:-1,tile=8x6"`) e cruze com os picos de som do jogo.
- Se alguém fala de um lance ("olha a ulti na parede!"), **o lance tem que aparecer**. Confira em qual luta foi; lances parecidos enganam.
- Várias pessoas numa faixa só do Discord: separar as vozes automaticamente erra em falas curtas. Diga isso à pessoa em vez de prometer 100%.

## 2. Ritmo
- **Trecho sem corte acima de 20 s precisa de motivo.** Acima de 40 s quase sempre cansa. Quebre com corte, zoom, texto ou imagem.
- Corte primeiro: personagem parado, menu, carregamento, tela preta, tentativa repetida igual à anterior.
- O **começo** e o **fim** são onde mais reclamam de enrolação. Aperte os dois.
- Ao cortar, não parta uma palavra: folga de uns 0,1 s antes e 0,25 s depois da fala.
- Vídeo longo se faz com mais histórias, não esticando cena fraca.
- Abra com 10 a 30 s do melhor do vídeo.

## 3. Som
- **Voz sempre acima do jogo.** Abaixe o jogo uns 11 dB durante as falas, com 0,2 s de entrada e 0,35 s de saída. Junte falas a menos de 1 s, para o volume não ficar subindo e descendo.
- Uma faixa por pessoa e uma só para efeitos.
- Não repita o mesmo efeito ou meme. O segundo já não tem graça.

## 4. Texto
- Legenda: até uns 38 caracteres por vez, contorno preto grosso, longe da vida e do placar do jogo.
- Comentário do editor em outra cor e entre parênteses, como "(não passou)". Curto e raro.
- **Nem toda fala merece destaque.** Se tudo é grande, nada é.

## 5. Mudar um trecho sem exportar tudo de novo
Num vídeo já exportado e longo, dá para trocar só um pedaço:
1. Exporte **só o trecho novo**, com o mesmo codec, tamanho e qps, e o **áudio inteiro** em WAV.
2. Corte o vídeo antigo com `-c copy` exatamente em **quadros-chave** (`ffprobe -skip_frame nokey`), converta os três pedaços para MPEG-TS e junte com `concat`.
3. Junte com o áudio inteiro, num **arquivo novo**.
4. Confira: soma dos quadros, intervalos iguais entre quadros, imagem e som dos dois lados de cada emenda.

## 6. Miniatura
- Uma cena real, com cor viva, 2 a 4 palavras enormes e um assunto só. Ampliar demais um personagem pequeno borra.
- Olhe em 246x138: se não der para ler, refaça. 1280x720, menos de 2 MB.

## Conferir antes de entregar
- [ ] A legenda aparece no **arquivo exportado**, não só na janela.
- [ ] Olhei quadros do começo, do meio, do fim e de cada efeito.
- [ ] Nenhum clipe sobreposto na mesma faixa nem buraco preto.
- [ ] Voz acima do jogo, medida, não suposta.
- [ ] Cada comentário e meme está no lance certo.
- [ ] Listei os trechos mais longos sem corte e justifiquei ou cortei.
- [ ] Disse o que **não** conferi (por exemplo, não assisti inteiro).
