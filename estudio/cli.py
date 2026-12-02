"""Linha de comando do video-explicativo. Rode a partir da pasta do projeto (onde ficam videos/, props/, marcas/).

  python -m estudio.cli listar                          -> props, elementos, marcas, vídeos, efeitos
  python -m estudio.cli props [saida.png]               -> folha com todos os props (cache/props.png)
  python -m estudio.cli prop <nome>                     -> props/<nome>/preview.png + preview.mp4
  python -m estudio.cli marca <id>                      -> marcas/<id>/preview.png (cores e fonte aplicadas)
  python -m estudio.cli quadros <video> [t1,t2,...]     -> videos/<v>/teste/quadros.png (não gasta crédito)
  python -m estudio.cli capa <video>                    -> videos/<v>/saida/capa.png + capa.jpg (capa pras redes)
  python -m estudio.cli custo <video>                   -> créditos que a voz ainda vai gastar
  python -m estudio.cli render <video> [--sem-voz]      -> videos/<v>/saida/<v>.mp4
  python -m estudio.cli vozes                           -> vozes da conta ElevenLabs
  python -m estudio.cli voz-teste <voice_id> "<frase>" ['{"stability":0.7,"style":0}'] [saida.mp3]
                                                        -> cache/voz-teste.mp3 (gasta só a frase)
"""
import os, sys, math, subprocess, shutil
if __package__ in (None, ''):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); __package__ = 'estudio'
from .base import nova_tela, raiz_projeto, RAIZ_PLUGIN, find_ffmpeg, pasta_de, text, hexc, INK, W, H, FPS

def _nomes(tipo):
    out = set()
    for raiz in (raiz_projeto(), RAIZ_PLUGIN):
        d = os.path.join(raiz, tipo)
        if os.path.isdir(d): out |= {n for n in os.listdir(d) if os.path.isdir(os.path.join(d, n))}
    return sorted(out)

def cmd_listar():
    from .props import PROPS, carregar_locais; from .elementos import DESENHOS; from .tema import PADRAO
    carregar_locais()
    print("props:", sorted(PROPS)); print("elementos:", sorted(DESENHOS)); print("marcas:", _nomes('marcas'))
    print("vídeos:", _nomes('videos')); print("cores do tema:", sorted(PADRAO['cores']))
    print("efeitos:", ['flash', 'glitch', 'zoom_punch', 'impacto', 'estrelas', 'confete', 'escurecer'])
    print("fundos (padrao):", ['raios', 'pontos', 'grade', 'listras']); print("transições:", ['faixa', 'corte', 'fade', 'zoom'])
    print("entradas:", ['pop', 'cair', 'subir', 'esquerda', 'direita', 'fade', 'crescer', 'digitar', 'nenhuma'])
    print("idle:", ['flutuar', 'balancar', 'pulsar', 'girar', 'nenhum'])

