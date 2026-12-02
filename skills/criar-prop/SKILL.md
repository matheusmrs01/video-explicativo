---
name: criar-prop
description: Desenha um prop (objeto/ícone) novo em código, no estilo flat do estúdio, com movimento próprio, para usar nos vídeos explicativos e propagandas (ex. pirâmide, avião, xícara de café, produto de uma marca). Use quando o usuário pedir um objeto/ícone/desenho novo para o vídeo, ou quando a skill criar-explicativo precisar de um objeto que não existe no catálogo.
---

# Criar prop

Um prop é uma função Python que desenha com pycairo, centrada em (0, 0), cabendo em ~260x260. Fica em
`props/<id>/prop.py` no projeto do usuário e é carregado sozinho.

## Antes
- Rode `python "${CLAUDE_PLUGIN_ROOT}/estudio/cli.py" props` e olhe `cache/props.png`: talvez já exista algo
  que sirva, e o novo precisa combinar com esses.
- Leia `${CLAUDE_PLUGIN_ROOT}/estudio/props.py` pra copiar o jeito de desenhar (ajudantes e paleta).

## Regras do estilo (não misture estilos)
- **Flat**: cores chapadas, sem contorno preto, sem degradê, sem textura. Volume só com um tom mais escuro
  (`darker(cor, .85)`) num lado/face.
- Sombra suave do estúdio: use `fill_out(c, cor)` (já desenha a sombra) nas formas principais.
- Formas simples e arredondadas (`rrect`, `ellipse`, `smooth`, `poly`), leitura instantânea num celular.
- Paleta do catálogo: ouro `#ffc928`, vermelho `#e8453c`, azul `#3f6ae0`, verde `#1f9d55`, marrom `#a8673a`,
  cinza `#c9ced8`, creme `#fbf3df`, tinta `#1d1a33`.
- **Movimento próprio** sutil usando `t` (segundos): chama tremendo, ponteiro girando, fumaça, brilho pulsando,
  bandeira balançando. Nada que mude a silhueta demais.
- Aceite `cor` como cor principal (o vídeo pode trocar), com padrão no `@prop('id', '#hex')`.

## Modelo
```python
import math
from estudio.base import hexc, darker, rrect, ellipse, smooth, poly, fill_out, line, text, WHITE, INK
from estudio.props import prop

@prop('xicara', '#e8453c')
def xicara(c, t, cor):
    rrect(c, -80, -40, 160, 130, 30); fill_out(c, cor)                       # corpo
    c.new_sub_path(); c.arc(95, 20, 34, -1.4, 1.4)                          # alça
    c.set_source_rgb(*darker(cor, .85)); c.set_line_width(18); c.stroke()
    for i in range(3):                                                      # vapor subindo
        k = (t * .7 + i / 3) % 1
        ellipse(c, -30 + i * 30, -70 - 60 * k, 10 + 8 * k, 10 + 8 * k); c.set_source_rgba(1, 1, 1, .7 * (1 - k)); c.fill()
```
(o motor põe a pasta do plugin no caminho, então `from estudio...` funciona.)

## Passo a passo
1. Entenda o objeto (e, se for produto de marca, as cores da marca).
2. Escreva `props/<id>/prop.py` (id em minúsculas, sem acento, `_` no lugar de espaço).
3. `python "${CLAUDE_PLUGIN_ROOT}/estudio/cli.py" prop <id>` → `props/<id>/preview.png` + `preview.mp4`.
   **Olhe o PNG**: proporção, sombra, se lê de longe, se combina com a folha de props. Ajuste até ficar bom.
4. Mostre o preview ao usuário. Se ele quiser variações, faça 2–3 versões (ids diferentes) e mostre lado a lado
   com `props`.
