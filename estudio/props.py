"""Catálogo de props flat (objetos/ícones). Cada prop desenha centrado em (0, 0), cabendo em ~260x260,
com um movimento interno próprio (chama tremendo, ponteiro girando, bandeira balançando...).

    @prop('nome', cor='#hex')          # cor = cor principal padrão (o elemento pode trocar com "cor")
    def nome(c, t, cor): ...

Props do usuário: props/<id>/prop.py no projeto (mesma assinatura, registrado com @prop). São carregados
sozinhos por carregar_locais().
"""
import math, os, glob, importlib.util
from .base import (hexc, darker, rrect, ellipse, smooth, poly, fill_out, line, text, star, check_mark,
                   WHITE, INK, raiz_projeto, RAIZ_PLUGIN)

PROPS = {}

def prop(nome, cor='#ffc928'):
    def reg(f): PROPS[nome] = (f, cor); return f
    return reg

def desenhar(c, nome, t, cor=None):
    carregar_locais()
    if nome not in PROPS: raise KeyError(f"prop desconhecido '{nome}'. Existem: {sorted(PROPS)}")
    f, padrao = PROPS[nome]
    f(c, t, cor if cor is not None else hexc(padrao))

_carregados = False
def carregar_locais():
    global _carregados
    if _carregados: return
    _carregados = True
    for raiz in (RAIZ_PLUGIN, raiz_projeto()):
        for p in sorted(glob.glob(os.path.join(raiz, 'props', '*', 'prop.py'))):
            spec = importlib.util.spec_from_file_location(f"prop_{os.path.basename(os.path.dirname(p))}", p)
            m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

def _f(c, col, sombra=True): fill_out(c, col, sombra)
def _s(c, col, a=1.0): c.set_source_rgba(*col, a); c.fill()

GOLD, GOLD_D = hexc('#ffc928'), hexc('#e09b12')
BROWN, BROWN_D = hexc('#a8673a'), hexc('#7d4824')
GREY, GREY_D = hexc('#c9ced8'), hexc('#9aa1ae')
RED, BLUE, GREEN = hexc('#e8453c'), hexc('#3f6ae0'), hexc('#1f9d55')
CREAM = hexc('#fbf3df')

# ---------------- dinheiro / valor ----------------
@prop('moeda', '#ffc928')
def moeda(c, t, cor):
    sx = .78 + .22 * abs(math.cos(t * 2.2))                 # gira devagar
    c.save(); c.scale(sx, 1)
    ellipse(c, 0, 0, 118, 118); _f(c, darker(cor, .82))
    ellipse(c, -6, -4, 108, 108); _s(c, cor)
    ellipse(c, -6, -4, 84, 84); c.set_source_rgb(*darker(cor, .86)); c.set_line_width(8); c.stroke()
    text(c, '$', -6, -2, 120, darker(cor, .7))
    c.restore()

@prop('saco_dinheiro', '#d9a45b')
def saco_dinheiro(c, t, cor):
    smooth(c, [(0, -40), (80, -10), (110, 60), (80, 118), (-80, 118), (-110, 60), (-80, -10)]); _f(c, cor)
    smooth(c, [(-30, -40), (30, -40), (60, -95), (25, -80), (0, -110), (-25, -80), (-60, -95)]); _f(c, cor)
    rrect(c, -42, -52, 84, 22, 11); _s(c, darker(cor, .7))
    ellipse(c, 0, 50, 46, 46); _s(c, hexc('#1f9d55'))
    text(c, '$', 0, 52, 62, WHITE)

@prop('dinheiro', '#4fb477')
def dinheiro(c, t, cor):
    for i, dy in enumerate((26, 0, -26)):
        c.save(); c.translate(0, dy); c.rotate(-.08 + .06 * i + .02 * math.sin(t * 2 + i))
        rrect(c, -120, -60, 240, 120, 14); _f(c, darker(cor, 1 - .08 * (2 - i)))
        rrect(c, -104, -46, 208, 92, 10); c.set_source_rgb(*darker(cor, .8)); c.set_line_width(5); c.stroke()
        ellipse(c, 0, 0, 30, 30); _s(c, darker(cor, .8)); text(c, '$', 0, 2, 40, WHITE)
        c.restore()

