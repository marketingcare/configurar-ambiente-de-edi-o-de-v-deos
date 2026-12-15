---
name: estilo-padrao
description: >-
  Estilo de edição PADRÃO do usuário para TODOS os vídeos (aprovado no vídeo da Kombi CARE): cor azul/laranja,
  palavras grandes animadas, legenda branca palavra a palavra com destaques azuis, texto atrás da pessoa, cards flutuantes,
  flashes azuis e efeitos sonoros leves.
  Use sempre que for editar, planejar ou finalizar qualquer vídeo.
---
# Estilo padrão aprovado (aplicar sempre, salvo pedido contrário)

## Regras do usuário (prioridade máxima)
- NADA sobre o rosto: nenhum texto, card, selo ou mancha. Detectar o rosto por trecho (OpenCV) antes de posicionar.
- Visual LIMPO: um elemento de texto por vez, na faixa do peito (y ~900–1240), centralizado; poucos flashes;
  manchas escuras só bem suaves e só se o fundo for claro.
- ANTES de renderizar, mostrar as fotos (snapshot) e esperar aprovação.
- SINCRONIA: cada texto entra no segundo exato da palavra falada (listar os tempos da transcrição já remapeados
  para os cortes) e o texto repete o que a pessoa diz (não resumir nem trocar palavras). Card de chat idem.
- Texto ATRÁS da pessoa (aprovado): `remove-background` do HyperFrames no trecho → webm com alfa por cima do texto.
  Palavra grande no alto (y ~85–330), cabendo na largura (≤ ~960 px) e só a parte de baixo passando atrás da cabeça.
  Pode dividir: uma palavra atrás e outra na frente, por cima da cabeça (ex.: "OU" atrás, "RESOLVE?" na frente),
  usando a mesma linha nas duas camadas com a outra palavra em `visibility: hidden`.

## Fluxo
1. Copiar o bruto; ffprobe (rotação, HDR); folha de contato 1 qps; transcrever (skill `transcricao`, `--word_timestamps True`).
2. Corrigir nomes na transcrição (ex.: "Ké" = "CARE") e perguntar os duvidosos.
3. Vídeo-base 1080x1920 30 fps no FFmpeg, UM TRECHO POR VEZ com `-threads 2` (todos juntos estoura a memória), depois concat.
   - HDR do iPhone (arib-std-b67): `zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,`
     `zscale=t=bt709:m=bt709:r=tv,format=yuv420p`
   - Cor (dia): `eq=contrast=1.08:saturation=1.08:gamma=0.97,colorbalance=rs=-0.04:bs=0.06:rh=0.05:bh=-0.03,vignette=PI/6`
   - Zoom nos momentos fortes: `crop=iw/Z:ih/Z:(iw-iw/Z)/2:(ih-ih/Z)*0.30` (Z 1.1–1.3); afade de 20–30 ms; `-g 15`.
4. Montar no HyperFrames (skill `hyperframes`): `init`; GSAP baixado do npm para `assets/` (CDN jsdelivr é bloqueado);
   index = vídeo-base + sub-composições `textos`, `story` (cards), `legendas`; `check`, `snapshot`, mostrar, `render`.

## Edição
- Gancho 0–1 s: a frase-pergunta mais forte, com zoom e palavras grandes já no quadro 0.
- Tirar pausas e erros; zooms na fala; no fim, B-roll em cortes de 1,4–3 s.

## Texto
- Palavras grandes (4–5 por vídeo): Poppins 800, branco + ciano #22C6EE, 90–150 px, rotação -5 a -7°,
  entrada pop (escala 0.4→1, blur 10→0, back.out), contorno `-webkit-text-stroke: 4px rgba(0,28,48,.6)` + sombra.
  Nunca sobre o rosto: no alto, atrás da pessoa (recorte), ou na faixa do peito.
- Legenda: 1 palavra por vez, Poppins 800 68 px, BRANCA com contorno escuro (`-webkit-text-stroke: 5px rgba(0,0,0,.7)`),
  faixa y 1110–1240, pop de 0,1 s. Some enquanto houver frase empilhada ou serifada na tela.
- Destaques: SEMPRE em azul-ciano #22C6EE (o usuário não quer amarelo).
- Frase empilhada (perguntas e frases de impacto): centro, sobre o peito, linhas de tamanhos diferentes e desalinhadas,
  Poppins 800 branca, palavra-chave em azul; mancha escura suave atrás se o fundo for claro.
- Frase de reflexão: linha serifada fina (Playfair Display 400) + linha sans bem grossa e grande,
  revelada letra a letra; branca, no centro.
- Selo da marca: nome em caixa preta + faixa ciano com o slogan, pop 0→110→100%, acima da legenda (y ~880).
- Card flutuante ("tela que aparece") quando a pessoa cita ou toca algo: estilo story 400x711, cantos 36 px,
  borda escura, linhas de TV, barra de progresso, selo branco; entra com escala + giro + blur e sai deslizando.
- Flash azul (gradiente radial) de 0,25 s nas viradas de cena.
- CTA final: "comenta: ..." em 3 linhas grandes, com degradê escuro atrás.

## Som (biblioteca do HyperFrames: media-use/audio/assets/sfx, Pixabay, uso livre)
- whoosh / whoosh-short nos flashes e cards (vol. 0,22–0,35); pop no selo e nas palavras de impacto (0,25–0,3);
  click-soft na 1ª linha de cada frase grande (0,3); sparkle numa palavra-chave (bem baixo, ~0,08); impact-bass-1 leve no CTA (0,28).
- Cada efeito 1 quadro depois da imagem; volume final -14 LUFS (`loudnorm=I=-14:TP=-1.5`).