def cmd_props(saida=None):
    from . import props as P
    P.carregar_locais(); nomes = sorted(P.PROPS); cols = 6; rows = math.ceil(len(nomes) / cols)
    s, c = nova_tela(cols * 300, rows * 340); c.set_source_rgb(*hexc('#f4ede2')); c.paint()
    for i, n in enumerate(nomes):
        x = (i % cols) * 300 + 150; y = (i // cols) * 340 + 150
        c.save(); c.translate(x, y); c.scale(.85, .85); P.desenhar(c, n, 1.3); c.restore()
        text(c, n, x, y + 160, 28, INK)
    saida = saida or os.path.join(raiz_projeto(), 'cache', 'props.png'); os.makedirs(os.path.dirname(saida), exist_ok=True)
    s.write_to_png(saida); print(saida)

def cmd_prop(nome):
    from . import props as P
    pasta = pasta_de('props', nome); png = os.path.join(pasta, 'preview.png'); mp4 = os.path.join(pasta, 'preview.mp4')
    def quadro(c, t):
        c.set_source_rgb(*hexc('#f4ede2')); c.paint(); c.save(); c.translate(270, 270); c.scale(1.6, 1.6)
        P.desenhar(c, nome, t); c.restore()
    s, c = nova_tela(540, 540); quadro(c, 1.0); s.write_to_png(png)
    pr = subprocess.Popen([find_ffmpeg(), '-nostdin', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', '540x540',
                           '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '22', '-pix_fmt', 'yuv420p', mp4],
                          stdin=subprocess.PIPE)
    for f in range(FPS * 3):
        c.save(); quadro(c, f / FPS); c.restore(); s.flush(); pr.stdin.write(bytes(s.get_data()))
    pr.stdin.close(); pr.wait(); print(png); print(mp4)

def cmd_marca(mid):
    """amostra da marca: fundo, etiquetas, chat, CTA e legenda com as cores e a fonte dela"""
    from .video import fundo, legenda
    from .tema import Tema
    from . import elementos as EL
    tema = Tema(None, mid)
    cena = dict(id='amostra', start=0, dur=5, words=[], gwords=[('ASSIM', 0, .4), ('FICA', .4, .8), ('A', .8, 1), ('LEGENDA', 1, 1.5)],
                spec={'elementos': []})
    ctx = EL.Ctx(cena, 3.0, 3.0, tema, os.getcwd())
    s, c = nova_tela(); fundo(c, {'cor': 'fundo'}, ctx)
    els = [{'tipo': 'etiqueta', 'texto': tema.marca.get('nome', mid), 'estilo': 'primaria', 'y': 200},
           {'tipo': 'texto', 'linhas': ['Um título com', '*destaque*'], 'y': 420, 'tamanho': 92},
           {'tipo': 'chat', 'rotulo': 'Cliente:', 'texto': 'Quero saber mais!', 'resposta': 'Respondido', 'y': 760, 'largura': 820},
           {'tipo': 'lista', 'itens': ['Primeiro item', 'Segundo item'], 'marcador': 'check', 'cor': 'primaria', 'y': 1060},
           {'tipo': 'cta', 'titulo': tema.marca.get('cta', 'Saiba mais'), 'subtitulo': 'link na bio', 'y': 1240}]
    if tema.logo(): els.append({'tipo': 'imagem', 'logo': True, 'largura': 220, 'x': 900, 'y': 200})
    for el in els: EL.desenhar(c, dict(el, entrada='nenhuma'), ctx)
    cena['spec'] = {}
    class V: pass
    v = V(); v.tema = tema; v.spec = {}
    legenda(c, v, dict(cena, spec={}), 1.2)
    out = os.path.join(pasta_de('marcas', mid), 'preview.png'); s.write_to_png(out); print(out)

def cmd_quadros(ref, tempos=None):
    from .video import Video
    v = Video(ref); out, ts = v.quadros(tempos=[float(x) for x in tempos.split(',')] if tempos else None)
    print(out); print("cenas:", [(sc['id'], round(sc['start'], 2), round(sc['dur'], 2)) for sc in v.cenas])
    print("tempos:", [round(t, 2) for t in ts])

def cmd_capa(ref):
    from .video import Video
    print(Video(ref).capa())

def cmd_custo(ref):
    from .video import Video
    v = Video(ref); print(f"{v.custo_voz()} créditos ainda não gerados (o resto está no cache)")

def cmd_render(ref, *flags):
    from .video import Video
    v = Video(ref); print(v.render(gerar_voz='--sem-voz' not in flags))

def cmd_vozes():
    from .voz import vozes
    for n, i, cat, extra in vozes(): print(f"{n:<34} {i}  [{cat}] {extra}")

def cmd_voz_teste(voice_id, frase="Oi! Essa é a minha voz pro vídeo.", ajustes=None, saida=None):
    """ajustes: JSON opcional, ex. '{"stability": 0.7, "style": 0}'"""
    import json as _j
    from .voz import gerar_fala
    mp3, _ = gerar_fala(frase, voice_id, _j.loads(ajustes) if ajustes else None)
    out = saida or os.path.join(raiz_projeto(), 'cache', 'voz-teste.mp3')
    shutil.copy(mp3, out); print(out, f"({len(frase)} créditos)")

CMDS = {'listar': cmd_listar, 'props': cmd_props, 'prop': cmd_prop, 'marca': cmd_marca, 'quadros': cmd_quadros,
        'custo': cmd_custo, 'capa': cmd_capa, 'render': cmd_render, 'vozes': cmd_vozes, 'voz-teste': cmd_voz_teste}

if __name__ == '__main__':
    if len(sys.argv) < 2 or sys.argv[1] not in CMDS: sys.exit(__doc__)
    CMDS[sys.argv[1]](*sys.argv[2:])