@prop('trofeu', '#ffc928')
def trofeu(c, t, cor):
    rrect(c, -70, 92, 140, 34, 8); _f(c, BROWN)
    rrect(c, -16, 40, 32, 56, 6); _f(c, darker(cor, .85))
    for s in (-1, 1):
        c.new_sub_path(); c.arc(s * 78, -40, 38, 0, 2 * math.pi); c.set_source_rgb(*darker(cor, .85)); c.set_line_width(18); c.stroke()
    c.move_to(-90, -100); c.line_to(90, -100); c.curve_to(90, 10, 40, 50, 0, 50); c.curve_to(-40, 50, -90, 10, -90, -100); c.close_path(); _f(c, cor)
    star(c, 0, -36, 30 + 4 * math.sin(t * 5), WHITE)

@prop('grafico', '#1f9d55')
def grafico(c, t, cor):
    rrect(c, -125, -110, 250, 220, 24); _f(c, WHITE)
    for i, h in enumerate((50, 85, 120, 165)):
        hh = h * (.9 + .1 * math.sin(t * 3 + i))
        rrect(c, -95 + i * 52, 90 - hh, 36, hh, 6); _s(c, darker(cor, .75 + .08 * i))
    line(c, [(-100, 40), (-40, 10), (5, 25), (90, -70)], hexc('#e8453c'), 12)
    poly(c, [(100, -82), (64, -76), (92, -48)]); _s(c, hexc('#e8453c'))

# ---------------- poder / história ----------------
@prop('coroa', '#ffc928')
def coroa(c, t, cor):
    poly(c, [(-110, 70), (-120, -60), (-60, -5), (0, -90), (60, -5), (120, -60), (110, 70)]); _f(c, cor)
    rrect(c, -116, 50, 232, 44, 10); _f(c, darker(cor, .85))
    for i, (x, y, g) in enumerate(((-120, -60, '#3f6ae0'), (0, -90, '#e8453c'), (120, -60, '#3f6ae0'))):
        r = 17 + 3 * math.sin(t * 4 + i * 2)
        ellipse(c, x, y, r, r); _s(c, hexc(g))
    for x, g in ((-60, '#e8453c'), (0, '#1f9d55'), (60, '#e8453c')):
        ellipse(c, x, 72, 13, 13); _s(c, hexc(g))

@prop('castelo', '#b8bfcc')
def castelo(c, t, cor):
    def torre(x, w, h):
        rrect(c, x - w / 2, 110 - h, w, h, 4); _f(c, cor)
        for k in range(3):
            c.rectangle(x - w / 2 + k * w / 2.5, 110 - h - 22, w / 5, 24); _s(c, cor)
    torre(-85, 70, 190); torre(85, 70, 190)
    c.rectangle(-60, -20, 120, 130); _f(c, darker(cor, .92))
    for k in range(4): c.rectangle(-60 + k * 34, -40, 18, 22); _s(c, darker(cor, .92))
    c.move_to(-28, 110); c.line_to(-28, 50); c.arc(0, 50, 28, math.pi, 0); c.line_to(28, 110); c.close_path(); _s(c, BROWN_D)
    for x in (-85, 85): rrect(c, x - 10, -20, 20, 34, 10); _s(c, INK, .8)
    line(c, [(0, -40), (0, -120)], INK, 6)
    w = math.sin(t * 5) * 8
    c.move_to(0, -120); c.curve_to(25, -128 + w, 40, -112 - w, 62, -118 + w); c.line_to(62, -88 + w)
    c.curve_to(40, -82 - w, 25, -98 + w, 0, -90); c.close_path(); _s(c, hexc('#e8453c'))

