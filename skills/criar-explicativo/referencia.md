# Referência do `video.json` (video-explicativo)

## Topo
| campo | o que é |
|---|---|
| `titulo` | nome do vídeo (informativo) |
| `marca` | id em `marcas/` (cores, fontes, voz, legenda da marca) ou `null` |
| `voz` | voice_id da ElevenLabs (padrão: a da marca, senão Lendario Midias sociais) |
| `ajustes_voz` | `{"stability": 0.7, "style": 0.05, "speed": 0.95}`: mais `stability` e menos `style` = fala mais calma, sem gritar (padrão 0.45 / 0.35). Muda o cache: gera de novo |
| `tema` | sobrescreve o tema: `{"cores": {"destaque": "#ff8a00"}, "legenda": {...}, "transicao": "faixa"}` |
| `legendas` | `true` (padrão) / `false` |
| `trilha` | `"auto"`/`"alegre"` (padrão, lo-fi com bateria), `"reflexiva"` (piano e pad calmos, sem bateria), `"nenhuma"` ou caminho de MP3/WAV |
| `volume_trilha`, `bpm`, `sons`, `volume_sons` | volume da música (0.45), ritmo (100; reflexiva 66), efeitos sonoros (`true`) e o volume deles (1.0) |
| `cenas` | lista de cenas |

## Capa (`"capa"` no topo)
A capa é desenhada à parte, sem animação, e sai em `saida/capa.png` + `capa.jpg` (1080x1920, pra subir como capa
no Instagram/TikTok/Shorts). No render ela também vai embutida no MP4 como miniatura. Sem `"capa"`, usa o fim da
primeira cena sem legenda. Comando: `capa <video>` (não gasta crédito).
| campo | o que é |
|---|---|
| `fundo` | igual ao da cena (padrão: o fundo da 1ª cena) |
| `etiqueta` | texto ou `{"texto", "estilo", "y"}` (padrão y 300) |
| `elementos` | elementos como nas cenas, já no estado final (não use `na_palavra`) |
| `titulo` | texto ou lista de linhas; `*palavra*` sai na cor de destaque. `y_titulo` (1400), `tamanho_titulo` (128), `cor_titulo` (branca), `cor_destaque` (amarela), `caixa` (alta) |
| `subtitulo` | linha menor embaixo: `y_subtitulo` (1640), `tamanho_subtitulo` (50), `cor_subtitulo` |
| `no_inicio` | segundos em que a capa aparece no começo do vídeo (padrão 0 = não aparece). Ex.: 0.2 pra rede que pega a miniatura do 1º quadro |
| `t` | instante usado pro movimento parado (padrão 1.2) |

Deixe o importante entre y 250 e 1680: o grid do perfil do Instagram corta as pontas.

## Cena
| campo | o que é |
|---|---|
| `id` | nome curto |
| `falas` | lista de frases (cada uma é uma chamada de voz, em sequência). `"fala": "..."` também vale |
| `fundo` | cor (`"rosa"`, `"#f8d7d2"`), gradiente `{"cima": "noite", "baixo": "azul"}` ou `{"cor": "creme", "padrao": "raios" \| "pontos" \| "grade" \| "listras", "cor_padrao": "branca", "alfa_padrao": 0.1}`. Com `"particulas": "brilhos" \| "bolhas"` ficam partículas flutuando no fundo (`cor_particulas`, `alfa_particulas`, `n_particulas`) |
| `elementos` | o que aparece (abaixo). Desenhados na ordem: o último fica por cima |
| `camera` | `[{"zoom": 1.3, "foco": [540, 700], "na_palavra": "rei", "dur": 0.5}]` (há um empurrão sutil automático; `camera_fixa: true` desliga) |
| `efeitos` | `flash`, `glitch`, `zoom_punch` (`forca`), `impacto` (tremida), `estrelas`, `confete` (`x`, `y`), `escurecer` (`alfa`, `ate`) — todos com tempo |
| `enfase` | palavras que fazem a tela tremer |
| `destaques` | palavras pintadas com a cor `destaque` na legenda |
| `legenda` | `false` ou ajustes só desta cena (`{"y": 1650}`) |
| `transicao` | como esta cena entra: `faixa` (padrão), `corte`, `fade`, `zoom` |
| `sons` | efeitos sonoros extras: `[{"tipo": "ding", "na_palavra": "pronto", "volume": 0.5}]` |
| `pausa_antes`, `pausa_entre`, `pausa_depois`, `duracao_min` | ritmo (padrões 0.15 / 0.18 / 0.2 / 1.5 s) |

## Tempo (elementos, efeitos, câmera, movimentos, itens)
- `"na_palavra": "napoleao"` → começo da palavra (sem acento/pontuação, por prefixo). `"tudo#2"` = 2ª vez na cena.
- `"em": 0.8` → segundos desde o início da cena. `"atraso": 0.1` soma.
- Saída: `"ate": "palavra"` | `"ate": 2.5` | `"ate": "fim"` | `"dur": 1.2`. Sem saída, fica até o fim da cena.

