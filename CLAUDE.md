# video-explicativo

Estúdio de vídeos explicativos e propagandas em 2D flat (plugin do Claude Code). Responder em português (Brasil).
Irmão do `../animacao-com-personagem`: o motor de voz, legenda, som e efeitos foi copiado de lá
(`base.py`, `voz.py`, `fala.py`, `som.py`, `efeitos.py`). Se corrigir algo nesses arquivos, avalie levar a
correção pro outro plugin também.

## Arquitetura
- Tudo é dirigido por JSON: `videos/<slug>/video.json`, `marcas/<id>/marca.json`, props do usuário em
  `props/<id>/prop.py`.
- `video.py`: linha do tempo pela voz (cena = várias `falas`), fundo, câmera, legenda, transição, render.
- `elementos.py`: os tipos de elemento (`@tipo`), animação de entrada/saída, idle, `mover`, `escurecer`,
  `destacar`, filhos (painel/celular com coordenadas relativas ao pai) e os sons de cada entrada.
- `props.py`: catálogo de objetos flat (`@prop`), com movimento interno por `t`.
- `tema.py`: cores/fontes/legenda; a marca e o `tema` do vídeo sobrescrevem o padrão.
- `tempo.py`: `na_palavra` (com `#n` pra n-ésima vez), `em`, `atraso`, `ate`, `dur`.
- `som.py`: só `pistas()` é diferente do outro plugin.

## Regras do estúdio
Só flat, só 9:16, sem mapa (se precisar de mapa, vira outro plugin). Tela muda a cada 2–3 s; tudo preso a
palavras; quadros de teste antes do render; mostrar custo de voz antes de gerar. Subir a versão no
`plugin.json` a cada mudança publicada (senão `claude plugin update` não vê).

## Testes rápidos
```
python -m estudio.cli quadros demo-ideia
python -m estudio.cli quadros demo-propaganda
python -m estudio.cli props
python -m estudio.cli marca relampago
```
No ffmpeg: sempre `-nostdin`; converter áudio pra AAC antes de juntar com `-c copy`.