@prop('espada', '#dfe4ec')
def espada(c, t, cor):
    c.save(); c.rotate(-.7)
    poly(c, [(-16, -40), (-16, -170), (0, -200), (16, -170), (16, -40)]); _f(c, cor)
    poly(c, [(0, -40), (0, -195), (16, -170), (16, -40)]); _s(c, darker(cor, .85))
    rrect(c, -60, -44, 120, 22, 11); _f(c, GOLD)
    rrect(c, -12, -22, 24, 80, 8); _f(c, BROWN)
    ellipse(c, 0, 66, 18, 18); _s(c, GOLD)
    c.restore()

@prop('bandeira', '#e8453c')
def bandeira(c, t, cor):
    rrect(c, -100, -120, 12, 240, 6); _f(c, GREY_D)
    ellipse(c, -94, -124, 12, 12); _s(c, GOLD)
    pts_top = [(-88 + i * 20, -110 + 10 * math.sin(t * 5 - i * .8)) for i in range(10)]
    pts_bot = [(x, y + 120) for x, y in pts_top]
    c.move_to(*pts_top[0]); [c.line_to(*p) for p in pts_top[1:]]; [c.line_to(*p) for p in reversed(pts_bot)]; c.close_path(); _f(c, cor)

@prop('pergaminho', '#fbf3df')
def pergaminho(c, t, cor):
    rrect(c, -100, -110, 200, 220, 8); _f(c, cor)
    for y in (-110, 110):
        rrect(c, -118, y - 18, 236, 36, 18); _f(c, darker(cor, .88))
    for i in range(5):
        w = 150 - (i % 2) * 40
        rrect(c, -75, -70 + i * 32, w, 10, 5); _s(c, darker(cor, .7))

@prop('navio', '#a8673a')
def navio(c, t, cor):
    c.save(); c.rotate(.05 * math.sin(t * 2)); c.translate(0, 6 * math.sin(t * 2.3))
    for x, h in ((-35, 190), (45, 160)): rrect(c, x - 5, 60 - h, 10, h, 4); _s(c, BROWN_D)
    b = 10 * math.sin(t * 2.5)
    for x, top, h in ((-35, -120, 150), (45, -92, 120)):
        c.move_to(x - 50, top); c.curve_to(x - 20 + b, top + h * .35, x - 20 + b, top + h * .65, x - 62, top + h)
        c.line_to(x + 50, top + h); c.curve_to(x + 92 + b, top + h * .65, x + 92 + b, top + h * .35, x + 50, top); c.close_path(); _f(c, CREAM)
        line(c, [(x - 56, top), (x + 56, top)], BROWN_D, 8)
    poly(c, [(-35, -135), (-35, -160), (5 + b, -150)]); _s(c, hexc('#e8453c'))
    c.move_to(-130, 50); c.line_to(130, 50); c.line_to(100, 115); c.line_to(-110, 115); c.close_path(); _f(c, cor)
    c.rectangle(-120, 50, 245, 16); _s(c, darker(cor, .75))
    for x in (-70, -20, 30, 80): ellipse(c, x, 84, 9, 9); _s(c, darker(cor, .6))
    c.restore()

@prop('pessoa', '#3f6ae0')
def pessoa(c, t, cor):
    c.move_to(-105, 125); c.curve_to(-105, 25, -60, 0, 0, 0); c.curve_to(60, 0, 105, 25, 105, 125); c.close_path(); _f(c, cor)
    ellipse(c, 0, -60, 62, 62); _f(c, hexc('#f2c19a'))
    c.move_to(-64, -64); c.curve_to(-64, -140, 64, -140, 64, -64); c.curve_to(30, -95, -30, -95, -64, -64); _s(c, INK)

@prop('casa', '#f4ede2')
def casa(c, t, cor):
    rrect(c, -95, -20, 190, 135, 6); _f(c, cor)
    poly(c, [(-125, -10), (0, -125), (125, -10)]); _f(c, hexc('#e8453c'))
    rrect(c, -28, 30, 56, 85, 6); _s(c, BROWN)
    for x in (-68, 68):
        rrect(c, x - 20, 10, 40, 40, 4); _s(c, hexc('#8fc7ff'))
    rrect(c, 50, -110, 26, 50, 3); _f(c, darker(cor, .7))
    for i in range(3):
        k = (t * .8 + i / 3) % 1
        ellipse(c, 63 + 10 * math.sin(k * 6), -125 - 60 * k, 10 + 14 * k, 10 + 14 * k); _s(c, WHITE, .7 * (1 - k))

