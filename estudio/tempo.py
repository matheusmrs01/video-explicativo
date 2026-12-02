"""Tempo preso às palavras da narração.

Todo item com tempo aceita:
  "em": 0.8                   -> segundos desde o início da cena
  "na_palavra": "napoleao"    -> começo da palavra (sem acento/pontuação, por prefixo)
  "na_palavra": "tudo#2"      -> a 2ª vez que a palavra aparece na cena
  "atraso": 0.1               -> soma ao tempo
Fim: "ate": 1.5 | "ate": "palavra" | "ate": "fim" | "dur": 0.6
"""
import re, unicodedata

def norm(w):
    w = unicodedata.normalize('NFD', w.lower()); w = ''.join(ch for ch in w if unicodedata.category(ch) != 'Mn')
    return re.sub(r'[^a-z0-9]', '', w)

def palavra(cena, pref):
    """início (tempo local) da palavra da cena que começa com pref"""
    n = 1
    if '#' in pref: pref, n = pref.rsplit('#', 1); n = int(n)
    p = norm(pref); k = 0
    for w, a, e in cena['words']:
        if norm(w).startswith(p):
            k += 1
            if k == n: return a
    raise KeyError(f"a palavra '{pref}' (vez {n}) não está nas falas da cena '{cena.get('id', '?')}': "
                   f"{[w for w, _, _ in cena['words']]}")

def t_de(cena, ref, padrao=None):
    if ref is None: return padrao
    if isinstance(ref, (int, float)): return float(ref)
    if isinstance(ref, str): return cena['dur'] if ref == 'fim' else palavra(cena, ref)
    if isinstance(ref, dict): return t_de(cena, ref.get('na_palavra', ref.get('em')), padrao) + ref.get('atraso', 0)
    return padrao

def inicio(cena, it, padrao=0.0):
    if 'na_palavra' in it: base = palavra(cena, it['na_palavra'])
    elif 'em' in it: base = float(it['em'])
    else: base = padrao
    return base + it.get('atraso', 0)

def fim(cena, it, t0, padrao=None):
    if 'ate' in it: return t_de(cena, it['ate'])
    if 'dur' in it: return t0 + it['dur']
    return padrao
