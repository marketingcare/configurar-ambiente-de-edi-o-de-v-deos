---
name: treinamento-care
description: Padrão APROVADO para editar os vídeos de TREINAMENTO do sistema CARE (gravações de tela com legenda verde já gravada). Abertura, encerramento, fundo da marca, zoom no que está sendo falado, círculos, setas, avisos, áudio melhorado e sons sutis. Use sempre que o usuário mandar um vídeo de treinamento / gravação de tela do sistema CARE.
---

# Treinamento CARE — padrão aprovado

Aprovado nos treinamentos "Lançamento de Cirurgia" e "Recebimento de Solicitação de Exames".
Para gravações de tela de treinamento, **este padrão vale no lugar do `estilo-padrao`**
(ele é para vídeos de pessoa falando).

## Regras do usuário (não mudar)
- O conteúdo do vídeo **é o mesmo**: foi gravado por outra pessoa, só melhoramos (sem cortar falas, sem reordenar).
- Horizontal 1920x1080. Público: **Equipe interna**.
- Logo: `assets/logo-care.png` (na raiz do repositório). Cores: verde-água `#22BFC4`, coral `#F07872`, fundo azul-petróleo `#062A33`.
- Frase final: **"Dúvidas? Procure a gerência."**
- Sons: **só um clique de mouse e um pop sutil** (CC0, pacote npm `@fastmotion/sfx`: `interface/click-mouse-medium.flac` e `pops/pop-small-in.flac`).
  **Nunca** usar os efeitos do usuário (whoosh, pop, click-soft, sparkle, impact).
- **Zoom só onde a pessoa está falando**, centralizado no campo/botão dito naquele momento, no máximo 1,5x.
  A legenda verde original **nunca pode ser cortada**: o modelo mostra uma faixa fixa com a legenda sem zoom durante o zoom.
  Se o alvo fica colado na legenda (perto da borda de baixo), **não dar zoom** nesse trecho.
- Rótulos não podem tampar o texto que a pessoa precisa ler (use `"afastar"` ou troque o `"lado"`).
- Antes de renderizar: mostrar prévias (snapshot / folha de quadros) e esperar o "ok".
- Responder em português. Pedir permissão antes de cada comando (ver `CLAUDE.md`).

## Estrutura de cada treinamento
```
treinamentos/<nome>/
  bruto/            vídeo original (não vai pro git)
  base/tela.mp4     vídeo tratado (imagem + áudio)
  analise/          transcrição (audio.json/.srt) e quadros com grade
  treinamento.json  TODA a edição (título, passos, zooms, marcas, avisos)
  video/            projeto HyperFrames gerado pelo modelo
  final/            vídeo entregue
```
Exemplos prontos: `treinamentos/lancamento-cirurgia/treinamento.json` e `treinamentos/recebimento-exames/treinamento.json`.

## Passo a passo
1. **Medir o original:** `ffprobe` (tamanho, duração). Recortar bordas pretas/laterais se houver (`crop`).
2. **Vídeo-base** (2x da área útil, nítido; áudio limpo):
   ```
   ffmpeg -i bruto/original.mov -vf "crop=W:H:X:Y,scale=2*W:2*H:flags=lanczos,unsharp=5:5:0.6" \
     -c:v libx264 -crf 16 -g 15 -pix_fmt yuv420p \
     -af "highpass=f=80,lowpass=f=12000,afftdn=nf=-30:nt=w,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=1.2:g=3,acompressor=threshold=-24dB:ratio=3:attack=10:release=150:makeup=2,loudnorm=I=-15:TP=-1.5:LRA=8" \
     -c:a aac -b:a 192k base/tela.mp4
   ```
3. **Transcrever:** `whisper audio.wav --language pt --model small --word_timestamps True --output_format all` (em `analise/`).
4. **Mapear cliques:** extrair quadros com grade de 50 px (`drawgrid`) nos momentos de cada fala e ler as coordenadas
   **em pixels da área útil original** (W x H, não do vídeo 2x).
5. **Escrever `treinamento.json`:**
   - `titulo_linha1` + `titulo_destaque` (palavra em verde-água), `subtitulo`, `aprender` (3 itens), `contato_final`.
   - `video`: `assets/tela.mp4`; `fonte_largura`/`fonte_altura`: área útil; `duracao_tela`.
   - `faixa_legenda`: altura (px da fonte) da faixa da legenda verde no rodapé (≈ 64–72);
     `video_legenda`: `assets/legenda.mp4` = recorte do rodapé do vídeo-base:
     `ffmpeg -i tela.mp4 -vf "crop=iw:2*FAIXA:0:ih-2*FAIXA" -an -c:v libx264 -crf 16 -g 15 -pix_fmt yuv420p legenda.mp4`
   - `passos`: `{t, chip: "PASSO 1", titulo}` — o primeiro é `"TREINAMENTO"` em t=0.
   - `zooms`: `[t, cx, cy, z]`; voltar a `[t, centro, centro, 1.0]` entre trechos. Mínimo ~1 s entre keyframes (transição 0,8 s).
   - `marcas`: `{t, d, x, y, tipo: clique|seta|ok, lado: r|l|t|b, texto, cor?: coral, afastar?: px}` — no instante do clique/fala.
   - `avisos`: `{t, d, chip: "IMPORTANTE", linhas: ["texto com <b>destaque</b>"]}` para alertas falados.
6. **Projeto HyperFrames:** `npx hyperframes init` em `video/` (ou copiar a pasta `video/` de um treinamento existente, sem `renders/`),
   copiar para `video/assets/`: `gsap.min.js` (de `npm pack gsap@3.15.0`; CDN bloqueado), `logo-care-recortada.png`,
   `tela.mp4`, `legenda.mp4`, `sfx/clique-mouse.mp3`, `sfx/pop-sutil.mp3` (existem nos treinamentos prontos).
7. **Gerar:** `python3 modelo-treinamento/gerar.py treinamentos/<nome>/treinamento.json treinamentos/<nome>/video`
8. **Checar e conferir:** dentro de `video/`, rodar `check --json` e `snapshot --no-end --at ...` (CLI da skill hyperframes).
   O vídeo final começa com 6 s de abertura: tempo no vídeo final = 6 + tempo da tela.
   Olhar cada zoom: alvo visível, legenda inteira, rótulo sem tampar texto. Mostrar ao usuário.
9. **Renderizar** (após o ok) e normalizar:
   ```
   render -o renders/bruto.mp4 --video-frame-format png --quiet
   ffmpeg -i renders/bruto.mp4 -c:v copy -af "loudnorm=I=-14:TP=-1.5:LRA=8" -c:a aac -b:a 192k -movflags +faststart "final/Treinamento - <Nome>.mp4"
   ```
10. Commitar `treinamento.json`, `video/compositions`, `video/index.html` (vídeos .mp4 ficam fora do git).

## O que o modelo (`modelo-treinamento/gerar.py`) monta
- Abertura 6 s: logo, "TREINAMENTO INTERNO", título, subtítulo, 3 itens "o que você vai aprender".
- Tela: título do passo no topo (selo coral), logo no canto, tela num cartão com borda verde-água,
  zoom de câmera, marcas que acompanham o zoom, cartões de aviso, barra de progresso com marcas por passo.
- Encerramento 7 s: resumo dos passos em 2 colunas, depois logo + "Dúvidas? Procure a gerência." + "Bom trabalho!".