@prop('predio', '#6c7a96')
def predio(c, t, cor):
    rrect(c, -90, -130, 180, 255, 8); _f(c, cor)
    for r in range(5):
        for k in range(3):
            on = ((r * 3 + k + int(t * 1.5)) % 7) != 0
            rrect(c, -64 + k * 48, -105 + r * 42, 32, 26, 4); _s(c, hexc('#ffe08a') if on else darker(cor, .75))
    rrect(c, -24, 80, 48, 45, 4); _s(c, darker(cor, .6))

@prop('livro', '#3f6ae0')
def livro(c, t, cor):
    c.save(); c.rotate(-.12)
    rrect(c, -95, -120, 190, 240, 12); _f(c, cor)
    c.rectangle(-95, -120, 26, 240); _s(c, darker(cor, .8))
    rrect(c, 80, -112, 18, 226, 6); _s(c, CREAM)
    rrect(c, -40, -60, 100, 18, 9); _s(c, WHITE, .85); rrect(c, -40, -28, 70, 14, 7); _s(c, WHITE, .6)
    c.restore()

@prop('documento', '#ffffff')
def documento(c, t, cor):
    poly(c, [(-90, -120), (50, -120), (95, -75), (95, 120), (-90, 120)]); _f(c, cor)
    poly(c, [(50, -120), (50, -75), (95, -75)]); _s(c, darker(cor, .85))
    for i in range(5): rrect(c, -60, -70 + i * 30, 120 - (i % 2) * 40, 12, 6); _s(c, hexc('#c9ced8'))
    ellipse(c, 55, 80, 34, 34); _s(c, hexc('#1f9d55')); check_mark(c, 55, 80, 34)

# ---------------- ideias / energia ----------------
@prop('lampada', '#ffd84d')
def lampada(c, t, cor):
    p = .5 + .5 * math.sin(t * 4)
    for i in range(8):
        a = i * math.pi / 4 - math.pi / 2
        if abs(math.sin(a)) > .95 and math.sin(a) > 0: continue
        line(c, [(math.cos(a) * 112, -30 + math.sin(a) * 112), (math.cos(a) * (130 + 12 * p), -30 + math.sin(a) * (130 + 12 * p))], cor, 12)
    c.move_to(-40, 50); c.curve_to(-40, 10, -85, -5, -85, -40); c.curve_to(-85, -90, -45, -125, 0, -125)
    c.curve_to(45, -125, 85, -90, 85, -40); c.curve_to(85, -5, 40, 10, 40, 50); c.close_path(); _f(c, cor)
    ellipse(c, -30, -65, 16, 24); _s(c, WHITE, .7)
    for i in range(3): rrect(c, -44, 56 + i * 22, 88, 18, 9); _s(c, GREY_D if i % 2 else GREY)

@prop('raio', '#ffd84d')
def raio(c, t, cor):
    poly(c, [(20, -135), (-70, 15), (-5, 15), (-30, 135), (75, -30), (10, -30), (40, -135)]); _f(c, cor)

@prop('fogo', '#ff7a2f')
def fogo(c, t, cor):
    def chama(s, col, f, sombra=False):
        w = math.sin(t * 7 * f) * .16 * s; w2 = math.sin(t * 9 * f + 1) * .1 * s
        pts = [(w, -1.55 * s), (.32 * s, -.85 * s), (.62 * s + w2, -1.08 * s), (.7 * s, -.35 * s), (.78 * s, .2 * s),
               (.45 * s, .62 * s), (0, .7 * s), (-.45 * s, .62 * s), (-.78 * s, .2 * s), (-.72 * s, -.42 * s),
               (-.56 * s - w2, -.98 * s), (-.3 * s, -.72 * s)]
        smooth(c, [(x, y + 40) for x, y in pts]); _f(c, col, sombra)
    chama(105, hexc('#e8453c'), 1.0, True); chama(78, cor, 1.3); chama(46, hexc('#ffd84d'), 1.7)

