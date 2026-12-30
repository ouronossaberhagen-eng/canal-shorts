# Guia de produção

## Formato
- 1080x1920, 30 fps, 25 a 35 segundos, H.264 + AAC, cerca de -15 LUFS.
- Uma curiosidade por vídeo, em português do Brasil. Gancho nos 3 primeiros segundos.
- A última frase emenda na primeira, para o vídeo rodar em loop.
- Arte sempre original: nada de sprites, personagens, logos ou gameplay dos jogos citados.
- Cada vídeo com cenas e técnica visual diferentes do anterior.
- Todo fato conferido em fontes antes da narração. Entrevista com quem fez o jogo vale mais que lista de curiosidades.
- 1 a cada 5 ou 6 vídeos pode ser bastidor ou design do Magic Zone, em formato de curiosidade.
- Bastidor do Magic Zone em formato "antes e depois" (escolhido em 29/12/2026 por dar mais retenção): gancho com o contraste na primeira frase ("empurrava inimigos, hoje move o campo inteiro"), meio com a versão antiga e a mudança, fim com o motivo, emendando no gancho. Na renovação mensal, pedir ao Ouronos uma carta, zona ou regra que mudou durante o desenvolvimento, e por quê. Só usar o que ele contar.

## Quadro "O número por trás" (desde jan/2027)
- Quadro fixo do título: "O número por trás: ...". Cerca de 1 a cada 3 vídeos do mês.
- Quadro 1 já mostra o número gigante, em movimento (contando, girando ou batendo na tela). A primeira frase diz o número e a surpresa.
- O vídeo explica de onde veio o número, com fonte de quem fez o jogo sempre que houver.
- Loop: a última frase volta ao número.
- Número em tipografia própria (Poppins Bold), sem logo, tela ou fonte do jogo. Arte do resto do vídeo segue a regra de técnica diferente do anterior.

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
- `short_03/say3.py` + `hear3.py` + `v3.py`: grade de pixels pintada em papel quadriculado, personagem original. "pixels" se escreve "píkseus" e "1981" como "mil novecentos e oitentaeum" para a voz sair certa.
- `short_04/say4.py` + `hear4.py` + `p4.html` + `v4.py`: bicho original em voxels finos (three.js 0.160.0, `three.min.js` na mesma pasta), com altura e comprimento parametrizados, montagem e explosão. Para a voz: "Críper", "Máincraft", "Nótch".
- `short_05/say5.py` + `hear5.py` + `v5.py`: controle original de botões redondos gigantes em formas planas com sombra dura, sequência acesa no tempo da fala. Para a voz: "Kazuíssa Rashimôto", "Konâmi", "Grádius"; "em Contra" só sai certo como "Mais tarde, em Cóntra".
- `short_06/say6.py` + `hear6.py` + `v6.py`: labirinto próprio em linhas de neon com brilho, quatro formas geométricas que seguem as regras de alvo reais (simulação por cena; a do laranja é roteirizada com a regra de 8 casas). Para a voz: "Pécmen", "Tôru Iuatâni". O Whisper corta palavras na emenda de 25 s: conferir o áudio final em trechos que terminem em pausa.
- `short_07/say7.py` + `hear7.py` + `v7.py`: tabuleiro isométrico 3x3 em pixel art, zonas roxo, dourado e ciano com símbolos próprios que viram e trocam de cor, cartas genéricas. Para a voz: "Méjiquizôun" (Magic Zone), "déqui" (deck).
- `short_08/say8.py` + `hear8.py` + `v8.py`: lutadores originais em silhueta preta com contorno de luz, vetor suave em 1080x1920 (sem pixel art), pôr do sol próprio, linha do tempo de quadros com a janela do comando. Para a voz: "Strít Fáiter Dois", "Akíra Nishitâni", "mil novecentos e noventaeum"; "apareceu" saía "aparecer", troquei por "surgiu".

## Publicação
- Arquivo em `videos/short_NN_tema_vX.Y.mp4`. Se refizer, suba a versão no nome.
- Agendamento pelo Metricool, tipo short, categoria GAMING, não destinado a crianças.

## Crescimento (views e inscritos)
Ponto de partida em 17/12/2026: short 01 com 842 visualizações em menos de 1 dia e 1 inscrito. Alcance bom, conversão em inscrito baixa. Por isso:
- Gancho: a primeira frase já traz a surpresa, com movimento na tela desde o quadro 1. Nada de "você sabia" nem apresentação.
- Convite para se inscrever: só visual, texto curto por cerca de 2 segundos no terço final (ex.: "Inscreva-se: um segredo dos games a cada 2 dias"), sem parar a narração nem quebrar o loop.
- Título com até 50 caracteres, nome do jogo no começo ou no meio, promessa que o vídeo cumpre.
- Descrição termina com uma pergunta fácil de responder, para puxar comentário.
- Mudar uma coisa por vez (gancho, duração ou tema) e comparar depois de pelo menos 6 vídeos. Um vídeo só não prova nada.
- Tema que passar da média ganha continuação em outro jogo, com fato novo.
- Nunca comprar views ou inscritos, trocar inscrição, repetir vídeo ou usar título enganoso: derruba o canal e a monetização.

## Estratégia bola de neve (a partir do short 08)
Pedido do Ouronos em 29/12/2026. Vale para todo short ainda não agendado; os já agendados ficam como estão.
- Gancho acima de tudo: o YouTube mostra cada short primeiro a um grupo pequeno e só amplia se a pessoa assiste em vez de pular. A cada 6 vídeos, comparar no YouTube Studio o "escolheram assistir" de cada short e copiar o jeito do gancho que for melhor.
- Dobrar o que funciona: short acima da média ganha 2 ou 3 continuações nas renovações seguintes, com outro jogo e fato novo, de preferência como episódio de uma série.
- Séries com nome no título ("O número por trás: ..."). Uma série nova só entra quando for a novidade do mês.
- Funil para o vídeo longo: cada short deve apontar para o vídeo longo do mesmo tema. Os últimos 5 segundos trazem um aviso visual curto ("história completa no vídeo do canal"), sem parar a narração nem quebrar o loop. Na entrega, dizer ao Ouronos qual longo ligar em "Vídeo relacionado" no YouTube Studio (o Metricool não tem esse campo). Se o longo ainda não saiu, avisar para ligar quando sair.
- O longo cumpre a promessa do short nos primeiros 10 segundos.
- Temas atemporais (como o jogo foi feito) acima de notícia: continuam somando views por meses.
- Nunca apagar e repostar um short: o YouTube trata como spam.
- Inscrito pesa menos que retenção. O convite visual continua, mas a prioridade é o vídeo segurar quem chega.

## Arte original, regra reforçada
- Não desenhar, modelar nem animar personagens, inimigos, cenários, objetos marcantes, logos ou telas do jogo citado, nem versões "parecidas" com cor ou detalhe trocado. O jogo aparece só pelo nome, na narração e na legenda.
- Explicar a ideia com elementos próprios, de forma, cor e nome diferentes. Exemplos: short 03, limite de pixels mostrado com uma personagem original (uma mergulhadora, por exemplo), sem bigode nem boné; short 04, um bicho inventado com altura e comprimento trocados; short 06, setas e formas geométricas em um labirinto próprio.
- Não usar música, efeitos sonoros ou falas dos jogos. Não recontar a história do jogo: contar como ele foi feito.
