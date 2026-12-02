"""Elementos de cena: tudo que aparece na tela é um elemento com posição, tempo de entrada/saída,
animação de entrada, movimento parado (idle) e, se quiser, movimentos extras presos a palavras.

Campos comuns (todos opcionais, menos "tipo"):
  x, y            número (1080x1920) ou nome: x esquerda|centro|direita, y topo|alto|meio|baixo|rodape
                  (dentro de painel/celular: deslocamento a partir do centro do pai, padrão 0, 0)
  escala, rot     tamanho e rotação (graus)
  em / na_palavra / atraso      quando entra            ate / dur      quando sai
  entrada         pop (padrão) | cair | subir | esquerda | direita | fade | crescer | digitar | nenhuma
  idle            flutuar | balancar | pulsar | girar | nenhum   (padrão: flutuar nos props, nenhum no resto)
  mover           [{"x":..,"y":..,"escala":..,"alfa":..,"rot":..,"na_palavra":..,"dur":0.5}]  (vai até lá)
  escurecer       {"na_palavra": "..."} (opcional "ate")  -> fica apagado (como a metade "sem" do antes/depois)
  destacar        ["palavra", ...] -> dá um pulinho de escala em cada palavra
  fixo            true = não segue a câmera
  som             nome do efeito sonoro de entrada (padrão "pop") ou false
"""
import math, os, functools, zlib, json, random
import cairo
from .base import (W, H, rrect, ellipse, poly, line, text, text_w, check_mark, lerp, eio, eout, ease_out_back,
                   clamp01, darker, WHITE, INK)
from . import tempo as T, props as P

POS_X = {'esquerda': 270, 'centro': 540, 'direita': 810}
POS_Y = {'topo': 260, 'alto': 560, 'meio': 900, 'baixo': 1250, 'rodape': 1640}
D_ENTRADA, D_SAIDA = .35, .25

def px(v, eixo, local=False):
    if local: return float(v or 0)
    if v is None: return W / 2 if eixo == 'x' else H / 2
    if isinstance(v, str): return (POS_X if eixo == 'x' else POS_Y)[v]
    return float(v)

class Ctx:
    """o que o elemento precisa saber: tempo, cena, tema e a pasta do vídeo"""
    def __init__(self, cena, lt, gt, tema, pasta):
        self.cena, self.lt, self.gt, self.tema, self.pasta = cena, lt, gt, tema, pasta
    def t0(self, it, padrao=0.0): return T.inicio(self.cena, it, padrao)
    def t1(self, it, t0): return T.fim(self.cena, it, t0)
    def tref(self, ref, padrao=None): return T.t_de(self.cena, ref, padrao)
    def cor(self, v, padrao='texto'): return self.tema.cor(v, padrao)

# ---------------- ajudantes de texto ----------------
def quebrar(c, s, size, font, maxw):
    linhas, cur = [], ''
    for w in s.split():
        tt = (cur + ' ' + w).strip()
        if cur and text_w(c, tt, size, font) > maxw: linhas.append(cur); cur = w
        else: cur = tt
    if cur: linhas.append(cur)
    return linhas or ['']

def segmentos(linha):
    """'o *rei* caiu' -> [('o ', False), ('rei', True), (' caiu', False)]"""
    out, dest = [], False
    for k, parte in enumerate(linha.split('*')):
        if parte: out.append((parte, k % 2 == 1))
    return out

def texto_rico(c, linha, x, y, size, cor, cor_dest, font, stroke=0, scol=INK, anchor='c'):
    segs = segmentos(linha)
    ws = [text_w(c, s, size, font) for s, _ in segs]; total = sum(ws)
    x0 = x - total / 2 if anchor == 'c' else x if anchor == 'l' else x - total
    for (s, d), w in zip(segs, ws):
        lead = text_w(c, ' ' * (len(s) - len(s.lstrip(' '))), size, font) if s.startswith(' ') else 0
        if s.strip(): text(c, s.strip(' '), x0 + lead, y, size, cor_dest if d else cor, stroke=stroke, anchor='l', font=font, scol=scol)
        x0 += w
    return total

def pilula(c, s, size, font, fundo, cor_txt, pad=(28, 16), raio=14, sombra=True):
    tw = text_w(c, s, size, font); w, h = tw + pad[0] * 2, size * 1.05 + pad[1] * 2
    if sombra:
        rrect(c, -w / 2, -h / 2 + 7, w, h, raio); c.set_source_rgba(0, 0, 0, .18); c.fill()
    rrect(c, -w / 2, -h / 2, w, h, raio); c.set_source_rgb(*fundo); c.fill()
    text(c, s, 0, 2, size, cor_txt, font=font)
    return w, h

ESTILOS_ETIQUETA = {'amarela': ('amarela', 'escura'), 'vermelha': ('vermelha', 'branca'), 'verde': ('verde', 'branca'),
                    'escura': ('escura', 'branca'), 'branca': ('branca', 'escura'), 'destaque': ('destaque', 'branca'),
                    'primaria': ('primaria', 'branca')}