## Campos comuns dos elementos
| campo | o que é |
|---|---|
| `tipo` | um dos elementos abaixo |
| `x`, `y` | número (tela 1080x1920) ou nome: x `esquerda` 270 / `centro` 540 / `direita` 810; y `topo` 260 / `alto` 560 / `meio` 900 / `baixo` 1250 / `rodape` 1640. **Dentro de `painel`/`celular`: deslocamento a partir do centro do pai** |
| `escala`, `rot` | tamanho e rotação (graus) |
| `entrada` | `pop` (padrão), `cair`, `subir`, `esquerda`, `direita`, `fade`, `crescer`, `digitar` (texto), `nenhuma` |
| `idle` | `flutuar` (padrão dos props), `vivo` (padrão das etiquetas), `respirar` (padrão de texto/número/CTA), `balancar`, `pulsar`, `girar`, `nenhum` |
| `mover` | `[{"x": .., "y": .., "escala": .., "alfa": .., "rot": .., "na_palavra": "..", "dur": 0.5}]` |
| `escurecer` | `{"na_palavra": "..."}` (com `ate` opcional): apaga o elemento (metade "antes") |
| `destacar` | `["palavra"]`: pulinho de escala quando a palavra é dita |
| `fixo` | `true`: não segue a câmera |
| `aura` | `true` ou uma cor: brilho com raios girando atrás (`raio_aura`, padrão 210) |
| `emitir` | partículas subindo: `brilhos`, `coracoes`, `estrelas`, `bolhas` (`n_particulas`, `altura_emitir`, `cor_emitir`) |
| `poeira` | `false` desliga a poeira de quando o elemento entra com `cair` (que também amassa e volta com mola) |
| `som` | efeito sonoro da entrada (`pop` padrão, `swish` em textos) ou `false` |
| `id` | nome (opcional) |

## Elementos
| tipo | campos | o que é |
|---|---|---|
| `prop` | `prop`, `cor` | objeto flat do catálogo (`props` mostra todos). ~260 px em escala 1 |
| `etiqueta` | `texto`, `estilo` (`amarela`, `vermelha`, `verde`, `escura`, `branca`, `destaque`, `primaria`), `tamanho` (66), `caixa` (`alta`/`normal`) | tag retangular de título/data/lugar |
| `texto` | `texto` ou `linhas`, `tamanho` (96), `cor`, `cor_destaque`, `contorno` (px), `fonte` (`titulo`/`corpo`), `caixa`, `largura` (960, quebra a linha), `alinhar` | texto; `*palavra*` sai na cor de destaque. `entrada: "digitar"` revela letra a letra |
| `numero` | `ate`, `de` (0), `prefixo`, `sufixo`, `casas`, `dur_contagem` (1.2), `tamanho` (180), `legenda` | número contando |
| `chat` | `texto`, `rotulo` ("Você:"), `resposta` (com ✓), `resposta_na_palavra`, `largura`, `dur_digitar` | caixa de mensagem sendo digitada |
| `lista` | `itens` (texto ou `{"texto", "na_palavra"}`), `marcador` (`ponto`, `check`, `x`, `numero`), `cor`, `intervalo` (0.35), `tamanho`, `largura` | itens entrando um a um |
| `relogio` | `de`, `ate` (minutos), `dur_contagem`, `raio`, `digital` (true), `cor` | relógio correndo + horas (dor da demora) |
| `painel` | `largura`, `altura`, `cor`, `raio`, `borda`, `rotulo` (texto ou `{"texto", "estilo"}`), `filhos` | cartão com conteúdo dentro (antes/depois). Filhos sem tempo entram junto |
| `celular` | `largura` (400), `altura` (800), `tela` (cor), `imagem`, `filhos` | celular com conteúdo na tela |
| `grade` | `itens` (`{"cor", "prop", "texto"}`) ou `n`, `colunas`, `largura_card`, `altura_card` | grade de miniaturas (prova: "+40 estilos") |
| `seta` | `direcao` (`baixo`, `cima`, `esquerda`, `direita`), `cor`, `tamanho` | seta quicando |
| `cta` | `titulo`, `subtitulo`, `cor`, `borda`, `seta` (true) | card final de chamada pra ação |
| `linha_tempo` | `marcos` (`{"rotulo", "texto", "prop", "na_palavra"}`), `largura`, `intervalo` | linha com anos/etapas aparecendo |
| `barras` | `itens` (`{"rotulo", "valor", "cor", "na_palavra"}`), `prefixo`, `sufixo`, `maximo` | barras crescendo (comparação) |
| `caminho` | `de` [x, y], `para` [x, y] (relativos ao elemento), `curva`, `prop`, `dur_trajeto`, `tracejado` | rota tracejada com um prop viajando (navio, avião...) |
| `imagem` | `arquivo` (PNG/JPG na pasta do vídeo) ou `"logo": true` (logo da marca), `largura`, `raio` | imagem/foto/logo |
| `forma` | `forma` (`circulo`, `retangulo`), `largura`, `altura`, `cor`, `alfa_forma` | forma de fundo/decoração |

## Cores do tema
`fundo`, `texto`, `destaque`, `primaria`, `amarela`, `vermelha`, `verde`, `azul`, `escura`, `branca`, `painel`,
`suave`, `rosa`, `menta`, `creme`, `noite` — ou qualquer hex `#rrggbb`. A marca troca essas cores.
