"""Tema visual do vídeo: cores, fontes e estilo da legenda. A marca (marcas/<id>/marca.json) e o campo
"tema" do video.json sobrescrevem o padrão.

Cores podem ser citadas nos elementos pelo nome ("destaque", "amarela"...) ou em hex ("#ff8a00").
"""
from .base import hexc, FT, FT2, achar, ler_json

PADRAO = {
    'cores': {
        'fundo': '#f4ede2', 'texto': '#1d1a33', 'destaque': '#ff8a00', 'primaria': '#3f6ae0',
        'amarela': '#ffc928', 'vermelha': '#e8453c', 'verde': '#1f9d55', 'azul': '#3f6ae0',
        'escura': '#1d1a33', 'branca': '#ffffff', 'painel': '#ffffff', 'suave': '#e9e2d6',
        'rosa': '#f8d7d2', 'menta': '#d3eedf', 'creme': '#f4ede2', 'noite': '#16142a',
    },
    'fonte_titulo': None,        # None = Archivo Black / Segoe UI Black
    'fonte_corpo': None,         # None = Poppins / Segoe UI
    'legenda': {'caixa': 'alta', 'cor': 'branca', 'ativa': 'amarela', 'contorno': 'escura',
                'tamanho': 86, 'y': 1500, 'por_bloco': 3},
    'transicao': 'faixa',        # faixa | corte | fade | zoom
    'cor_transicao': 'destaque',
}

def _mesclar(a, b):
    out = dict(a)
    for k, v in (b or {}).items():
        out[k] = _mesclar(a[k], v) if isinstance(v, dict) and isinstance(a.get(k), dict) else v
    return out

class Tema:
    def __init__(self, spec=None, marca=None):
        d = PADRAO
        self.marca = None
        if marca:
            m = ler_json(achar('marcas', marca, 'marca.json')); self.marca = m; self.marca_id = marca
            d = _mesclar(d, {k: m[k] for k in ('cores', 'fonte_titulo', 'fonte_corpo', 'legenda', 'transicao', 'cor_transicao') if k in m})
        d = _mesclar(d, spec or {})
        self.d = d
        self.fonte_titulo = d['fonte_titulo'] or FT
        self.fonte_corpo = d['fonte_corpo'] or FT2
        self.leg = d['legenda']

    def cor(self, v, padrao='texto'):
        """nome do tema, hex ou tupla -> (r, g, b)"""
        if v is None: v = padrao
        if isinstance(v, (tuple, list)): return tuple(v)
        if v in self.d['cores']: return hexc(self.d['cores'][v])
        if isinstance(v, str) and v.startswith('#'): return hexc(v)
        raise KeyError(f"cor desconhecida '{v}'. Use hex (#rrggbb) ou uma destas: {sorted(self.d['cores'])}")

    def voz(self):
        return (self.marca or {}).get('voz')

    def logo(self):
        if not self.marca or not self.marca.get('logo'): return None
        import os
        return os.path.join(os.path.dirname(achar('marcas', self.marca_id, 'marca.json')), self.marca['logo'])
