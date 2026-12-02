"""Monta e renderiza um vídeo explicativo a partir de videos/<slug>/video.json (formato em
skills/criar-explicativo/referencia.md).

{ "titulo": "...", "marca": null, "voz": null, "tema": {...}, "trilha": "auto",
  "cenas": [ { "id": "gancho", "fundo": "#f8d7d2",
               "falas": ["Primeira frase.", "Segunda frase."],
               "elementos": [ {"tipo": "prop", "prop": "coroa", "y": "alto", "na_palavra": "rei"} ],
               "camera": [{"zoom": 1.2, "foco": [540, 700], "na_palavra": "rei", "dur": 0.5}],
               "efeitos": [{"tipo": "flash", "na_palavra": "caiu"}],
               "destaques": ["rei"] } ] }
"""
import os, math, subprocess
import numpy as np
from .base import (W, H, FPS, nova_tela, text, text_w, lerp, eout, eio, ease_out_back, clamp01, raiz_projeto,
                   ler_json, find_ffmpeg, darker)
from .tema import Tema
from . import elementos as EL, efeitos as E, fala as F, voz as VZ, som as SOM, tempo as T

def achar_video(ref):
    if os.path.isfile(ref): return ref
    for p in (os.path.join(ref, 'video.json'), os.path.join(raiz_projeto(), 'videos', ref, 'video.json')):
        if os.path.exists(p): return p
    raise FileNotFoundError(f"não achei o vídeo '{ref}'")

def falas_de(sc):
    f = sc.get('falas', sc.get('fala'))
    if not f: return []
    return [f] if isinstance(f, str) else list(f)

