# Planejamento do canal Ouronos

Ritmo: limitado pelo Metricool grátis, que em 30/12/2026 passou a aceitar só 4 vídeos de YouTube por mês ("Due to high demand, Metricool Free accounts can temporarily publish 4 YouTube videos a month"). O Ouronos não quer subir nada à mão.

## Regra do limite mensal (vale enquanto o aviso existir)
- No máximo 4 vídeos de YouTube por mês no Metricool, contando shorts e o vídeo longo, publicados ou agendados.
- Ordem do mês: shorts às sextas, 16h; o longo no sábado entre os dias 15 e 21 ocupa uma das 4 vagas. Sem vaga no mês, usar a primeira sexta livre do mês seguinte.
- Nunca agendar um 5º vídeo no mês: ele falha. Se algum post aparecer com status ERROR, avisar o Ouronos e reagendar na próxima vaga.
- Se o Metricool voltar a aceitar mais (post passa do 4º no mês sem erro, ou o Ouronos assinar um plano pago), voltar ao ritmo de segunda, quarta e sexta.

| Nº | Data | Tema | Ideia visual | Status |
|---|---|---|---|---|
| 01 | qua 16/12/2026 | Space Invaders: o limite que criou a dificuldade | pixel art 2D | publicado |
| 02 | sex 18/12/2026 | Silent Hill: a névoa escondia um problema | 3D low-poly PS1 | publicado |
| 03 | seg 21/12/2026 | Por que o herói de plataforma mais famoso tem bigode e boné | grade de pixels sendo pintada em papel quadriculado | publicado |
| 04 | qua 23/12/2026 | Minecraft: o monstro que nasceu de um modelo de porco errado | voxels | publicado |
| 05 | sex 25/12/2026 | Código Konami: o atalho de teste que ficou no jogo | controle e botões gigantes | publicado |
| 06 | seg 28/12/2026 | Pac-Man: cada fantasma persegue de um jeito | labirinto próprio em neon visto de cima, formas geométricas | publicado |
| 07 | sex 08/01/2027 | Bastidor do Magic Zone: zonas que mudam as regras | tabuleiro isométrico em pixel art, zonas que giram de cor, cartas genéricas | agendado (reagendado: falhou em 30/12 pelo limite do Metricool) |
| 08 | sex 01/01/2027 | Street Fighter II: o combo que nasceu sem querer | luta em silhueta, linha do tempo de quadros | agendado |
| 09 | sex 22/01/2027 | Resident Evil: a porta que escondia o carregamento | porta 3D em primeira pessoa | a verificar |
| 10 | sex 05/02/2027 | GTA: o bug da polícia que mudou o projeto | cidade vista de cima | a verificar |
| 11 | sex 12/02/2027 | Crash Bandicoot: os truques para caber no PS1 | memória como caixas empilhadas | a verificar |
| 12 | sex 26/02/2027 | E.T. do Atari: os cartuchos enterrados no deserto | corte do solo em camadas | a verificar |
| 13 | data pela regra do limite | Pong: o exercício de treino que travou de tanta ficha | máquina de fichas transbordando, formas planas | a verificar |
| 14 | data pela regra do limite | O número por trás: 300 bytes, o espaço que sobrou para o Pokémon secreto | número gigante + bytes como grãos numa caixa quase cheia | a verificar |
| 15 | data pela regra do limite | Tetris: o primeiro não tinha gráficos, só letras | terminal de texto verde, blocos feitos de colchetes | a verificar |
| 16 | data pela regra do limite | O número por trás: 0, as salas uma em cima da outra no Doom | número gigante + planta baixa 2D que se ergue em alturas | a verificar |
| 17 | data pela regra do limite | Bastidor do Magic Zone (CONFIRMAR com o Ouronos se a carta Ventania existe antes de produzir): a carta Ventania que mudou de função | setas de vento movendo cartas entre zonas, contador de Poder subindo; roxo, dourado e ciano | a produzir, roteiro em HISTORIA_MAGIC_ZONE.md |
| 18 | data pela regra do limite | O número por trás: 22, a fase que travava o Donkey Kong (e só foi vencida em 2025) | número gigante + contador que estoura | a verificar |
| 19 | data pela regra do limite | Prince of Persia: o herói corria como o irmão do criador | rotoscopia: silhueta traçada sobre quadros de filme | a verificar |
| 20 | data pela regra do limite | O número por trás: 30 segundos, a frase mais citada (e mal entendida) de Halo | número gigante + cronômetro que muda de cenário | a verificar |