@prop('foguete', '#ffffff')
def foguete(c, t, cor):
    c.save(); c.rotate(.6); c.translate(0, 4 * math.sin(t * 20))
    for k, col in ((1, '#ffd84d'), (.6, '#ff7a2f')):
        fl = (40 + 14 * math.sin(t * 25)) * k
        poly(c, [(-22 * k, 85), (22 * k, 85), (0, 85 + fl + 30)]); _s(c, hexc(col))
    for s in (-1, 1): poly(c, [(s * 30, 20), (s * 70, 90), (s * 30, 80)]); _f(c, hexc('#e8453c'))
    c.move_to(-35, 85); c.line_to(-35, -40); c.curve_to(-35, -100, 0, -140, 0, -140); c.curve_to(0, -140, 35, -100, 35, -40); c.line_to(35, 85); c.close_path(); _f(c, cor)
    c.move_to(-28, -70); c.curve_to(-20, -110, 0, -138, 0, -138); c.curve_to(0, -138, 20, -110, 28, -70); c.close_path(); _s(c, hexc('#e8453c'))
    ellipse(c, 0, -10, 20, 20); _s(c, hexc('#3f6ae0')); ellipse(c, 0, -10, 20, 20); c.set_source_rgb(*GREY_D); c.set_line_width(5); c.stroke()
    c.restore()

@prop('alvo', '#e8453c')
def alvo(c, t, cor):
    for r, col in ((120, cor), (90, WHITE), (60, cor), (30, WHITE)):
        ellipse(c, 0, 0, r, r); _f(c, col, sombra=r == 120)
    ellipse(c, 0, 0, 12, 12); _s(c, cor)
    d = 6 * max(0, math.sin(t * 3)) ** 8
    line(c, [(8 + d, -8 - d), (110 + d, -110 - d)], BROWN_D, 10)
    poly(c, [(110 + d, -110 - d), (150 + d, -112 - d), (112 + d, -150 - d)]); _s(c, hexc('#3f6ae0'))

@prop('cadeado', '#ffc928')
def cadeado(c, t, cor):
    c.new_sub_path(); c.arc(0, -40, 60, math.pi, 0); c.set_source_rgb(*GREY_D); c.set_line_width(24); c.stroke()
    c.move_to(-60, -40); c.line_to(-60, 0); c.move_to(60, -40); c.line_to(60, 0); c.stroke()
    rrect(c, -95, -5, 190, 135, 22); _f(c, cor)
    ellipse(c, 0, 45, 18, 18); _s(c, darker(cor, .6)); rrect(c, -7, 50, 14, 38, 7); _s(c, darker(cor, .6))

@prop('relogio', '#ffffff')
def relogio(c, t, cor):
    ellipse(c, 0, 0, 120, 120); _f(c, hexc('#e8453c'))
    ellipse(c, 0, 0, 100, 100); _s(c, cor)
    for i in range(12):
        a = i * math.pi / 6
        line(c, [(math.cos(a) * 80, math.sin(a) * 80), (math.cos(a) * 90, math.sin(a) * 90)], INK, 6)
    for ang, L, w in ((t * 1.2, 50, 10), (t * 9, 78, 6)):
        line(c, [(0, 0), (math.sin(ang) * L, -math.cos(ang) * L)], INK, w)
    ellipse(c, 0, 0, 10, 10); _s(c, INK)

@prop('pao', '#e0a458')
def pao(c, t, cor):
    c.save(); c.rotate(-.15)
    smooth(c, [(-130, 10), (-100, -45), (0, -62), (100, -45), (130, 10), (100, 48), (0, 58), (-100, 48)]); _f(c, cor)
    smooth(c, [(-110, 0), (-85, -40), (0, -55), (85, -40), (110, 0), (0, -18)]); _s(c, hexc('#f3c27d'))
    for x in (-60, 0, 60):
        c.move_to(x - 22, 6); c.curve_to(x - 8, -26, x + 8, -26, x + 22, -36); c.set_source_rgb(*darker(cor, .78)); c.set_line_width(10)
        c.set_line_cap(1); c.stroke()
    c.restore()

