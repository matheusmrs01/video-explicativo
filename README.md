# video-explicativo

Plugin do [Claude Code](https://claude.com/claude-code) para criar **vídeos explicativos e propagandas animados
em 2D flat**, no formato vertical (Reels, TikTok, Shorts — 1080x1920). Tudo é feito em código: você conta o
tema ou a marca, o Claude escreve o roteiro, decide o que aparece em cada palavra da narração, gera a voz com
IA (ElevenLabs) e renderiza o MP4 com legenda palavra a palavra, trilha e efeitos sonoros.

| explicativo | propaganda (marca fictícia) |
|---|---|
| ![demo explicativo](docs/demo-ideia.gif) | ![demo propaganda](docs/demo-propaganda.gif) |

Não precisa de personagem: quem conduz é a narração, e a tela vai sendo montada com objetos, etiquetas, números,
listas, painéis de antes/depois, chat, celular, linha do tempo e chamada pra ação. É o projeto irmão do
[animacao-com-personagem](https://github.com/matheusmrs01/animacao-com-personagem), com o mesmo motor de voz,
legenda e som.

---

## Sumário
1. [O que ele faz](#o-que-ele-faz)
2. [Instalação](#instalação)
3. [Configurar a voz (ElevenLabs)](#configurar-a-voz-elevenlabs)
4. [Como usar](#como-usar)
5. [Passo a passo de um vídeo](#passo-a-passo-de-um-vídeo)
6. [Marcas (propagandas)](#marcas-propagandas)
7. [Props (objetos)](#props-objetos)
8. [Capa](#capa)
9. [Voz, música e som](#voz-música-e-som)
10. [Comandos](#comandos)
11. [O arquivo video.json](#o-arquivo-videojson)
12. [Problemas comuns](#problemas-comuns)
13. [Estrutura do projeto](#estrutura-do-projeto)

---

## O que ele faz
- **Roteiro em beats**: frases curtas, uma ideia por frase, a partir de moldes prontos — *histórico*,
  *curiosidade*, *passo a passo* e *propaganda* (dor → solução → prova → pra quem é → oferta).
- **Tudo preso à fala**: cada objeto, etiqueta, movimento de câmera ou efeito entra numa palavra da narração.
  Se a voz mudar de ritmo, o vídeo acompanha sozinho.
- **Tela sempre viva**: objetos flutuam e respiram, caem com peso e levantam poeira, têm aura de luz e soltam
  partículas; fundos com raios, pontos ou partículas; câmera com zoom; transições entre cenas.
- **17 tipos de elemento** e **35 props** desenhados em código, no mesmo estilo.
- **Voz por IA** com cache (editar uma frase só paga aquela frase), **legendas palavra a palavra** com
  destaque nas palavras-chave, **trilha gerada no código** (alegre ou reflexiva, sem direitos autorais) e
  **efeitos sonoros automáticos**, com mixagem que deixa a voz sempre na frente.
- **Capa pronta pras redes** (`capa.png`, também embutida no MP4 como miniatura).
- **Quadros de teste** antes do render, pra revisar sem gastar crédito.

## Instalação

### 1. Requisitos
- **Python 3.10 ou mais novo**
- **ffmpeg** no PATH
  - Windows: `winget install Gyan.FFmpeg`
  - macOS: `brew install ffmpeg`
  - Linux: `sudo apt install ffmpeg`
- Bibliotecas Python:
  ```
  pip install pycairo numpy pillow
  ```
  (no Linux, o pycairo pode pedir `sudo apt install libcairo2-dev pkg-config python3-dev` antes)
- Opcional: as fontes gratuitas **Archivo Black** e **Poppins** (Google Fonts). Sem elas, o estúdio usa
  Segoe UI (Windows) ou DejaVu Sans.

### 2. Instalar o plugin no Claude Code
```
claude plugin marketplace add matheusmrs01/video-explicativo
claude plugin install video-explicativo@video-explicativo
```
Reinicie o Claude Code depois de instalar. Para atualizar no futuro:
```
claude plugin marketplace update video-explicativo
claude plugin update video-explicativo@video-explicativo
```

## Configurar a voz (ElevenLabs)
1. Crie uma conta em [elevenlabs.io](https://elevenlabs.io) e gere uma chave de API
   (precisa da permissão de *text to speech*; *voices read* ajuda a listar as vozes).
2. Na pasta do seu projeto, crie um arquivo `.env`:
   ```
   ELEVENLABS_API_KEY=sua_chave_aqui
   ```
   (ou crie a variável de ambiente `ELEVENLABS_API_KEY`). **Nunca** coloque a chave no chat nem em outros arquivos.
3. Sem chave, tudo funciona do mesmo jeito, mas o vídeo sai sem voz e com os tempos estimados.

Cada caractere narrado gasta 1 crédito. Antes de gerar, o Claude sempre mostra quantos créditos faltam.

## Como usar
Crie uma pasta vazia para os seus vídeos, abra o Claude Code nela e peça em português. Exemplos:

- "Faz um vídeo explicativo de 45 segundos sobre como surgiu o dinheiro"
- "Quero um vídeo curto explicando esse texto, de forma dinâmica: (cola o texto)"
- "Cria a marca da minha padaria (cores laranja e marrom) e faz uma propaganda de 30 segundos"
- "Desenha um prop de xícara de café pra usar nos vídeos"

As skills são chamadas sozinhas:

| skill | quando entra |
|---|---|
| **criar-explicativo** | qualquer pedido de vídeo explicativo, curiosidade, tema histórico ou propaganda |
| **criar-prop** | falta um objeto no catálogo (ou você pede um desenho novo) |
| **criar-marca** | propaganda de uma marca que ainda não foi cadastrada |

Os arquivos ficam no seu projeto:
```
seu-projeto/
├── .env                     ← chave da ElevenLabs
├── videos/<nome>/
│   ├── video.json           ← roteiro + o que aparece em cada palavra
│   ├── teste/quadros.png    ← quadros de teste
│   └── saida/               ← <nome>.mp4 (vídeo final) + capa.png / capa.jpg
├── marcas/<id>/marca.json   ← cores, fontes, logo e voz de cada marca
├── props/<id>/prop.py       ← objetos que você criou
└── cache/                   ← vozes já geradas (não apague se quiser reaproveitar)
```

## Passo a passo de um vídeo
O Claude segue sempre o mesmo caminho e para pra você aprovar nos pontos importantes:

1. **Briefing** — tema, público, objetivo e duração (padrão 30–45 s, máximo que você pedir).
2. **Roteiro** — escolhe o molde e escreve as falas. *Você aprova ou ajusta.*
3. **Plano visual** — uma tabela com o que entra em cada frase. *Você aprova.*
4. **Props e marca** que faltarem são criados.
5. **Quadros de teste e capa** — uma grade de imagens do vídeo e a capa, sem gastar crédito.
6. **Render sem voz** (opcional) pra ver o movimento e o ritmo.
7. **Custo da voz** — mostra os créditos. *Você confirma.*
8. **Render final** com voz, conferido quadro a quadro antes de entregar.

Depois é só pedir ajustes em linguagem normal: "a música tá alta", "deixa a voz mais calma", "coloca mais
movimento na cena do coração", "troca a frase 3". Só as falas alteradas gastam crédito de novo.

## Marcas (propagandas)
Uma marca guarda a identidade visual e o tom:

```json
{
  "nome": "Padaria Exemplo",
  "cores": {"primaria": "#c8762b", "destaque": "#ffb703", "fundo": "#fff4e6", "escura": "#2b1d12"},
  "logo": "logo.png",
  "voz": null,
  "ajustes_voz": {"stability": 0.6, "style": 0.1},
  "cta": "Peça já",
  "legenda": {"caixa": "baixa", "cor": "amarela"}
}
```
Com `"marca": "<id>"` no vídeo, todos os elementos passam a usar essas cores, a fonte, a voz e a legenda da
marca. `python …/cli.py marca <id>` gera uma amostra pra conferir. Veja a marca fictícia de exemplo em
[`marcas/relampago`](marcas/relampago/marca.json).

## Props (objetos)
![catálogo de props](docs/props.png)

Para criar um novo, peça ao Claude (skill **criar-prop**) ou escreva `props/<id>/prop.py`:
```python
from estudio.base import fill_out, rrect, darker
from estudio.props import prop

@prop('xicara', '#e8453c')
def xicara(c, t, cor):          # c = contexto do pycairo, t = segundos (pra animar), cor = cor principal
    rrect(c, -80, -40, 160, 130, 30); fill_out(c, cor)
```
Regras do estilo: cores chapadas, sem contorno, volume só com um tom mais escuro, a sombra suave do estúdio
(`fill_out`) e algum movimento próprio usando `t`.

## Capa
Cada vídeo ganha uma capa 1080x1920 em `saida/capa.png` (e `.jpg`): suba ela como capa no Instagram, TikTok ou
Shorts. Ela também vai embutida no MP4, então aparece como miniatura no computador e no WhatsApp. Se o vídeo não
tiver uma capa desenhada, o estúdio usa o fim da primeira cena. Exemplo:
```json
"capa": {
  "etiqueta": "Você sabia?",
  "elementos": [{"tipo": "prop", "prop": "coroa", "y": 800, "escala": 2.2, "aura": true}],
  "titulo": ["o rei que", "*nunca* reinou"],
  "subtitulo": "a história em 1 minuto"
}
```

## Voz, música e som
- **Voz padrão**: "Lendario Midias sociais" (animada, boa pra redes sociais). Para temas sérios ou reflexivos,
  use uma voz mais calma — por exemplo a **Leo Antonio – Welcoming & Serene** (`EbiSUflQjzm4g7S895SC`, da
  biblioteca da ElevenLabs) — e `"ajustes_voz": {"stability": 0.6, "style": 0.1}`.
  Mais `stability` e menos `style` = fala mais tranquila, sem exagerar nas ênfases.
- **Trilha**: `"auto"` (lo-fi alegre, padrão), `"reflexiva"` (piano e pad calmos, sem bateria), `"nenhuma"`
  ou o caminho de um MP3/WAV seu. A trilha abaixa sozinha quando a voz fala.
- **Volumes**: a voz é sempre normalizada; ajuste `volume_trilha` (padrão 0.45) e `volume_sons` (padrão 1.0).
  `"sons": false` tira os efeitos.

## Comandos
O Claude roda tudo por você, mas dá pra usar direto (na pasta do seu projeto):
```
python "<pasta do plugin>/estudio/cli.py" <comando>
```
| comando | o que faz |
|---|---|
| `listar` | props, elementos, marcas, vídeos, efeitos, cores |
| `props [saida.png]` | folha com todos os props |
| `prop <nome>` | preview (PNG + MP4) de um prop |
| `marca <id>` | amostra da marca aplicada |
| `quadros <video> [t1,t2,…]` | quadros de teste (não gasta crédito) |
| `capa <video>` | gera a capa (`saida/capa.png` e `capa.jpg`) |
| `custo <video>` | créditos de voz que ainda faltam gerar |
| `render <video> [--sem-voz]` | gera o MP4 |
| `vozes` | vozes da sua conta ElevenLabs |
| `voz-teste <voice_id> "<frase>" ['{"stability":0.6}']` | testa uma voz (gasta só a frase) |

## O arquivo video.json
Um vídeo é uma lista de cenas; cada cena tem falas, um fundo e elementos que entram nas palavras:
```json
{
  "titulo": "Exemplo",
  "trilha": "reflexiva",
  "cenas": [
    {
      "id": "gancho",
      "fundo": {"cor": "noite", "padrao": "raios", "particulas": "brilhos"},
      "falas": ["Todo rei já foi criança um dia."],
      "elementos": [
        {"tipo": "etiqueta", "texto": "você sabia?", "estilo": "amarela", "y": "topo"},
        {"tipo": "prop", "prop": "coroa", "y": 800, "escala": 2, "na_palavra": "rei",
         "entrada": "cair", "aura": true, "emitir": "brilhos"}
      ],
      "destaques": ["rei"]
    }
  ]
}
```
Elementos: `prop`, `etiqueta`, `texto`, `numero`, `chat`, `lista`, `relogio`, `painel`, `celular`, `grade`,
`seta`, `cta`, `linha_tempo`, `barras`, `caminho`, `imagem`, `forma`. A referência completa (todos os campos,
animações, efeitos e cores) está em
[skills/criar-explicativo/referencia.md](skills/criar-explicativo/referencia.md), e há dois exemplos completos
em [`videos/demo-ideia`](videos/demo-ideia/video.json) e [`videos/demo-propaganda`](videos/demo-propaganda/video.json).

## Problemas comuns
| problema | o que fazer |
|---|---|
| `No module named 'cairo'` | `pip install pycairo` (no Linux, instale antes `libcairo2-dev`) |
| `ffmpeg` não encontrado | instale o ffmpeg e reabra o terminal |
| Vídeo saiu sem voz | falta a `ELEVENLABS_API_KEY` no `.env` da pasta do projeto |
| `ElevenLabs respondeu 401` | chave errada ou sem a permissão de *text to speech* |
| A ElevenLabs demorou / caiu | rode de novo: o que já foi gerado fica no cache e não é cobrado outra vez |
| Voz gritando nas ênfases | use uma voz mais calma e/ou `"ajustes_voz": {"stability": 0.6, "style": 0.1}` |
| Texto pequeno ou cortado | peça pra aumentar, ou ajuste `tamanho`/`escala` no elemento |
| Fonte diferente da esperada | instale Archivo Black e Poppins, ou defina a fonte na marca |

## Estrutura do projeto
```
video-explicativo/
├── .claude-plugin/        plugin.json e marketplace.json
├── skills/                criar-explicativo (+ referencia.md), criar-prop, criar-marca
├── estudio/               o motor
│   ├── video.py           linha do tempo pela voz, fundo, câmera, legenda, transições, render
│   ├── elementos.py       os 17 elementos, animações, aura, partículas
│   ├── props.py           catálogo de objetos flat
│   ├── tema.py            cores, fontes e legenda (padrão + marca)
│   ├── tempo.py           "na_palavra", "em", "ate"...
│   ├── voz.py             ElevenLabs com cache
│   ├── som.py             trilhas, efeitos sonoros e mixagem
│   ├── fala.py, efeitos.py, base.py
│   └── cli.py             linha de comando
├── marcas/relampago/      marca fictícia de exemplo
├── videos/                vídeos de demonstração
└── docs/                  imagens do README
```

## Licença
[MIT](LICENSE) — use, modifique e compartilhe à vontade.