@functools.lru_cache(64)
def carregar_imagem(caminho):
    from PIL import Image
    im = Image.open(caminho).convert('RGBA'); w, h = im.size
    r, g, b, a = im.split()
    from PIL import Image as I
    bgra = I.merge('RGBA', (b, g, r, a))
    # cairo usa alfa pré-multiplicado
    import numpy as np
    arr = np.array(bgra, dtype=np.float32); arr[..., :3] *= arr[..., 3:4] / 255
    buf = bytearray(arr.astype(np.uint8).tobytes())
    s = cairo.ImageSurface.create_for_data(buf, cairo.FORMAT_ARGB32, w, h, w * 4)
    return s, w, h, buf

def achar_arquivo(ctx, arq):
    for base in (ctx.pasta, os.getcwd()):
        p = arq if os.path.isabs(arq) else os.path.join(base, arq)
        if os.path.exists(p): return p
    raise FileNotFoundError(f"não achei a imagem '{arq}' (procurei na pasta do vídeo e no projeto)")

# ---------------- desenhistas (desenham centrados em 0,0) ----------------
DESENHOS = {}
def tipo(nome, idle='nenhum'):
    def reg(f): DESENHOS[nome] = (f, idle); return f
    return reg

@tipo('prop', idle='flutuar')
def d_prop(c, el, ctx, k):
    P.desenhar(c, el['prop'], ctx.gt + el.get('fase', 0), ctx.cor(el['cor']) if el.get('cor') else None)

@tipo('etiqueta', idle='vivo')
def d_etiqueta(c, el, ctx, k):
    fundo, txt = ESTILOS_ETIQUETA.get(el.get('estilo', 'amarela'), ('amarela', 'escura'))
    s = el['texto']; s = s.upper() if el.get('caixa', 'alta') == 'alta' else s
    pilula(c, s, el.get('tamanho', 66), ctx.tema.fonte_titulo, ctx.cor(el.get('cor', fundo)), ctx.cor(el.get('cor_texto', txt)),
           raio=el.get('raio', 14))

@tipo('texto', idle='respirar')
def d_texto(c, el, ctx, k):
    font = ctx.tema.fonte_titulo if el.get('fonte', 'titulo') == 'titulo' else ctx.tema.fonte_corpo
    size = el.get('tamanho', 96); linhas = el.get('linhas') or [el.get('texto', '')]
    if el.get('caixa') == 'alta': linhas = [l.upper() for l in linhas]
    if el.get('caixa') == 'baixa': linhas = [l.lower() for l in linhas]
    maxw = el.get('largura', 960)
    if 'linhas' not in el and text_w(c, linhas[0].replace('*', ''), size, font) > maxw:   # texto corrido: quebra em linhas
        linhas, aberto = [], False
        for l in quebrar(c, el.get('texto', ''), size, font, maxw):
            l2 = ('*' if aberto else '') + l
            aberto = l2.count('*') % 2 == 1
            linhas.append(l2 + ('*' if aberto else ''))
        if el.get('caixa') == 'alta': linhas = [l.upper() for l in linhas]
        if el.get('caixa') == 'baixa': linhas = [l.lower() for l in linhas]
    lw = max(text_w(c, l.replace('*', ''), size, font) for l in linhas)
    if lw > maxw: size *= maxw / lw
    if el.get('entrada') == 'digitar':                     # revela letra a letra
        total = sum(len(l.replace('*', '')) for l in linhas); n = int(total * clamp01(k / el.get('dur_digitar', .03 * total)))
        out = []
        for l in linhas:
            vis, cnt = '', 0
            for ch in l:
                if ch == '*': vis += ch; continue
                if n <= 0: break
                vis += ch; n -= 1
            if vis.count('*') % 2: vis += '*'
            out.append(vis)
        linhas = out
    esp = size * el.get('entrelinha', 1.15); y0 = -esp * (len(linhas) - 1) / 2
    for i, l in enumerate(linhas):
        texto_rico(c, l, 0, y0 + i * esp, size, ctx.cor(el.get('cor', 'texto')), ctx.cor(el.get('cor_destaque', 'destaque')),
                   font, stroke=el.get('contorno', 0), scol=ctx.cor(el.get('cor_contorno', 'escura')), anchor=el.get('alinhar', 'c'))

def _fmt_num(v, casas=0, sep='.'):
    s = f"{v:,.{casas}f}"
    return s.replace(',', '§').replace('.', ',').replace('§', sep)

@tipo('numero', idle='respirar')
def d_numero(c, el, ctx, k):
    v = lerp(el.get('de', 0), el['ate'], eout(k / el.get('dur_contagem', 1.2)))
    s = el.get('prefixo', '') + _fmt_num(v, el.get('casas', 0)) + el.get('sufixo', '')
    text(c, s, 0, 0, el.get('tamanho', 180), ctx.cor(el.get('cor', 'destaque')), stroke=el.get('contorno', 10),
         font=ctx.tema.fonte_titulo, scol=ctx.cor(el.get('cor_contorno', 'escura')))
    if el.get('legenda'):
        text(c, el['legenda'], 0, el.get('tamanho', 180) * .75, el.get('tamanho', 180) * .3, ctx.cor(el.get('cor_legenda', 'texto')),
             font=ctx.tema.fonte_titulo)