@prop('coracao', '#e8453c')
def coracao(c, t, cor):
    s = 1 + .08 * max(0, math.sin(t * 6)) ** 4
    c.save(); c.scale(s, s)
    c.move_to(0, 110); c.curve_to(-150, 10, -110, -125, 0, -55); c.curve_to(110, -125, 150, 10, 0, 110); c.close_path(); _f(c, cor)
    ellipse(c, -55, -50, 18, 26); _s(c, WHITE, .5)
    c.restore()

@prop('estrela', '#ffc928')
def estrela(c, t, cor):
    c.save(); c.rotate(.15 * math.sin(t * 2))
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5; r = 125 if i % 2 == 0 else 56
        pts.append((math.cos(a) * r, math.sin(a) * r))
    poly(c, pts); _f(c, cor)
    c.restore()

@prop('celular', '#1d1a33')
def celular(c, t, cor):
    rrect(c, -70, -130, 140, 260, 26); _f(c, cor)
    rrect(c, -58, -112, 116, 224, 14); _s(c, hexc('#8fc7ff'))
    rrect(c, -22, -124, 44, 8, 4); _s(c, darker(cor, 1.6) if sum(cor) < 1 else darker(cor, .6))
    for i in range(3):
        rrect(c, -44, -80 + i * 46 + 4 * math.sin(t * 3 + i), 88, 34, 10); _s(c, WHITE, .9)

@prop('megafone', '#e8453c')
def megafone(c, t, cor):
    c.save(); c.rotate(-.25)
    poly(c, [(-60, -30), (90, -95), (90, 95), (-60, 30)]); _f(c, cor)
    rrect(c, -110, -38, 60, 76, 12); _f(c, darker(cor, .8))
    rrect(c, -90, 30, 28, 60, 8); _f(c, INK)
    for i in range(3):
        k = (t * 1.5 + i / 3) % 1
        c.new_sub_path(); c.arc(100, 0, 40 + 70 * k, -.6, .6); c.set_source_rgba(*INK, 1 - k); c.set_line_width(8); c.stroke()
    c.restore()

