---
name: plano-de-edicao
description: >-
  Cria um plano de edição de vídeo (cortes, ordem, legendas, trilha, cortes para Reels/Shorts)
  a partir da transcrição com timestamps. Use quando o usuário pedir para planejar, roteirizar
  ou decidir os cortes de um vídeo.
---

# Plano de edição

1. Garanta que existe uma transcrição com timestamps (use a skill `transcricao` se faltar).
2. Pergunte (se não souber): objetivo do vídeo, plataforma (Reels, TikTok, YouTube), duração alvo e formato (9:16, 16:9, 1:1).
3. Gere `plano-de-edicao.md` com:
   - **Gancho** (primeiros 3 s): qual trecho abre o vídeo.
   - **Tabela de cortes**: nº | início | fim | trecho falado | ação (manter, cortar, acelerar, B-roll, texto na tela).
   - **Remoções**: silêncios, erros, repetições e vícios de fala com timestamps.
   - **Legendas, trilha e CTA final.**
4. Ofereça executar os cortes com FFmpeg, por exemplo:
   `ffmpeg -ss <início> -to <fim> -i "<entrada>" -c:v libx264 -c:a aac corte01.mp4`
   e juntar com o concat demuxer. Mostre os comandos antes de rodar.
5. Use apenas timestamps reais da transcrição.
