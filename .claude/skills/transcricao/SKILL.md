---
name: transcricao
description: >-
  Transcreve áudio ou vídeo local com Whisper e gera arquivos com timestamps (.srt, .vtt, .txt, .json).
  Use quando o usuário pedir para transcrever, legendar ou tirar o texto de um vídeo/áudio.
---

# Transcrição com Whisper

1. Confirme o arquivo de entrada e o idioma (padrão: português).
2. Se for vídeo, extraia o áudio para acelerar:
   `ffmpeg -i "<entrada>" -vn -ac 1 -ar 16000 "<nome>.wav"`
3. Transcreva:
   `whisper "<nome>.wav" --language pt --model small --output_format all --output_dir transcricoes/`
   - Modelos: tiny/base (rápido), small (padrão), medium/large (mais preciso, bem mais lento em CPU).
4. Entregue ao usuário: o caminho dos arquivos gerados e um resumo do conteúdo com os principais timestamps.
5. Não invente trechos: todo texto e timestamp citado deve vir dos arquivos gerados.