@tipo('chat')
def d_chat(c, el, ctx, k):
    w = el.get('largura', 900); size = el.get('tamanho', 52); fc = ctx.tema.fonte_corpo; ft = ctx.tema.fonte_titulo
    txt = el['texto']; dd = el.get('dur_digitar', .045 * len(txt))
    n = len(txt) if el.get('entrada') == 'nenhuma' else int(len(txt) * clamp01((k - .2) / dd))
    linhas = quebrar(c, txt, size, ft, w - 70)
    rot = el.get('rotulo', 'Você:'); h = 70 + len(linhas) * size * 1.25 + 30
    rrect(c, -w / 2, -h / 2 + 8, w, h, 26); c.set_source_rgba(0, 0, 0, .15); c.fill()
    rrect(c, -w / 2, -h / 2, w, h, 26); c.set_source_rgb(*ctx.cor(el.get('cor', 'branca'))); c.fill()
    text(c, rot, -w / 2 + 34, -h / 2 + 42, size * .58, ctx.cor('texto'), anchor='l', font=fc)
    resto = n; y = -h / 2 + 70 + size * .6
    for l in linhas:
        vis = l[:max(0, resto)]; resto -= len(l) + 1
        if vis: text(c, vis, -w / 2 + 34, y, size, ctx.cor('texto'), anchor='l', font=ft)
        if 0 <= resto + len(l) + 1 <= len(l) and n < len(txt) and int(ctx.gt * 3) % 2 == 0:
            cx = -w / 2 + 34 + (text_w(c, vis, size, ft) if vis else 0) + 6
            c.rectangle(cx, y - size * .45, 5, size * .9); c.set_source_rgb(*ctx.cor('destaque')); c.fill()
        y += size * 1.25
    if el.get('resposta'):
        tr = ctx.tref(el.get('resposta_na_palavra'), None)
        tr = (tr - ctx.t0(el)) if tr is not None else dd + .5
        kr = clamp01((k - tr) / .3)
        if kr > 0:
            c.save(); c.translate(-w / 2 + 40, h / 2 + 50); s = ease_out_back(kr); c.scale(s, s)
            ellipse(c, 0, 0, 26, 26); c.set_source_rgb(*ctx.cor('verde')); c.fill(); check_mark(c, 0, 1, 26)
            text(c, el['resposta'], 44, 0, size * .8, ctx.cor(el.get('cor_resposta', 'verde')), anchor='l', font=ft)
            c.restore()

@tipo('lista')
def d_lista(c, el, ctx, k):
    itens = [i if isinstance(i, dict) else {'texto': i} for i in el['itens']]
    size = el.get('tamanho', 50); w = el.get('largura', 620); hh = size * 1.9; gap = el.get('espaco', 16)
    marc = el.get('marcador', 'ponto'); ft = ctx.tema.fonte_titulo
    y0 = -(len(itens) * (hh + gap) - gap) / 2 + hh / 2
    t_el = ctx.t0(el)
    for i, it in enumerate(itens):
        ti = (ctx.t0(it) - t_el) if ('na_palavra' in it or 'em' in it) else i * el.get('intervalo', .35)
        ki = clamp01((k - ti) / .3)
        if ki <= 0: continue
        c.save(); c.translate(60 * (1 - eout(ki)), y0 + i * (hh + gap))
        a = eout(ki)
        rrect(c, -w / 2, -hh / 2 + 5, w, hh, 14); c.set_source_rgba(0, 0, 0, .1 * a); c.fill()
        rrect(c, -w / 2, -hh / 2, w, hh, 14); c.set_source_rgba(*ctx.cor(it.get('cor_fundo', el.get('cor_fundo', 'branca'))), a); c.fill()
        mx = -w / 2 + 36; cm = ctx.cor(it.get('cor', el.get('cor', 'vermelha')))
        if marc == 'ponto':
            ellipse(c, mx, 0, 9, 9); c.set_source_rgba(*cm, a); c.fill()
        elif marc in ('check', 'x'):
            ellipse(c, mx, 0, 20, 20); c.set_source_rgba(*cm, a); c.fill()
            if marc == 'check': check_mark(c, mx, 1, 20)
            else: line(c, [(mx - 8, -8), (mx + 8, 8)], WHITE, 6); line(c, [(mx - 8, 8), (mx + 8, -8)], WHITE, 6)
        elif marc == 'numero':
            ellipse(c, mx, 0, 22, 22); c.set_source_rgba(*cm, a); c.fill(); text(c, str(i + 1), mx, 1, size * .7, WHITE, font=ft)
        text(c, it['texto'], mx + 36, 2, size, ctx.cor(el.get('cor_texto', 'texto')), anchor='l', font=ft)
        c.restore()

@tipo('relogio')
def d_relogio(c, el, ctx, k):
    m = lerp(el.get('de', 0), el.get('ate', 60), eio(k / el.get('dur_contagem', 2.5)))
    r = el.get('raio', 120)
    ellipse(c, 0, 8, r, r); c.set_source_rgba(0, 0, 0, .15); c.fill()
    ellipse(c, 0, 0, r, r); c.set_source_rgb(*ctx.cor(el.get('cor', 'vermelha'))); c.fill()
    ellipse(c, 0, 0, r * .84, r * .84); c.set_source_rgb(*WHITE); c.fill()
    for i in range(12):
        a = i * math.pi / 6; line(c, [(math.cos(a) * r * .66, math.sin(a) * r * .66), (math.cos(a) * r * .74, math.sin(a) * r * .74)], INK, 5)
    for ang, L, lw in ((m / 720 * 2 * math.pi, .42, 9), (m / 60 * 2 * math.pi, .64, 6)):
        line(c, [(0, 0), (math.sin(ang) * r * L, -math.cos(ang) * r * L)], INK, lw)
    ellipse(c, 0, 0, 9, 9); c.set_source_rgb(*INK); c.fill()
    if el.get('digital', True):
        mm = int(m); s = f"{mm // 60}h{mm % 60:02d}"
        text(c, s, 0, r + 60, r * .45, ctx.cor(el.get('cor', 'vermelha')), stroke=6, font=ctx.tema.fonte_titulo,
             scol=ctx.cor('branca'))

