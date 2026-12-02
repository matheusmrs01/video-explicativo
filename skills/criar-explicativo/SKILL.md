---
name: criar-explicativo
description: Cria vídeos explicativos e propagandas animados em 2D flat, verticais (Reels/TikTok/Shorts, 1080x1920), sem depender de personagem — narração por IA da ElevenLabs, legendas palavra a palavra e a tela montada com elementos animados (props, etiquetas, textos, números, chat, checklist, painéis de antes/depois, celular, grade, linha do tempo, CTA). Escreve o roteiro em beats, planeja o que aparece em cada palavra, gera quadros de teste e renderiza o MP4. Use quando o usuário pedir um vídeo explicativo, um vídeo sobre um tema histórico ou curiosidade, uma propaganda/anúncio animado de uma marca ou produto, ou "faz um vídeo explicando X".
---

# Criar vídeo explicativo

Um vídeo é `videos/<slug>/video.json` no projeto do usuário. O motor gera `videos/<slug>/saida/<slug>.mp4`.
Exemplos completos no plugin: `videos/demo-ideia/` (explicativo) e `videos/demo-propaganda/` (anúncio com marca).
Leia `referencia.md` (nesta pasta) para todos os campos e elementos.

## Como rodar os comandos
Da pasta do projeto do usuário: `python "${CLAUDE_PLUGIN_ROOT}/estudio/cli.py" <comando>` (dentro do repositório:
`python -m estudio.cli <comando>`). Comandos: `listar`, `props`, `quadros <slug> [t1,t2]`, `custo <slug>`,
`render <slug> [--sem-voz]`, `vozes`, `voz-teste`. Precisa de `pycairo numpy pillow` e `ffmpeg`.

## Passo a passo
1. **Briefing.** Pergunte só o que faltar: tema (ou produto/marca), público, objetivo (seguir, salvar, comprar,
   clicar no link) e duração (padrão 30–45 s). Se for propaganda, qual marca: se não existir em `marcas/`, use a
   skill **criar-marca** antes.
2. **Molde do roteiro** (escolha um e diga qual):
   - **Histórico:** gancho (fato surpreendente) → contexto → virada → consequência → fecho/CTA.
   - **Curiosidade:** pergunta → resposta surpreendente → por quê (2–3 beats) → fecho.
   - **Passo a passo:** promessa → passo 1, 2, 3 → resultado → CTA.
   - **Propaganda:** dor (como é hoje, demorado/caro) → solução (com a marca) → prova (números, exemplos) →
     pra quem é → oferta/CTA.
3. **Roteiro em beats.** Frases curtas (até ~12 palavras), uma ideia por frase, linguagem falada. Fala 1 é o
   gancho. Mostre o roteiro numerado e ajuste com o usuário antes de seguir. Em tema histórico, só afirme o que
   tem certeza; se um número/data for incerto, diga isso ao usuário.
4. **Plano visual** — mostre uma tabela antes do JSON:
   | beat | fundo | o que entra (e em qual palavra) | movimento/efeito | destaque na legenda |
   Regras do estúdio (são o que deixa o vídeo bom):
   - **A tela muda a cada 2–3 s.** Toda frase traz algo novo: um prop que entra, uma etiqueta, um número
     contando, um item de lista, um movimento (`mover`), um zoom de câmera.
   - **Tudo preso a palavras** (`na_palavra`), nunca a segundos soltos: a voz real muda o tempo.
   - **Uma ideia visual por frase**, com um objeto concreto (rei → `coroa`, dinheiro → `saco_dinheiro`,
     viagem → `navio` num `caminho`, demora → `relogio`, crescimento → `grafico`/`foguete`).
     Falta o objeto? Use a skill **criar-prop**. Veja os existentes com `props`.
   - **Etiquetas**: amarela pra data/título, vermelha pra lugar/problema, verde pra solução.
   - **Antes/depois** = dois `painel` na mesma cena (várias `falas`): o "antes" encolhe pro alto com `mover` e
     `escurecer` na palavra da virada; o "depois" entra por baixo.
   - Títulos e etiquetas no alto (y 200–450), conteúdo no meio (600–1300), legenda embaixo (y ~1500).
     Nada importante atrás da legenda.
   - **Um efeito forte por cena** no máximo (flash, confete, zoom_punch, impacto). `destaques` pinta as
     palavras-chave da legenda.
   - **Vida nos objetos**: o objeto principal de cada cena ganha `aura` (raios atrás) e/ou `emitir` (partículas);
     coisas que "chegam" entram com `cair` (amassa e levanta poeira); fundos com `particulas`; um `camera` por cena.
   - **Música**: tema leve → `"trilha": "auto"`; tema sério, fé, reflexão → `"trilha": "reflexiva"` com
     `"volume_sons": 0.6`.
   - Final: `cta` (seguir, salvar, link) — propaganda sempre termina com a oferta da marca.
4b. **Capa** — proponha junto com o plano: título curto e forte (até ~5 palavras, `*palavra*` em destaque),
   o objeto principal do vídeo com `aura`, etiqueta com o tema/autor/marca e um subtítulo com a promessa.
5. **Escrever o `video.json`** (formato em `referencia.md`). As palavras de `na_palavra` precisam estar nas
   falas da mesma cena (`"palavra#2"` = segunda vez).
6. **Quadros de teste**: `quadros <slug>` e `capa <slug>` (não gasta crédito; tempos estimados se a voz não existir).
   **Olhe a imagem**: elemento cortado, texto pequeno demais, coisa atrás da legenda, cena vazia → corrija.
   Use tempos específicos pra conferir um momento (`quadros <slug> 3.2,4.0`). Mostre a grade ao usuário.
7. **Voz.** `custo <slug>` mostra quantos créditos da ElevenLabs faltam (cada fala fica em cache; editar uma
   fala só paga ela). **Informe o custo e confirme antes do render.** Voz: `voz` no video.json > `voz` da marca >
   padrão **Lendario Midias sociais** (`4za2kOXGgUd57HRSQ1fn`). Chave em `ELEVENLABS_API_KEY` ou no `.env` do
   projeto (nunca peça a chave no chat). Sem chave, o vídeo sai sem voz com tempos estimados — avise.
8. **Render**: `render <slug>` (ou `--sem-voz`). Extraia 4–6 quadros do MP4 com ffmpeg e confira antes de
   entregar. Entregue o caminho do MP4 e da `saida/capa.png` (a capa já vai embutida no MP4).

## Ajustes comuns
- "Ficou vazio/parado": mais elementos entrando nas palavras, `mover`, `idle`, `camera` com zoom no objeto.
- "Muito rápido/lento": `pausa_antes`, `pausa_entre` (entre falas), `pausa_depois`, `duracao_min` na cena.
- "Texto pequeno": `tamanho` no elemento ou `escala`.
- Música: `"trilha": "nenhuma"` tira, caminho de MP3 usa a sua, `volume_trilha` (padrão 0.45). `"sons": false`
  tira os efeitos sonoros automáticos.
- Legenda: `tema.legenda` (caixa alta/baixa, cores, tamanho, y) ou `"legenda": false` na cena.