@prop('engrenagem', '#9aa1ae')
def engrenagem(c, t, cor):
    c.save(); c.rotate(t * .8)
    pts = []
    for i in range(48):
        a = i / 48 * 2 * math.pi; r = 120 if (i // 3) % 2 == 0 else 95
        pts.append((math.cos(a) * r, math.sin(a) * r))
    poly(c, pts); _f(c, cor)
    ellipse(c, 0, 0, 40, 40); _s(c, darker(cor, .7))
    c.restore()

# ---------------- fé / decisões / tempo ----------------
@prop('rocha', '#8e96a6')
def rocha(c, t, cor):
    smooth(c, [(-140, 90), (-125, 10), (-80, -55), (-10, -80), (60, -65), (115, -20), (140, 50), (130, 95)]); _f(c, cor)
    poly(c, [(-10, -80), (60, -65), (115, -20), (40, 0), (-20, -20)]); _s(c, darker(cor, 1.12) if max(cor) < .85 else cor)
    poly(c, [(40, 0), (115, -20), (140, 50), (130, 95), (60, 95)]); _s(c, darker(cor, .82))
    poly(c, [(-125, 10), (-80, -55), (-20, -20), (-60, 40)]); _s(c, darker(cor, .92))
    for x, y, r in ((-70, 60, 8), (10, 50, 6), (85, 40, 7)): ellipse(c, x, y, r, r * .7); _s(c, darker(cor, .7))

@prop('fundacao', '#9aa1ae')
def fundacao(c, t, cor):
    rrect(c, -140, -40, 280, 170, 10); _s(c, hexc('#a8673a'))                 # terra
    c.rectangle(-140, -40, 280, 18); _s(c, hexc('#5fb36b'))                    # grama
    for x, y in ((-110, 40), (-60, 100), (90, 20), (115, 95), (-20, 110), (40, 70)):
        ellipse(c, x, y, 7, 5); _s(c, hexc('#7d4824'))
    rrect(c, -100, -22, 200, 34, 6); _f(c, cor)                                # sapata
    for x in (-80, -10, 60):
        rrect(c, x, 12, 24, 100, 4); _f(c, darker(cor, .88))                  # estacas
    glow = .25 + .15 * math.sin(t * 3)
    rrect(c, -104, -26, 208, 42, 8); c.set_source_rgba(1, .85, .3, glow); c.set_line_width(5); c.stroke()

@prop('placa', '#a8673a')
def placa(c, t, cor):
    rrect(c, -10, -110, 20, 230, 6); _f(c, darker(cor, .8))
    for s, y, col in ((-1, -80, '#3f6ae0'), (1, -10, '#e8453c')):
        c.save(); c.translate(0, y); c.rotate(.05 * math.sin(t * 2.4 + s))
        if s < 0: poly(c, [(10, -30), (-120, -30), (-150, 0), (-120, 30), (10, 30)])
        else: poly(c, [(-10, -30), (120, -30), (150, 0), (120, 30), (-10, 30)])
        _f(c, hexc(col)); c.restore()
    ellipse(c, 0, 120, 60, 12); _s(c, darker(cor, .6), .25)

@prop('infinito', '#ffc928')
def infinito(c, t, cor):
    def lem(u, a=120):
        d = 1 + math.sin(u) ** 2
        return a * math.cos(u) / d * 1.25, a * math.sin(u) * math.cos(u) / d * 1.6
    pts = [lem(2 * math.pi * i / 120) for i in range(121)]
    c.save(); c.translate(0, 10); line(c, pts, (0, 0, 0), 34, .12); c.restore()
    line(c, pts, cor, 34)
    k = (t * .35) % 1; x, y = lem(2 * math.pi * k)
    ellipse(c, x, y, 16, 16); _s(c, WHITE, .9)

@prop('ampulheta', '#a8673a')
def ampulheta(c, t, cor):
    k = (t * .25) % 1
    for y in (-120, 105): rrect(c, -95, y, 190, 18, 8); _f(c, cor)
    for x in (-80, 72): rrect(c, x, -110, 8, 220, 4); _s(c, darker(cor, .8))
    c.move_to(-62, -102); c.line_to(62, -102); c.line_to(8, 0); c.line_to(62, 102); c.line_to(-62, 102); c.line_to(-8, 0); c.close_path()
    _s(c, hexc('#dff1ff'), .85)
    sand = hexc('#f0b84a'); h1 = 80 * (1 - k); h2 = 80 * k
    if h1 > 2: poly(c, [(-8 - h1 * .65, -h1 - 4), (8 + h1 * .65, -h1 - 4), (8, -4), (-8, -4)]); _s(c, sand)
    poly(c, [(-62, 100), (62, 100), (0, 100 - max(4, h2))]); _s(c, sand)
    c.rectangle(-2, -4, 4, 100 - h2); _s(c, sand)

@prop('luz_cruz', '#ffd36b')
def luz_cruz(c, t, cor):
    for r, a in ((140, .12), (110, .18), (82, .28)):
        ellipse(c, 0, 0, r * (1 + .04 * math.sin(t * 2)), r * (1 + .04 * math.sin(t * 2))); _s(c, cor, a)
    c.save(); c.rotate(t * .2)
    for i in range(12):
        a = i * math.pi / 6; c.move_to(0, 0); c.arc(0, 0, 135, a, a + .12); c.close_path()
    _s(c, cor, .25); c.restore()
    rrect(c, -13, -78, 26, 156, 6); _f(c, WHITE)
    rrect(c, -50, -45, 100, 26, 6); _f(c, WHITE)