def _filhos(c, el, ctx):
    """filhos sem tempo próprio entram junto com o pai"""
    t_pai = ctx.t0(el)
    for f in el.get('filhos', []):
        desenhar(c, f if ('em' in f or 'na_palavra' in f) else dict(f, em=t_pai), ctx, local=True)

@tipo('painel')
def d_painel(c, el, ctx, k):
    w, h, r = el.get('largura', 900), el.get('altura', 600), el.get('raio', 32)
    if el.get('sombra', True):
        rrect(c, -w / 2, -h / 2 + 12, w, h, r); c.set_source_rgba(0, 0, 0, .14); c.fill()
    rrect(c, -w / 2, -h / 2, w, h, r); c.set_source_rgba(*ctx.cor(el.get('cor', 'painel')), el.get('alfa_fundo', 1)); c.fill()
    if el.get('borda'):
        rrect(c, -w / 2, -h / 2, w, h, r); c.set_source_rgb(*ctx.cor(el['borda'])); c.set_line_width(el.get('espessura', 6)); c.stroke()
    c.save(); rrect(c, -w / 2, -h / 2, w, h, r); c.clip(); _filhos(c, el, ctx); c.restore()
    if el.get('rotulo'):
        rt = el['rotulo'] if isinstance(el['rotulo'], dict) else {'texto': el['rotulo']}
        fundo, txt = ESTILOS_ETIQUETA.get(rt.get('estilo', 'escura'), ('escura', 'branca'))
        size = rt.get('tamanho', 40); tw = text_w(c, rt['texto'].upper(), size, ctx.tema.fonte_titulo)
        c.save(); c.translate(-w / 2 + tw / 2 + 28 + 24, -h / 2)
        pilula(c, rt['texto'].upper(), size, ctx.tema.fonte_titulo, ctx.cor(fundo), ctx.cor(txt), pad=(22, 10), raio=12)
        c.restore()

@tipo('celular')
def d_celular(c, el, ctx, k):
    w, h = el.get('largura', 400), el.get('altura', 800); r = w * .14; b = w * .045
    rrect(c, -w / 2, -h / 2 + 14, w, h, r); c.set_source_rgba(0, 0, 0, .2); c.fill()
    rrect(c, -w / 2, -h / 2, w, h, r); c.set_source_rgb(*ctx.cor(el.get('cor', 'noite'))); c.fill()
    c.save(); rrect(c, -w / 2 + b, -h / 2 + b, w - 2 * b, h - 2 * b, r * .7); c.clip()
    c.set_source_rgb(*ctx.cor(el.get('tela', 'escura'))); c.paint()
    if el.get('imagem'): _imagem(c, el['imagem'], w - 2 * b, ctx, cobrir=(w - 2 * b, h - 2 * b))
    _filhos(c, el, ctx); c.restore()
    rrect(c, -w * .14, -h / 2 + b + 10, w * .28, 22, 11); c.set_source_rgb(*ctx.cor(el.get('cor', 'noite'))); c.fill()

