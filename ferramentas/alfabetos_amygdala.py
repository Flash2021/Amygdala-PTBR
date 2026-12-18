"""Alfabetos com as letras ORIGINAIS das telas de apresentação (StigmaStudios/UI/*_intro) do Amygdala.
O título e as legendas usam uma gótica fina (não a Open Sans); letras ausentes são montadas
a partir de letras da mesma fonte. Saída: ferramentas/alfabetos/<nome>/.
Uso: python alfabetos_amygdala.py [pasta_previa]"""
import os, sys
import numpy as np
F = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, F)
import alfabeto as A
from alfabeto import H0, TOPO, BAIXO, corridas, poligono
from textura import imagem

ESP_LEG = 70.0
LUZ = 'expr=np.minimum(np.minimum(r,g),b)*a/65025.0'    # branco sobre sombra preta (alfa não pré-multiplicado)
TIT = {'JUDGE_intro': 'ABSOLUTE JUDGE', 'BEAUTY_intro': 'BEAUTY', 'BIGHEAD_intro2_fix': 'THE BIG HEAD', 'ETA_intro': 'THE ETA ORACLE',
       'grammophone_intro': 'ANTIQUE GRAMOPHONE', 'KNOWDLEGE_intro': 'EATER OF KNOWLEDGE', 'MONOLITH_intro': 'THE GREAT MONOLITH'}
SUB = {'JUDGE_intro': ('“THE ONE WHO WATCHES OVER THE AMYGDALA“', 'BLESSED BY THE GREAT MONOLITH'),
       'BEAUTY_intro': ('“BEAUTY IS EVERYTHING“', 'NIGHTMARE ANOMALY'),
       'BIGHEAD_intro2_fix': ('“THE BIG HEAD THAT DOES NOT SEE“', 'NIGHTMARE ANOMALY'),
       'ETA_intro': ('“IMMOVABLE KNOWLEDGE“', 'RULER OF NIGHTMARE'),
       'grammophone_intro': ('“VINYL SEEKER“', 'RULER OF NIGHTMARE'),
       'KNOWDLEGE_intro': ('“HUNGRY FOR KNOWLEDGE FROM MANY MOUTHS“', 'NIGHTMARE ANOMALY'),
       'MONOLITH_intro': ('“THE CREATOR“', 'MONOLITH')}

def faixas(rgba):
    """linhas de texto (y0, y1, x0, x1) da tela"""
    a = rgba.astype(int); t = (a[..., :3].min(2) > 140) & (a[..., 3] > 200)
    rows = np.where(t.any(1))[0]; seg = []; s = rows[0]
    for i in range(1, len(rows)):
        if rows[i] != rows[i - 1] + 1: seg.append((s, rows[i - 1])); s = rows[i]
    seg.append((s, rows[-1]))
    out = []
    for y0, y1 in seg:
        c = np.where(t[y0:y1 + 1].any(0))[0]; out.append((y0, y1, c[0], c[-1]))
    return out

def recorta(rgba, f, m=4):
    y0, y1, x0, x1 = f
    return rgba[max(0, y0 - m):y1 + m + 1, max(0, x0 - m):x1 + m + 1]

def monta(prev=None):
    out = []
    # ---- títulos
    alf = A.Alfabeto('amy_titulo')
    for n, t in TIT.items():
        im = np.asarray(imagem(n)); fx = faixas(im)
        alf.adiciona(A.extrai(recorta(im, fx[0]), t, LUZ, k=0), f'{n} título')
    trc = alf.trc
    alf.g['V'] = A.v_de_a(alf.g['A'], trc); alf.fontes['V'] = 'A de cabeça para baixo'
    alf.g['Z'] = A.z_de_barras(alf.g['E'], alf.g['T'], trc, alf.g['E'].shape[1] * 1.05, kd=0.85); alf.fontes['Z'] = 'barras do T/E + diagonal'
    A.acentua(alf, 'ÁÃÂÇÉÊÍÓÔÕÚ', esp=0.7, alt=0.18, larg=0.45, folga=0.1, ced=0.8)
    # medido nos 7 títulos (cap 54 px): ~34 px entre letras e ~76 px entre palavras
    alf.gap = 34 / 54 * H0; alf.espaco = (76 - 34) / 54 * H0   # o render põe 1 vão + espaço entre as palavras
    alf.salva(os.path.join(F, 'alfabetos', alf.nome)); out.append(alf)
    if prev: alf.folha(os.path.join(prev, 'alfabeto_amy_titulo.png'))
    # ---- legendas e data
    alf = A.Alfabeto('amy_legenda')
    for n, (l2, l3) in SUB.items():
        im = np.asarray(imagem(n)); fx = faixas(im)
        alf.adiciona(A.extrai(recorta(im, fx[1]), l2, LUZ, k=0), f'{n} linha 2')
        alf.adiciona(A.extrai(recorta(im, fx[2]), l3, LUZ, k=0), f'{n} linha 3')
    trc = alf.trc
    alf.g['”'] = alf.g['“'][::-1, ::-1].copy()                   # aspas de fechamento: a de abertura girada
    g = alf.g['”']; h = g.shape[0]; d = np.zeros_like(g)          # leva de volta para o alto da linha
    ink = np.where(g.max(1) > 0.3)[0]; o = np.where(alf.g['“'].max(1) > 0.3)[0]
    if len(ink) and len(o): sh = o[0] - ink[0]; d[max(0, sh):h + min(0, sh)] = g[max(0, -sh):h - max(0, sh)]; alf.g['”'] = d
    alf.fontes['”'] = '“ girada'
    alf.g['Z'] = A.z_de_barras(alf.g['E'], alf.g['T'], trc, alf.g['E'].shape[1] * 1.05, kd=0.85); alf.fontes['Z'] = 'barras do T/E + diagonal'
    alf.g['P'] = A.p_de_r(alf.g['R'], trc * 0.7); alf.fontes['P'] = 'R sem a perna'
    alf.g['Q'] = A.q_de_o(alf.g['O'], trc, k=0.6); alf.fontes['Q'] = 'O + perna'
    alf.g['X'] = A.x_diagonais(alf.g['V'].shape[1] * 0.92, trc * 0.8); alf.fontes['X'] = 'diagonais do V'
    A.acentua(alf, 'ÁÃÂÇÉÊÍÓÔÕÚ', esp=0.7, alt=0.18, larg=0.45, folga=0.1, ced=0.8)
    alf.espaco = ESP_LEG  # medido: largura das linhas em inglês montadas com estas letras = largura no original
    alf.salva(os.path.join(F, 'alfabetos', alf.nome)); out.append(alf)
    if prev: alf.folha(os.path.join(prev, 'alfabeto_amy_legenda.png'))
    return out

if __name__ == '__main__':
    for a in monta(sys.argv[1] if len(sys.argv) > 1 else None):
        print(a.nome, ascii(''.join(sorted(a.g))), 'traço %.1f vão %.1f' % (a.trc, a.gap))
