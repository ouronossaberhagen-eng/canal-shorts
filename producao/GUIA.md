# Guia de produção

## Formato
- 1080x1920, 30 fps, 25 a 35 segundos, H.264 + AAC, cerca de -15 LUFS.
- Uma curiosidade por vídeo, em português do Brasil. Gancho nos 3 primeiros segundos.
- A última frase emenda na primeira, para o vídeo rodar em loop.
- Arte sempre original: nada de sprites, personagens, logos ou gameplay dos jogos citados.
- Cada vídeo com cenas e técnica visual diferentes do anterior.
- Todo fato conferido em fontes antes da narração. Entrevista com quem fez o jogo vale mais que lista de curiosidades.
- 1 a cada 5 ou 6 vídeos pode ser bastidor ou design do Magic Zone, em formato de curiosidade.

## Estilo
- Imagem em 270x480 ampliada 4x sem suavização, com linhas de varredura leves.
- Legenda em Poppins Bold, 1 a 4 palavras por vez, contorno escuro, centro em y = 1310 a 1330. Branco; amarelo (255,214,64) no destaque.
- Carimbos e HUD em Press Start 2P. Cuidado: o "í" maiúsculo dessa fonte sai errado, use Poppins nesses casos.
- Nada importante no quinto de baixo da tela nem na borda direita (botões do YouTube).

## Voz
- REGRA FIXA: todos os vídeos usam a voz sintética abaixo. O Ouronos não grava narração. Nunca pedir a voz dele nem sugerir gravação.
- Kokoro multi-lang v1.0 (Apache 2.0), voz 43 (pm_alex), velocidade 1.08, lang pt-br.
- `pip install sherpa-onnx==1.12.40` (versões mais novas falharam em português).
- Modelo: https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/kokoro-multi-lang-v1_0.tar.bz2
- Nomes em inglês escritos como se fala: "Ispeice Invêiders", "Plêisteichon", "Sáilent Ríu", "gueimes", "agá dê".
- Conferir o áudio com Whisper small (`hear.py`).

## Scripts
Os caminhos dentro dos scripts são da máquina onde foram feitos; ajuste antes de rodar.
- `short_01/v.py`: pixel art 2D em numpy. `banner.py`: banner do canal.
- `short_02/p.html` + `v2.py`: cena 3D em three.js 0.160 filmada quadro a quadro no Chrome.

## Publicação
- Arquivo em `videos/short_NN_tema_vX.Y.mp4`. Se refizer, suba a versão no nome.
- Agendamento pelo Metricool, tipo short, categoria GAMING, não destinado a crianças.