@tipo('grade')
def d_grade(c, el, ctx, k):
    cores = ['vermelha', 'amarela', 'azul', 'verde', 'destaque', 'escura', 'rosa', 'menta']
    props = ['coroa', 'foguete', 'lampada', 'navio', 'trofeu', 'pao', 'castelo', 'grafico', 'coracao', 'livro']
    itens = el.get('itens') or [{'cor': cores[i % len(cores)], 'prop': props[i % len(props)]} for i in range(el.get('n', 10))]
    cols = el.get('colunas', 5); cw, ch = el.get('largura_card', 150), el.get('altura_card', 260); gap = el.get('espaco', 18)
    rows = math.ceil(len(itens) / cols)
    X0 = -(cols * cw + (cols - 1) * gap) / 2 + cw / 2; Y0 = -(rows * ch + (rows - 1) * gap) / 2 + ch / 2
    for i, it in enumerate(itens):
        ki = clamp01((k - i * el.get('intervalo', .07)) / .3)
        if ki <= 0: continue
        c.save(); c.translate(X0 + (i % cols) * (cw + gap), Y0 + (i // cols) * (ch + gap) + 4 * math.sin(ctx.gt * 2 + i))
        s = ease_out_back(ki); c.scale(s, s)
        rrect(c, -cw / 2, -ch / 2 + 6, cw, ch, 14); c.set_source_rgba(0, 0, 0, .18); c.fill()
        rrect(c, -cw / 2, -ch / 2, cw, ch, 14); c.set_source_rgb(*ctx.cor(it.get('cor', 'azul'))); c.fill()
        if it.get('prop'):
            c.save(); c.translate(0, -ch * .08); sc = min(cw, ch) / 330; c.scale(sc, sc)
            P.desenhar(c, it['prop'], ctx.gt + i); c.restore()
        if it.get('texto'): text(c, it['texto'], 0, ch / 2 - 34, cw * .16, WHITE, stroke=4, font=ctx.tema.fonte_titulo)
        c.restore()

@tipo('seta', idle='nenhum')
def d_seta(c, el, ctx, k):
    ang = {'baixo': 0, 'esquerda': math.pi / 2, 'cima': math.pi, 'direita': -math.pi / 2}[el.get('direcao', 'baixo')]
    c.save(); c.rotate(ang); c.translate(0, 16 * abs(math.sin(ctx.gt * 5)))
    s = el.get('tamanho', 70)
    poly(c, [(-s, -s * .6), (s, -s * .6), (0, s * .7)]); c.set_source_rgb(*ctx.cor(el.get('cor', 'amarela'))); c.fill_preserve()
    c.set_source_rgb(*ctx.cor(el.get('cor_contorno', 'escura'))); c.set_line_width(6); c.set_line_join(1); c.stroke()
    c.restore()

@tipo('cta', idle='respirar')
def d_cta(c, el, ctx, k):
    ft = ctx.tema.fonte_titulo; s1, s2 = el.get('tamanho', 82), el.get('tamanho', 82) * .6
    tw = max(text_w(c, el['titulo'], s1, ft), text_w(c, el.get('subtitulo', ''), s2, ft)); w = tw + 90
    h = s1 * 1.2 + (s2 * 1.4 if el.get('subtitulo') else 0) + 60
    rrect(c, -w / 2, -h / 2 + 12, w, h, 22); c.set_source_rgba(0, 0, 0, .22); c.fill()
    rrect(c, -w / 2, -h / 2, w, h, 22); c.set_source_rgb(*ctx.cor(el.get('cor', 'escura'))); c.fill_preserve()
    c.set_source_rgb(*ctx.cor(el.get('borda', 'amarela'))); c.set_line_width(6); c.stroke()
    y1 = -h / 2 + 30 + s1 * .6
    text(c, el['titulo'], 0, y1, s1, ctx.cor(el.get('cor_titulo', 'branca')), font=ft)
    if el.get('subtitulo'): text(c, el['subtitulo'], 0, y1 + s1 * .6 + s2 * .9, s2, ctx.cor(el.get('cor_subtitulo', 'amarela')), font=ft)
    if el.get('seta', True):
        c.save(); c.translate(0, h / 2 + 90); d_seta(c, {'cor': el.get('borda', 'amarela')}, ctx, k); c.restore()

@tipo('linha_tempo')
def d_linha_tempo(c, el, ctx, k):
    marcos = el['marcos']; w = el.get('largura', 900); n = len(marcos); t_el = ctx.t0(el)
    xs = [-w / 2 + w * (i + .5) / n for i in range(n)]
    tis = [(ctx.t0(m) - t_el) if ('na_palavra' in m or 'em' in m) else i * el.get('intervalo', .6) for i, m in enumerate(marcos)]
    alcance = -w / 2
    for i, ti in enumerate(tis):
        if k >= ti: alcance = max(alcance, xs[i])
    prox = next((xs[i] for i, ti in enumerate(tis) if k < ti), None)
    rrect(c, -w / 2, -6, w, 12, 6); c.set_source_rgb(*ctx.cor('suave')); c.fill()
    fim = alcance + (40 if prox is not None else w / 2 - alcance)
    rrect(c, -w / 2, -6, max(12, min(w, fim + w / 2)), 12, 6); c.set_source_rgb(*ctx.cor(el.get('cor', 'destaque'))); c.fill()
    ft = ctx.tema.fonte_titulo
    for i, (m, ti) in enumerate(zip(marcos, tis)):
        ki = clamp01((k - ti) / .3)
        if ki <= 0: continue
        c.save(); c.translate(xs[i], 0); s = ease_out_back(ki)
        c.save(); c.scale(s, s); ellipse(c, 0, 0, 22, 22); c.set_source_rgb(*ctx.cor(el.get('cor', 'destaque'))); c.fill()
        ellipse(c, 0, 0, 10, 10); c.set_source_rgb(*WHITE); c.fill(); c.restore()
        c.save(); c.translate(0, -80 + 20 * (1 - eout(ki)))
        pilula(c, str(m['rotulo']), el.get('tamanho', 46), ft, ctx.cor('amarela'), ctx.cor('escura'), pad=(18, 10), raio=12)
        c.restore()
        if m.get('texto'):
            for j, l in enumerate(quebrar(c, m['texto'], el.get('tamanho', 46) * .7, ft, w / n - 16)):
                text(c, l, 0, 70 + j * el.get('tamanho', 46) * .85, el.get('tamanho', 46) * .7, ctx.cor('texto'), font=ft)
        if m.get('prop'):
            c.save(); c.translate(0, -200); c.scale(.55 * s, .55 * s); P.desenhar(c, m['prop'], ctx.gt + i); c.restore()
        c.restore()

@tipo('barras')
def d_barras(c, el, ctx, k):
    itens = el['itens']; w = el.get('largura', 860); size = el.get('tamanho', 44); hh = el.get('altura_barra', 70)
    gap = size * 1.6; t_el = ctx.t0(el); mx = el.get('maximo') or max(i['valor'] for i in itens); ft = ctx.tema.fonte_titulo
    y0 = -(len(itens) * (hh + gap)) / 2
    for i, it in enumerate(itens):
        ti = (ctx.t0(it) - t_el) if ('na_palavra' in it or 'em' in it) else i * el.get('intervalo', .4)
        ki = eout((k - ti) / .9)
        if k < ti: continue
        y = y0 + i * (hh + gap)
        text(c, it['rotulo'], -w / 2, y + size * .45, size, ctx.cor('texto'), anchor='l', font=ft)
        bw = max(hh, w * it['valor'] / mx * ki)
        rrect(c, -w / 2, y + size + 4, bw, hh, hh / 2); c.set_source_rgb(*ctx.cor(it.get('cor', 'primaria'))); c.fill()
        val = el.get('prefixo', '') + _fmt_num(it['valor'] * ki, el.get('casas', 0)) + el.get('sufixo', '')
        text(c, val, -w / 2 + bw + 16, y + size + 4 + hh / 2, size * .9, ctx.cor('texto'), anchor='l', font=ft)

def _ponto_curva(a, b, curva, u):
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; dx, dy = b[0] - a[0], b[1] - a[1]
    cx, cy = mx - dy * curva, my + dx * curva
    return ((1 - u) ** 2 * a[0] + 2 * (1 - u) * u * cx + u * u * b[0], (1 - u) ** 2 * a[1] + 2 * (1 - u) * u * cy + u * u * b[1])

@tipo('caminho')
def d_caminho(c, el, ctx, k):
    """linha (tracejada) de um ponto a outro, desenhada aos poucos, com um prop viajando nela.
    Os pontos são relativos à posição do elemento: "de": [x, y], "para": [x, y]."""
    a, b, cv = el.get('de', [-300, 0]), el.get('para', [300, 0]), el.get('curva', .25)
    u = eio(k / el.get('dur_trajeto', 1.4)); n = 60
    pts = [_ponto_curva(a, b, cv, u * i / n) for i in range(n + 1)]
    if el.get('tracejado', True): c.set_dash([26, 18])
    line(c, pts, ctx.cor(el.get('cor', 'escura')), el.get('espessura', 10)); c.set_dash([])
    if el.get('prop'):
        x, y = pts[-1]; c.save(); c.translate(x, y); s = el.get('escala_prop', .55); c.scale(s, s)
        P.desenhar(c, el['prop'], ctx.gt); c.restore()

def _imagem(c, arq, largura, ctx, cobrir=None, raio=0):
    s, w, h, _ = carregar_imagem(achar_arquivo(ctx, arq))
    sc = max(cobrir[0] / w, cobrir[1] / h) if cobrir else largura / w
    c.save()
    if raio: rrect(c, -w * sc / 2, -h * sc / 2, w * sc, h * sc, raio); c.clip()
    c.scale(sc, sc); c.set_source_surface(s, -w / 2, -h / 2); c.paint(); c.restore()

@tipo('imagem')
def d_imagem(c, el, ctx, k):
    arq = el.get('arquivo')
    if arq == 'logo' or (not arq and el.get('logo')): arq = ctx.tema.logo()
    if not arq: raise KeyError("elemento imagem precisa de 'arquivo' (ou 'logo' com uma marca que tenha logo)")
    _imagem(c, arq, el.get('largura', 400), ctx, raio=el.get('raio', 0))

@tipo('forma')
def d_forma(c, el, ctx, k):
    w, h = el.get('largura', 300), el.get('altura', el.get('largura', 300)); f = el.get('forma', 'circulo')
    if f == 'circulo': ellipse(c, 0, 0, w / 2, h / 2)
    else: rrect(c, -w / 2, -h / 2, w, h, el.get('raio', 24 if f == 'retangulo' else 0))
    c.set_source_rgba(*ctx.cor(el.get('cor', 'suave')), el.get('alfa_forma', 1)); c.fill()

# ---------------- motor comum ----------------
def _idle(nome, gt, fase):
    """(dx, dy, rot, escala)"""
    if nome == 'flutuar': return (3 * math.sin(gt * 1.3 + fase * 2), 11 * math.sin(gt * 2.1 + fase), .025 * math.sin(gt * 1.6 + fase),
                                  1 + .018 * math.sin(gt * 1.7 + fase))
    if nome == 'vivo': return 0, 3 * math.sin(gt * 1.8 + fase), .022 * math.sin(gt * 1.3 + fase), 1 + .012 * math.sin(gt * 2.2 + fase)
    if nome == 'respirar': return 0, 0, 0, 1 + .014 * math.sin(gt * 1.9 + fase)
    if nome == 'balancar': return 0, 0, .07 * math.sin(gt * 3 + fase), 1
    if nome == 'pulsar': return 0, 0, 0, 1 + .04 * math.sin(gt * 4 + fase)
    if nome == 'girar': return 0, 0, gt * 1.2 + fase, 1
    return 0, 0, 0, 1

def estado(el, ctx, local=False):
    """None se não aparece agora; senão dict com x, y, escala, rot, alfa, escurecer, k (tempo desde a entrada)"""
    lt = ctx.lt
    t0 = ctx.t0(el); t1 = ctx.t1(el, t0)
    if lt < t0 or (t1 is not None and lt > t1 + D_SAIDA): return None
    st = dict(x=px(el.get('x'), 'x', local), y=px(el.get('y'), 'y', local), escala=el.get('escala', 1.0), rot=math.radians(el.get('rot', 0)), alfa=1.0)
    for mv in el.get('mover', []):                           # movimentos presos a palavras
        m0 = ctx.t0(mv)
        if lt < m0: break
        km = eio((lt - m0) / mv.get('dur', .5))
        for key in ('x', 'y'):
            if key in mv: st[key] = lerp(st[key], px(mv[key], key, local), km)
        if 'escala' in mv: st['escala'] = lerp(st['escala'], mv['escala'], km)
        if 'alfa' in mv: st['alfa'] = lerp(st['alfa'], mv['alfa'], km)
        if 'rot' in mv: st['rot'] = lerp(st['rot'], math.radians(mv['rot']), km)
    k = lt - t0; ent = el.get('entrada', 'pop'); ki = clamp01(k / el.get('dur_entrada', D_ENTRADA)); dx = dy = 0; s = 1
    if ent == 'pop': s = ease_out_back(ki); st['alfa'] *= clamp01(ki * 3)
    elif ent == 'crescer': s = eout(ki)
    elif ent == 'fade': st['alfa'] *= eio(ki)
    elif ent in ('cair', 'subir', 'esquerda', 'direita'):
        d = {'cair': (0, -1), 'subir': (0, 1), 'esquerda': (-1, 0), 'direita': (1, 0)}[ent]
        e = 1 - ki * ki if ent == 'cair' else 1 - eout(ki)          # cair: acelera como gravidade
        dx, dy = d[0] * 600 * e, d[1] * 600 * e; st['alfa'] *= clamp01(ki * 2.5)
    st['sx'] = st['sy'] = 1.0
    if ent == 'cair':                                         # amassa ao tocar o chão e volta com mola
        d = k - el.get('dur_entrada', D_ENTRADA)
        if 0 <= d < .4:
            q = .2 * math.sin(math.pi * d / .2) * (1 - d / .4) if d < .2 else -.06 * math.sin(math.pi * (d - .2) / .2)
            st['sx'], st['sy'] = 1 + q, 1 - q
    if t1 is not None and lt > t1:                           # saída
        ko = clamp01((lt - t1) / D_SAIDA); st['alfa'] *= 1 - ko; s *= 1 - .3 * ko
    for w in el.get('destacar', []):                         # pulinho nas palavras
        try: d = lt - ctx.tref(w)
        except KeyError: continue
        if 0 <= d < .35: s *= 1 + .14 * math.sin(math.pi * d / .35)
    idle = el.get('idle', DESENHOS[el['tipo']][1]); fase = el.get('fase', (zlib.crc32(json.dumps(el, sort_keys=True, ensure_ascii=False).encode()) % 100) / 15)
    ix, iy, ir, isc = _idle(idle, ctx.gt, fase)
    st['x'] += dx + ix; st['y'] += dy + iy; st['rot'] += ir; st['escala'] *= s * isc
    esc = el.get('escurecer')
    st['escurecer'] = 0.0
    if esc:
        e0 = ctx.t0(esc) if isinstance(esc, dict) else ctx.tref(esc)
        e1 = ctx.t1(esc, e0) if isinstance(esc, dict) else None
        v = clamp01((lt - e0) / .3)
        if e1 is not None: v *= 1 - clamp01((lt - e1) / .3)
        st['escurecer'] = .5 * v
    st['k'] = k
    return st

def aura(c, el, ctx, k):
    """brilho com raios girando atrás do elemento ("aura": true ou uma cor)"""
    cor = ctx.cor(el['aura'] if isinstance(el['aura'], str) else 'amarela'); a = clamp01(k / .5); r = el.get('raio_aura', 210)
    for rr, al in ((r, .10), (r * .78, .14), (r * .56, .2)):
        ellipse(c, 0, 0, rr * (1 + .05 * math.sin(ctx.gt * 2)), rr * (1 + .05 * math.sin(ctx.gt * 2))); c.set_source_rgba(*cor, al * a); c.fill()
    c.save(); c.rotate(ctx.gt * .25)
    for i in range(14):
        an = i * 2 * math.pi / 14; c.move_to(0, 0); c.arc(0, 0, r * 1.25, an, an + .1); c.close_path()
    c.set_source_rgba(*cor, .11 * a); c.fill(); c.restore()

def _particula(c, forma, x, y, s, cor, a):
    c.set_source_rgba(*cor, a)
    if forma == 'brilhos':
        c.move_to(x, y - s); c.curve_to(x, y, x, y, x + s, y); c.curve_to(x, y, x, y, x, y + s)
        c.curve_to(x, y, x, y, x - s, y); c.curve_to(x, y, x, y, x, y - s); c.fill()
    elif forma == 'coracoes':
        c.move_to(x, y + s * .9); c.curve_to(x - s * 1.4, y, x - s, y - s * 1.2, x, y - s * .4)
        c.curve_to(x + s, y - s * 1.2, x + s * 1.4, y, x, y + s * .9); c.fill()
    elif forma == 'estrelas':
        pts = [(x + math.cos(-math.pi / 2 + i * math.pi / 5) * (s if i % 2 == 0 else s * .45),
                y + math.sin(-math.pi / 2 + i * math.pi / 5) * (s if i % 2 == 0 else s * .45)) for i in range(10)]
        poly(c, pts); c.fill()
    else:
        ellipse(c, x, y, s * .6, s * .6); c.fill()

CORES_PARTICULA = {'brilhos': 'amarela', 'coracoes': 'vermelha', 'estrelas': 'amarela', 'bolhas': 'branca', 'moedas': 'amarela'}

def emitir(c, el, ctx, k):
    """partículas subindo do elemento: "emitir": "brilhos" | "coracoes" | "estrelas" | "bolhas" """
    forma = el['emitir']; cor = ctx.cor(el.get('cor_emitir', CORES_PARTICULA.get(forma, 'amarela')))
    rnd = random.Random(7); n = el.get('n_particulas', 9); vida = 2.2
    for i in range(n):
        x0 = rnd.uniform(-150, 150); fase = rnd.uniform(0, vida); sz = rnd.uniform(10, 20); sway = rnd.uniform(.8, 1.6)
        u = ((k + fase) % vida) / vida
        if k < u * vida: continue                                     # ainda não nasceu
        x = x0 + 18 * math.sin(ctx.gt * sway + i); y = -40 - el.get('altura_emitir', 260) * u
        _particula(c, forma, x, y, sz * (1 - .3 * u), cor, .85 * math.sin(math.pi * u))

def poeira(c, d, base=120):
    """nuvenzinha de poeira quando algo cai no chão"""
    if not (0 <= d < .6): return
    u = d / .6
    for i in range(7):
        an = math.pi + i * math.pi / 6; r = 30 + 150 * eout(u)
        x, y = math.cos(an) * r * 1.2, base + math.sin(an) * r * .25
        ellipse(c, x, y, 22 * (1 - u * .5), 22 * (1 - u * .5)); c.set_source_rgba(.95, .9, .82, .7 * (1 - u)); c.fill()
        ellipse(c, -x, y, 22 * (1 - u * .5), 22 * (1 - u * .5)); c.fill()

def desenhar(c, el, ctx, local=False):
    if el['tipo'] not in DESENHOS: raise KeyError(f"elemento desconhecido '{el['tipo']}'. Existem: {sorted(DESENHOS)}")
    st = estado(el, ctx, local)
    if st is None or st['alfa'] <= .003 or st['escala'] <= .001: return
    c.save()
    c.translate(st['x'], st['y'])
    c.rotate(st['rot']); c.scale(st['escala'], st['escala'])
    grupo = st['alfa'] < .999 or st['escurecer'] > 0
    if grupo: c.push_group()
    if el.get('aura'): aura(c, el, ctx, st['k'])
    c.save(); c.translate(0, el.get('base', 120)); c.scale(st['sx'], st['sy']); c.translate(0, -el.get('base', 120))
    DESENHOS[el['tipo']][0](c, el, ctx, st['k'])
    c.restore()
    if el.get('emitir'): emitir(c, el, ctx, st['k'])
    if el.get('entrada') == 'cair' and el.get('poeira', True): poeira(c, st['k'] - el.get('dur_entrada', D_ENTRADA), el.get('base', 120))
    if grupo:
        pat = c.pop_group(); c.set_source(pat); c.paint_with_alpha(st['alfa'])
        if st['escurecer'] > 0: c.set_source_rgba(.06, .05, .12, st['escurecer'] * st['alfa']); c.mask(pat)
    c.restore()

def tempos_de_entrada(el, cena):
    """[(tempo_local, som)] pra mixagem: entrada do elemento, itens de listas, digitação e resposta do chat"""
    out = []
    try: t0 = T.inicio(cena, el)
    except KeyError: return out
    som = el.get('som', None if el['tipo'] not in ('texto', 'caminho', 'forma') else 'swish')
    if som is not False: out.append((t0, som or ('whoosh_curto' if el.get('entrada') in ('cair', 'subir', 'esquerda', 'direita') else 'pop')))
    if el.get('entrada') == 'cair' and som is not False: out.append((t0 + el.get('dur_entrada', D_ENTRADA), 'impacto'))
    if el['tipo'] == 'lista':
        for i, it in enumerate(el['itens']):
            it = it if isinstance(it, dict) else {}
            try: ti = T.inicio(cena, it) if ('na_palavra' in it or 'em' in it) else t0 + i * el.get('intervalo', .35)
            except KeyError: continue
            out.append((ti, 'pop'))
    if el['tipo'] == 'chat':
        dd = el.get('dur_digitar', .045 * len(el['texto'])); n = int(dd / .09)
        out += [(t0 + .2 + i * .09, 'tecla_leve') for i in range(n)]
        if el.get('resposta'):
            tr = T.t_de(cena, el.get('resposta_na_palavra'), None)
            out.append(((tr if tr is not None else t0 + dd + .5), 'ding'))
    if el['tipo'] == 'grade':
        n = len(el.get('itens') or range(el.get('n', 10)))
        out += [(t0 + i * el.get('intervalo', .07), 'pop_leve') for i in range(0, n, 2)]
    for f in el.get('filhos', []): out += tempos_de_entrada(f if ('em' in f or 'na_palavra' in f) else dict(f, em=t0), cena)
    for mv in el.get('mover', []):
        try: out.append((T.inicio(cena, mv), 'whoosh_curto'))
        except KeyError: pass
    return out