Pistas da checagem rápida de 27/12 (ainda conferir em duas fontes antes do roteiro):
- 13: Allan Alcorn fez Pong como exercício de treino; a máquina de teste parou porque a caixa de fichas encheu (IEEE Spectrum, Computer History Museum).
- 14: Shigeki Morimoto pôs o Mew no fim, nos cerca de 300 bytes livres depois de tirar as ferramentas de teste (Iwata Asks HeartGold/SoulSilver).
- 15: a primeira versão no Elektronika 60 desenhava as peças com caracteres de texto (tetris.com).
- 16: o motor do Doom usa mapa 2D com alturas; não existe sala sobre sala (Doom Wiki, PC Gamer com os criadores).
- 18: a tela da fase 22 vem de um estouro no contador de tempo; o jogador Kosmic passou dela em 2025 (Nintendo Life, GamesRadar). Conferir os detalhes técnicos.
- 19: Jordan Mechner filmou o irmão David correndo e pulando e traçou os quadros (diários de Mechner, Game Developer).
- 20: Jaime Griesemer diz que a frase é usada ao contrário do que ele quis dizer: o contexto muda o tempo todo (Engadget, 2011). Contar o sentido certo.
- Descartados por serem mito ou disputa: nuvens e arbustos iguais no Super Mario Bros. (só parte dos gráficos é compartilhada) e o "SEGA" do Sonic ocupando 1/8 do cartucho (números não batem).

Janeiro/2027: 13 shorts + 1 longo = 14 posts, dentro do limite de 20.

## Rotina de cada vídeo
1. Conferir o fato em pelo menos duas fontes, de preferência com entrevista de quem fez o jogo. Se for mito ou versão disputada, trocar o tema ou dizer isso no vídeo.
2. Escrever o roteiro (gancho, problema, virada, loop) e gerar a narração. Conferir com Whisper.
3. Animar com arte original, em técnica diferente do vídeo anterior. Olhar quadros de todas as cenas antes do render final.
4. Subir em `videos/`, atualizar esta tabela e o README.
5. Entregar o vídeo com título, descrição e fontes, e seguir a regra de aprovação combinada.

## Regras
- Só o que está nesta tabela entra no ar. Não repetir tema.
- Não mexer no trailer do Magic Zone: ele está na página do itch.io.
- Se algo falhar, não publicar versão pela metade: avisar.
- A cada 6 vídeos, olhar os números no Metricool e ajustar temas, duração e horário.

## Regra de aprovação (opção B, automático)
Autorizado pelo Ouronos em 16/12/2026: o vídeo que passar em todas as checagens é agendado sem esperar resposta, com pelo menos 24 horas de antecedência (normalmente 48). O Ouronos recebe o vídeo e pode cancelar até a hora do post. Se alguma checagem falhar, não agenda e avisa.

## Novidade do mês
Todo dia 27 o planejamento do mês seguinte é renovado sozinho, sempre com algo novo: temas inéditos e uma novidade de formato (quadro, técnica visual ou tipo de roteiro) que o canal ainda não usou.

| Mês | Novidade | Resultado |
|---|---|---|
| dez/2026 | Estreia: limites que viraram mecânica (pixel art 2D e 3D estilo PS1) | encerrado em 27/12: Metricool ainda sem números dos vídeos; único dado é o short 01 com 842 views no 1º dia. Sem conclusão. |
| jan/2027 | Quadro "O número por trás": o vídeo abre com um número gigante na tela e conta o que ele significa (shorts 14, 16, 18 e 20) | em andamento |

## Vídeos longos
Separados dos shorts (a tarefa dos shorts não mexe nesta tabela). Objetivo: somar horas assistidas e mostrar quem faz os jogos. Até jan/2027, um por mês; a partir de fev/2027, dois por mês (pedido do Ouronos em 29/12/2026). Cada longo junta os temas de shorts que foram melhor, e esses shorts apontam para ele em "Vídeo relacionado" (ver GUIA, estratégia bola de neve).

| Nº | Data | Tema | Parte do Ouronos | Status |
|---|---|---|---|---|
| L01 | sáb 16/01/2027, 16h | 5 limites que criaram clássicos dos games | a rotação de zonas do Magic Zone, em HISTORIA_MAGIC_ZONE.md | a produzir |

- Formato: 1920x1080, 30 fps, 5 a 7 minutos, arquivo menor que 90 MB, em `videos/longo_LNN_tema_vX.Y.mp4`.
- Estrutura: gancho de 15 segundos, 4 ou 5 blocos com capítulos, bastidor do Ouronos, chamada para o Magic Zone no fim.
- Não é colagem de shorts: cada bloco precisa de roteiro ampliado, contexto novo e cenas horizontais próprias.
- Narração sempre com a voz do guia, nunca com a voz do Ouronos. Nunca inventar história dele.
- Aprovação: o longo só é agendado com o ok do Ouronos para aquele vídeo.
- Na renovação mensal (dia 27), preencher também as linhas dos longos do mês seguinte, com temas ligados aos shorts que foram melhor: um em um sábado entre os dias 1 e 7 e outro em um sábado entre os dias 15 e 21. Contar no limite de 20 posts do Metricool.

## Foco atual
Decisão do Ouronos em 23/12/2026: só YouTube por enquanto, juntando bastante conteúdo. TikTok e Instagram ficam para depois, quando ele pedir. Não publicar nem sugerir outras redes até lá.

Lembrete de migração para o TikTok:
- Quando o short 20 for publicado (previsto para 29/01/2027), avisar o Ouronos que já dá para abrir o TikTok, com os 5 temas que foram melhor.
- Antes disso, se algum short passar de 50 mil visualizações, avisar logo, para ele decidir se abre o TikTok mais cedo.
- Só avisar. Não criar conta, não conectar e não publicar em outra rede sem ele pedir.