class Video:
    def __init__(self, ref):
        self.path = achar_video(ref); self.pasta = os.path.dirname(os.path.abspath(self.path))
        self.slug = os.path.basename(self.pasta); self.spec = ler_json(self.path)
        self.tema = Tema(self.spec.get('tema'), self.spec.get('marca'))
        self.voz = self.spec.get('voz') or self.tema.voz() or VZ.VOZ_PADRAO
        self.ajustes = dict((self.tema.marca or {}).get('ajustes_voz') or {}, **(self.spec.get('ajustes_voz') or {}))
        self.cenas = []; self.audio = None

    def custo_voz(self):
        """caracteres (= créditos) que ainda vão ser gerados na ElevenLabs"""
        return sum(len(f) for sc in self.spec['cenas'] for f in falas_de(sc) if not VZ.no_cache(f, self.voz, self.ajustes))

    def montar(self, gerar=False):
        tem_chave = bool(VZ.api_key(obrigatoria=False))
        t, pedacos, self.cenas, alguma = 0.0, [], [], False
        n = len(self.spec['cenas'])
        for i, sc in enumerate(self.spec['cenas']):
            lead = sc.get('pausa_antes', .25 if i == 0 else .15); chars = []; tc = lead
            for j, f in enumerate(falas_de(sc)):
                if VZ.no_cache(f, self.voz, self.ajustes) or (gerar and tem_chave):
                    mp3, letras = VZ.gerar_fala(f, self.voz, self.ajustes); audio = VZ.decodificar(mp3); alguma = True
                    pedacos.append((t + tc, audio))
                else: letras = F.estimar_letras(f)
                if chars: chars.append((' ', t + tc - .01, t + tc))
                chars += [(ch, t + tc + a, t + tc + b) for ch, a, b in letras]
                tc += (letras[-1][2] if letras else 0) + sc.get('pausa_entre', .18)
            fim_fala = (chars[-1][2] - t) if chars else 0
            dur = max(sc.get('duracao_min', 1.5), fim_fala + sc.get('pausa_depois', 1.0 if i == n - 1 else .2))
            words = [(w, a - t, b - t) for w, a, b in F.palavras_de(chars)]
            self.cenas.append(dict(spec=sc, id=sc.get('id', f'cena{i + 1}'), start=t, dur=dur, chars=chars, words=words,
                                   gwords=F.palavras_de(chars)))
            t += dur
        self.total = t
        if alguma:
            buf = np.zeros(int((t + 1) * VZ.SR), np.float32)
            for t0, a in pedacos:
                i0 = int(t0 * VZ.SR); buf[i0:i0 + len(a)] += a[:len(buf) - i0]
            self.audio = buf
        else: self.audio = None
        self.env = None
        return self

    def mixar(self): return SOM.mixar(self)

    def cena_em(self, gt):
        for i, sc in enumerate(self.cenas):
            if sc['start'] <= gt < sc['start'] + sc['dur']: return i
        return len(self.cenas) - 1

    def quadro(self, c, surf, gt):
        cp = self.spec.get('capa') or {}
        if gt < cp.get('no_inicio', 0): desenhar_capa(self, c, surf); return    # capa nos primeiros quadros
        i = self.cena_em(gt); desenhar_cena(self, i, gt, c, surf)

    def capa(self, saida=None):
        """saida/capa.png (1080x1920) — pra subir como capa no Instagram/TikTok/Shorts. Também gera capa.jpg"""
        from PIL import Image
        if not self.cenas: self.montar(gerar=False)
        s, c = nova_tela(); desenhar_capa(self, c, s)
        saida = saida or os.path.join(self.pasta, 'saida', 'capa.png'); os.makedirs(os.path.dirname(saida), exist_ok=True)
        s.write_to_png(saida)
        Image.open(saida).convert('RGB').save(saida.replace('.png', '.jpg'), quality=92)
        return saida

    # ---------------- saída ----------------
    def render(self, saida=None, gerar_voz=True):
        self.montar(gerar=gerar_voz)
        saida = saida or os.path.join(self.pasta, 'saida', f'{self.slug}.mp4'); os.makedirs(os.path.dirname(saida), exist_ok=True)
        audio = self.mixar()
        if not np.abs(audio).any(): audio = None
        ff = find_ffmpeg(); mudo = saida if audio is None else saida.replace('.mp4', '_mudo.mp4')
        p = subprocess.Popen([ff, '-nostdin', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}',
                              '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
                              '-pix_fmt', 'yuv420p', mudo], stdin=subprocess.PIPE)
        s, c = nova_tela(); nf = round(self.total * FPS)
        for f in range(nf):
            c.save(); self.quadro(c, s, f / FPS); c.restore(); s.flush(); p.stdin.write(bytes(s.get_data()))
            if f % (FPS * 5) == 0: print(f"  {f / FPS:5.1f}s / {self.total:.1f}s", flush=True)
        p.stdin.close(); p.wait()
        if audio is not None:
            wav = saida.replace('.mp4', '_som.wav'); m4a = saida.replace('.mp4', '_som.m4a')
            SOM.salvar_wav(audio[:int(self.total * VZ.SR)], wav)
            subprocess.run([ff, '-nostdin', '-y', '-v', 'error', '-i', wav, '-c:a', 'aac', '-b:a', '192k', m4a], check=True, stdin=subprocess.DEVNULL)
            subprocess.run([ff, '-nostdin', '-y', '-v', 'error', '-i', mudo, '-i', m4a, '-map', '0:v', '-map', '1:a', '-c', 'copy', saida],
                           check=True, stdin=subprocess.DEVNULL)
            for x in (wav, m4a, mudo): os.remove(x)
        capa = self.capa(os.path.join(os.path.dirname(saida), 'capa.png'))      # capa embutida no MP4 (miniatura)
        tmp = saida.replace('.mp4', '_capa.mp4')
        r = subprocess.run([ff, '-nostdin', '-y', '-v', 'error', '-i', saida, '-i', capa.replace('.png', '.jpg'), '-map', '0', '-map', '1',
                            '-c', 'copy', '-disposition:v:1', 'attached_pic', tmp], stdin=subprocess.DEVNULL)
        if r.returncode == 0: os.replace(tmp, saida)
        elif os.path.exists(tmp): os.remove(tmp)
        return saida

    def quadros(self, saida=None, tempos=None, por_cena=2):
        """grade de quadros de teste — não gasta crédito"""
        from PIL import Image
        self.montar(gerar=False)
        if tempos is None:
            tempos = [sc['start'] + sc['dur'] * (k + 1) / (por_cena + 1) for sc in self.cenas for k in range(por_cena)]
        ims = []
        for t in tempos:
            s, c = nova_tela(); self.quadro(c, s, t)
            ims.append(Image.frombuffer('RGBA', (W, H), bytes(s.get_data()), 'raw', 'BGRA', 0, 1).convert('RGB').resize((360, 640)))
        cols = min(6, len(ims)); rows = math.ceil(len(ims) / cols)
        g = Image.new('RGB', (cols * 360, rows * 640), 'white')
        for k, im in enumerate(ims): g.paste(im, ((k % cols) * 360, (k // cols) * 640))
        saida = saida or os.path.join(self.pasta, 'teste', 'quadros.png'); os.makedirs(os.path.dirname(saida), exist_ok=True)
        g.save(saida); return saida, tempos

# ---------------- desenho ----------------
def fundo(c, f, ctx):
    tema = ctx.tema
    if f is None: f = 'fundo'
    if isinstance(f, str): f = {'cor': f}
    if 'cima' in f:
        import cairo
        g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *tema.cor(f['cima'])); g.add_color_stop_rgb(1, *tema.cor(f['baixo']))
        c.set_source(g); c.paint()
    else:
        c.set_source_rgb(*tema.cor(f.get('cor', 'fundo'))); c.paint()
    if f.get('particulas'): particulas_fundo(c, f, ctx)
    pad = f.get('padrao')
    if not pad: return
    cp = tema.cor(f.get('cor_padrao', 'branca')); a = f.get('alfa_padrao', .12); gt = ctx.gt
    c.save(); c.set_source_rgba(*cp, a)
    if pad == 'raios':
        c.translate(W / 2, f.get('centro_y', H * .45)); c.rotate(gt * .15)
        for i in range(16):
            a0 = i * 2 * math.pi / 16; c.move_to(0, 0); c.arc(0, 0, 2400, a0, a0 + math.pi / 16); c.close_path()
        c.fill()
    elif pad == 'pontos':
        off = (gt * 20) % 60
        for y in range(-60, H + 60, 60):
            for x in range(0, W + 60, 60):
                c.arc(x + (30 if (y // 60) % 2 else 0), y + off, 6, 0, 2 * math.pi); c.new_sub_path()
        c.fill()
    elif pad == 'grade':
        off = (gt * 15) % 90; c.set_line_width(3)
        for x in range(0, W + 90, 90): c.move_to(x, 0); c.line_to(x, H)
        for y in range(-90, H + 90, 90): c.move_to(0, y + off); c.line_to(W, y + off)
        c.stroke()
    elif pad == 'listras':
        off = (gt * 30) % 120
        for x in range(-H, W + 120, 120):
            c.move_to(x + off, 0); c.line_to(x + off + 60, 0); c.line_to(x + off + 60 + H, H); c.line_to(x + off + H, H); c.close_path()
        c.fill()
    c.restore()

def particulas_fundo(c, f, ctx):
    """partículas flutuando devagar no fundo: "particulas": "poeira" | "brilhos" | "bolhas" """
    import random
    forma = f['particulas']; cor = ctx.tema.cor(f.get('cor_particulas', 'branca')); a0 = f.get('alfa_particulas', .35)
    rnd = random.Random(3); gt = ctx.gt
    for i in range(f.get('n_particulas', 28)):
        x0, y0 = rnd.uniform(0, W), rnd.uniform(0, H); v = rnd.uniform(18, 55); sz = rnd.uniform(4, 12) * (1.6 if forma == 'brilhos' else 1)
        y = (y0 - gt * v) % (H + 60) - 30; x = x0 + 25 * math.sin(gt * rnd.uniform(.3, .8) + i)
        a = a0 * (.55 + .45 * math.sin(gt * rnd.uniform(1, 2.5) + i))
        EL._particula(c, 'brilhos' if forma == 'brilhos' else 'bolhas', x, y, sz, cor, a)

def camera(sc, ctx):
    z, foco = 1.0, (W / 2, H / 2)
    for mv in sc['spec'].get('camera', []):
        t0 = ctx.t0(mv)
        if ctx.lt < t0: continue
        k = eio((ctx.lt - t0) / mv.get('dur', .5))
        if 'foco' in mv: foco = (lerp(foco[0], mv['foco'][0], k), lerp(foco[1], mv['foco'][1], k))
        z = lerp(z, mv.get('zoom', z), k)
    if not sc['spec'].get('camera_fixa'): z *= 1 + .03 * ctx.lt / max(1, sc['dur'])     # empurrão sutil
    eventos = []
    for ef in sc['spec'].get('efeitos', []):
        t0 = ctx.t0(ef)
        if ef['tipo'] == 'zoom_punch': z *= E.zoom_punch(ctx.lt, t0, ef.get('forca', .12))
        if ef['tipo'] == 'impacto': eventos.append(dict(tipo='impacto', t=t0, forca=ef.get('forca', 16)))
    for w in sc['spec'].get('enfase', []):
        try: eventos.append(dict(tipo='impacto', t=T.palavra(sc, w), forca=14))
        except KeyError: pass
    return z, foco, E.tremida(ctx.lt, eventos)

def legenda(c, v, sc, gt):
    tema = v.tema; L = dict(tema.leg); L.update(sc['spec'].get('legenda', {}) if isinstance(sc['spec'].get('legenda'), dict) else {})
    if sc['spec'].get('legenda') is False or v.spec.get('legendas') is False: return
    dest = {T.norm(w) for w in sc['spec'].get('destaques', [])}
    words = sc['gwords']; n = L.get('por_bloco', 3); blocos, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) == n or w[0][-1] in ',.?!:': blocos.append(cur); cur = []
    if cur: blocos.append(cur)
    font = tema.fonte_titulo
    for ch in blocos:
        if not (ch[0][1] - .05 <= gt < ch[-1][2] + .25): continue
        size = L['tamanho']; caixa = L.get('caixa', 'alta')
        labs = [w[0].upper() if caixa == 'alta' else w[0].lower() if caixa == 'baixa' else w[0] for w in ch]
        ws = [text_w(c, l, size, font) for l in labs]; gap = size * .4; total = sum(ws) + gap * (len(ws) - 1)
        if total > W - 90:
            size *= (W - 90) / total; ws = [text_w(c, l, size, font) for l in labs]; gap = size * .4; total = sum(ws) + gap * (len(ws) - 1)
        x = (W - total) / 2
        for (wd, s0, e0), lab, wv in zip(ch, labs, ws):
            if gt >= s0 - .05:
                pop = ease_out_back((gt - s0) / .15) if gt < s0 + .15 else 1
                on = s0 <= gt < e0 + .05
                cor = tema.cor('destaque') if T.norm(wd) in dest else tema.cor(L['ativa']) if on and L.get('ativa') else tema.cor(L['cor'])
                text(c, lab, x + wv / 2, L['y'], size, cor, stroke=size * .13, scale=(.85 + .15 * pop) * (1.06 if on else 1),
                     font=font, scol=tema.cor(L.get('contorno', 'escura')))
            x += wv + gap
        break

def transicao(c, v, i, lt, dur):
    tipo = v.cenas[i]['spec'].get('transicao', v.tema.d['transicao'])
    cor = v.tema.cor(v.tema.d['cor_transicao'])
    primeira, ultima = i == 0, i == len(v.cenas) - 1
    prox = None if ultima else v.cenas[i + 1]['spec'].get('transicao', v.tema.d['transicao'])
    if tipo == 'faixa' and not primeira and lt < .22:
        c.rectangle(W * eio(lt / .22), 0, W, H); c.set_source_rgb(*cor); c.fill()
    if prox == 'faixa' and lt > dur - .16:
        c.rectangle(0, 0, W * eio((lt - (dur - .16)) / .16), H); c.set_source_rgb(*cor); c.fill()
    if tipo == 'fade' and not primeira and lt < .25:
        c.set_source_rgba(*cor, 1 - lt / .25); c.paint()
    if prox == 'fade' and lt > dur - .2:
        c.set_source_rgba(*cor, (lt - (dur - .2)) / .2); c.paint()

def desenhar_capa(v, c, surf):
    """capa do vídeo: o campo "capa" do video.json; sem ele, o fim da primeira cena sem legenda"""
    cp = v.spec.get('capa')
    if not cp:
        sc = v.cenas[0]; desenhar_cena(v, 0, sc['start'] + sc['dur'] - .25, c, surf, legenda_=False, transicao_=False); return
    cena = dict(id='capa', start=0, dur=99, words=[], gwords=[], spec=dict(cp, camera_fixa=True))
    ctx = EL.Ctx(cena, 30.0, cp.get('t', 1.2), v.tema, v.pasta)
    fundo(c, cp.get('fundo', v.cenas[0]['spec'].get('fundo')), ctx)
    for el in cp.get('elementos', []): EL.desenhar(c, dict(el, entrada='nenhuma'), ctx)
    if cp.get('etiqueta'):
        et = cp['etiqueta'] if isinstance(cp['etiqueta'], dict) else {'texto': cp['etiqueta']}
        EL.desenhar(c, dict({'tipo': 'etiqueta', 'y': 300, 'tamanho': 70, 'idle': 'nenhum'}, **et, entrada='nenhuma'), ctx)
    if cp.get('titulo'):
        linhas = cp['titulo'] if isinstance(cp['titulo'], list) else [cp['titulo']]
        EL.desenhar(c, {'tipo': 'texto', 'linhas': linhas, 'y': cp.get('y_titulo', 1400), 'tamanho': cp.get('tamanho_titulo', 128),
                        'cor': cp.get('cor_titulo', 'branca'), 'cor_destaque': cp.get('cor_destaque', 'amarela'),
                        'contorno': cp.get('contorno_titulo', 12), 'caixa': cp.get('caixa', 'alta'), 'entrada': 'nenhuma', 'idle': 'nenhum'}, ctx)
    if cp.get('subtitulo'):
        EL.desenhar(c, {'tipo': 'texto', 'texto': cp['subtitulo'], 'y': cp.get('y_subtitulo', 1640), 'tamanho': cp.get('tamanho_subtitulo', 50),
                        'cor': cp.get('cor_subtitulo', 'amarela'), 'contorno': 7, 'largura': 940, 'entrada': 'nenhuma', 'idle': 'nenhum'}, ctx)

def desenhar_cena(v, i, gt, c, surf, legenda_=True, transicao_=True):
    sc = v.cenas[i]; spec = sc['spec']; lt = gt - sc['start']
    ctx = EL.Ctx(sc, lt, gt, v.tema, v.pasta)
    z, (fx, fy), (tx, ty) = camera(sc, ctx)
    # zoom de entrada (a cena chega "de longe") quando a transição é zoom
    if spec.get('transicao', v.tema.d['transicao']) == 'zoom' and i > 0 and lt < .3: z *= 1 + .5 * (1 - eout(lt / .3))
    c.save(); c.translate(fx + tx, fy + ty); c.scale(z, z); c.translate(-fx, -fy)
    fundo(c, spec.get('fundo'), ctx)
    for el in spec.get('elementos', []):
        if not el.get('fixo'): EL.desenhar(c, el, ctx)
    c.restore()
    for el in spec.get('elementos', []):
        if el.get('fixo'): EL.desenhar(c, el, ctx)
    for ef in spec.get('efeitos', []):
        t0 = ctx.t0(ef); tp = ef['tipo']
        if tp == 'flash': E.flash(c, lt, t0, ef.get('dur', .24))
        elif tp == 'glitch': E.glitch(c, surf, lt, t0, ef.get('dur', .35))
        elif tp == 'estrelas': E.estrelas(c, lt, t0, ef.get('pontos'), gt)
        elif tp == 'confete': E.confete(c, lt, t0, ef.get('x', W / 2), ef.get('y', 900))
        elif tp == 'escurecer':
            t1 = ctx.t1(ef, t0); a = ef.get('alfa', .6) * clamp01((lt - t0) / .3)
            if t1 is not None: a *= 1 - clamp01((lt - t1) / .3)
            E.dim(c, a)
    if legenda_: legenda(c, v, sc, gt)
    if transicao_: transicao(c, v, i, lt, sc['dur'])
