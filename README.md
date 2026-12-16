# Ambiente de edição de vídeos

Configuração para editar vídeos com o Claude Code no estilo padrão aprovado.

- `CLAUDE.md`: preferências (estilo padrão em todos os vídeos, pedir permissão antes de cada comando, responder em português).
- `.claude/skills/estilo-padrao`: o estilo de edição (cor, textos, legenda, texto atrás da pessoa, efeitos sonoros).
- `.claude/skills/treinamento-care`: padrão aprovado dos vídeos de treinamento do sistema CARE (gravação de tela).
- `modelo-treinamento/gerar.py`: gera o projeto HyperFrames de um treinamento a partir do `treinamento.json`.
- `.claude/skills/transcricao`: transcrição com Whisper e tempo de cada palavra.
- `.claude/skills/plano-de-edicao`: plano de cortes e textos a partir da transcrição.
- `scripts/base2.py`: monta o vídeo-base (cortes, zoom, cor, HDR do iPhone) um trecho por vez.
- `scripts/legendas2.py`: gera a legenda palavra a palavra para o HyperFrames.
- `scripts/tempos.py`: lista o segundo de cada palavra no vídeo já cortado (para sincronizar os textos).

Para usar: começar uma sessão nova do Claude Code com este repositório selecionado.
Ferramentas necessárias: FFmpeg, Node.js, Whisper (`openai-whisper`) e a skill `hyperframes`.
