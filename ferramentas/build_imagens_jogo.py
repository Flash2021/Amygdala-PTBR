"""Refaz em PT-BR as 8 telas com texto desenhado (apresentacoes + aviso) e monta o container _P (IoStore).
Precisa de Pillow e numpy (venv). Blocos DXT5 que nao mudaram ficam identicos ao original."""
import os, sys, io, shutil, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textura import P, UI, abre, imagem
VF = os.path.join(P, 'pak_orig', 'Amygdala', 'Content', 'AdvancedTutorialPro', 'Fonts', 'OpenSans-VariableFont_wdth_wght.ufont')
VER = 'UE5_3'
DADOS = open(VF, 'rb').read()
def fonte(px, peso=300, larg=88):
    f = ImageFont.truetype(io.BytesIO(DADOS), px)
    ordem = [(a['name'] if isinstance(a['name'], str) else a['name'].decode()) for a in f.get_variation_axes()]
    f.set_variation_by_axes([peso if 'eight' in n else larg for n in ordem]); return f
DATA = 'AMYGDALA 1994.07.31'; ANO = 'ANOMALIA DO PESADELO'; SOB = 'SOBERANO DO PESADELO'
TELAS = {
 'JUDGE_intro': ('JUIZ ABSOLUTO', 'AQUELE QUE ZELA PELA AMYGDALA', 'ABENÇOADO PELO GRANDE MONÓLITO', DATA),
 'BEAUTY_intro': ('BELEZA', 'BELEZA É TUDO', ANO, DATA),
 'BIGHEAD_intro2_fix': ('A CABEÇA GRANDE', 'A CABEÇA GRANDE QUE NÃO ENXERGA', ANO, DATA),
 'ETA_intro': ('O ORÁCULO ETA', 'CONHECIMENTO IMÓVEL', SOB, DATA),
 'grammophone_intro': ('GRAMOFONE ANTIGO', 'EM BUSCA DO VINIL', SOB, DATA),
 'KNOWDLEGE_intro': ('DEVORADOR DE CONHECIMENTO', 'MUITAS BOCAS FAMINTAS POR CONHECIMENTO', ANO, DATA),
 'MONOLITH_intro': ('O GRANDE MONÓLITO', 'O CRIADOR', 'MONÓLITO', 'INFINITO'),
}
AVISO = [(('Aviso',), 283), (('Este jogo contém imagens que podem causar desconforto ou reações adversas em pessoas',
  'fotossensíveis. Se você tem sensibilidade a luzes piscantes ou a mudanças rápidas de luz, consulte',
  'um médico antes de jogar. Jogue com cautela e pare se sentir algum mal-estar.'), 338),
 (('A exposição a certos padrões ou fundos na tela do computador, ou durante jogos, pode', 'provocar uma crise epiléptica nessas pessoas.'), 450),
 (('Este jogo contém imagens sensíveis, que podem tratar de temas emocionais ou controversos. Recomenda-se cautela, principalmente a quem é',
   'sensível a certos conteúdos. Para uma experiência melhor, avalie com cuidado a sua sensibilidade antes de continuar.'), 609),
 (('A história, todos os nomes, personagens e acontecimentos desta obra são fictícios. Qualquer semelhança com pessoas', '(vivas ou falecidas), lugares, prédios e produtos reais é mera coincidência.'), 693)]
def linha(d, cx, meio, txt, f, esp=0.0, cor=255):
    """texto centrado em cx; meio = centro vertical das maiusculas; esp = espaco extra entre letras"""
    xs = []; x = 0.0
    for c in txt: xs.append(x); x += f.getlength(c) + esp
    larg = x - esp; t, b = f.getbbox('H', anchor='ls')[1::2]; base = meio - (t + b) / 2
    if esp == 0: d.text((cx - f.getlength(txt) / 2, base), txt, font=f, fill=cor, anchor='ls'); return f.getlength(txt)
    for c, x0 in zip(txt, xs): d.text((cx - larg / 2 + x0, base), c, font=f, fill=cor, anchor='ls')
    return larg
def capa(px_cap, **k):
    """fonte cuja maiuscula tem px_cap de altura"""
    for s in range(int(px_cap * 1.2), 600):
        f = fonte(s, **k); t, b = f.getbbox('H', anchor='ls')[1::2]
        if b - t >= px_cap: return f
def compoe(fundo_a, masc):
    """branco por cima de sombra preta (fundo_a = alfa da sombra), alfa nao pre-multiplicado"""
    m = masc.astype(np.float64) / 255; a0 = fundo_a / 255; a = m + a0 * (1 - m)
    rgb = np.where(a > 0, m / np.maximum(a, 1e-6), 1.0)
    return np.dstack([rgb] * 3 + [a])
def gauss(x, s):
    k = np.exp(-0.5 * (np.arange(-3 * s, 3 * s + 1) / s) ** 2); k /= k.sum(); x = x.astype(np.float64)
    for e in (0, 1): x = np.apply_along_axis(lambda v: np.convolve(v, k, 'same'), e, x)
    return x
def limpa(orig):
    """tira o texto: reconstroi o alfa da sombra por baixo das letras (interpolacao suave)"""
    o = np.asarray(orig).astype(np.float64); txt = Image.fromarray(((o[..., :3].max(2) > 6) & (o[..., 3] > 0)).astype(np.uint8) * 255)
    m = np.asarray(txt.filter(ImageFilter.MaxFilter(9))) > 0; a = o[..., 3].copy(); ok = ~m; val = a * ok; r = a.copy(); falta = m.copy()
    g = gauss
    for s in (6, 12, 24):
        w = g(ok.astype(np.float32), s); v = g(val, s); bom = falta & (w > 0.12); r[bom] = v[bom] / w[bom]; falta &= ~bom
    s2 = g(r, 5); r[m] = s2[m]; return r
def alfa_dxt5(a):
    """blocos (n,16) de alfa -> 8 bytes cada; testa os dois modos do DXT5 e fica com o de menor erro"""
    a = a.astype(np.int64); n = len(a); lo, hi = a.min(1), a.max(1)
    i8 = np.stack([hi, lo] + [((7 - k) * hi + k * lo) // 7 for k in range(1, 7)], 1)              # a0 > a1
    meio = (a > 0) & (a < 255); l6 = np.where(meio, a, 255).min(1); h6 = np.where(meio, a, 0).max(1); sem = ~meio.any(1); l6[sem] = 0; h6[sem] = 255
    i6 = np.stack([l6, h6] + [((5 - k) * l6 + k * h6) // 5 for k in range(1, 5)] + [0 * l6, 0 * l6 + 255], 1)   # a0 <= a1
    ix, er = [], []
    for pal in (i8, i6): d = (a[:, :, None] - pal[:, None, :]) ** 2; ix.append(d.argmin(2)); er.append(d.min(2).sum(1))
    u8 = (er[0] < er[1]) & (hi > lo); idx = np.where(u8[:, None], ix[0], ix[1]); p0 = np.where(u8, hi, l6); p1 = np.where(u8, lo, h6)
    bits = (idx.astype(np.uint64) << (3 * np.arange(16, dtype=np.uint64))).sum(1, dtype=np.uint64)
    return np.concatenate([np.stack([p0, p1], 1).astype(np.uint8), bits.astype('<u8').view(np.uint8).reshape(n, 8)[:, :6]], 1)
def grava(nome, novo):
    b, c, n, w, h, fmt = abre(nome); assert fmt == 'PF_DXT5' and c == [119]; W, H = (w + 3) // 4 * 4, (h + 3) // 4 * 4
    im = Image.new('RGBA', (W, H)); im.paste(novo, (0, 0)); s = io.BytesIO(); im.save(s, 'DDS', pixel_format='DXT5'); d = s.getvalue()[128:]; assert len(d) == n
    bl = lambda i: np.pad(np.asarray(i).astype(int), ((0, H - h), (0, W - w), (0, 0))).reshape(H // 4, 4, W // 4, 4, 4).transpose(0, 2, 1, 3, 4).reshape(-1, 64)
    igual = np.abs(bl(novo.crop((0, 0, w, h))) - bl(imagem(nome))).max(1) <= 2
    A = np.frombuffer(b, np.uint8, n, c[0]).reshape(-1, 16); B = np.frombuffer(d, np.uint8).reshape(-1, 16).copy(); B[:, :8] = alfa_dxt5(bl(im)[:, 3::4] if (W, H) == (w, h) else bl(im.crop((0, 0, w, h)))[:, 3::4])
    px = np.where(igual[:, None], A, B).astype(np.uint8).tobytes(); print(f'  {nome}: {100 * igual.mean():.0f}% dos blocos iguais ao original')
    return b[:c[0]] + px + b[c[0] + n:]
S = 4   # desenha as letras em 4x e reduz
import alfabeto as ALF
_AD = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'alfabetos')
TIT_A = ALF.Alfabeto.carrega(os.path.join(_AD, 'amy_titulo')); LEG_A = ALF.Alfabeto.carrega(os.path.join(_AD, 'amy_legenda'))
def linha_alfa(M, cx, meio, txt, alf, cap, gap=None):
    """letras originais (alfabeto) centradas em cx; meio = centro vertical das maiúsculas; tudo em escala S"""
    m, yt, yb = alf.render(txt, cap * S, gap=gap)
    c = np.where(m.max(0) > 0.02)[0]; m = m[:, c[0]:c[-1] + 1]
    x = int(round(cx * S - m.shape[1] / 2)); y = int(round(meio * S - (yt + yb) / 2))
    H, W = M.shape; h, w = m.shape
    ys, xs = max(0, -y), max(0, -x)
    M[y + ys:min(H, y + h), x + xs:min(W, x + w)] = np.maximum(M[y + ys:min(H, y + h), x + xs:min(W, x + w)], m[ys:min(h, H - y), xs:min(w, W - x)])
    return m.shape[1] / S
raiz = os.path.join(P, 'build', 'img'); shutil.rmtree(raiz, ignore_errors=True); dst = os.path.join(raiz, 'Amygdala', 'Content', 'StigmaStudios', 'UI'); os.makedirs(dst)
prev = os.path.join(P, 'dados', 'imagens_pt'); os.makedirs(prev, exist_ok=True)
for nome in list(TELAS) + ['Warning_message']:
    o = imagem(nome); w, h = o.size; m = Image.new('L', (w * S, h * S), 0); d = ImageDraw.Draw(m)
    if nome in TELAS:
        t, l2, l3, l4 = TELAS[nome]; M = np.zeros((h * S, w * S), np.float32)
        gap = TIT_A.gap; cap = 54.0
        while True:   # título: as letras originais do jogo; se passar de 1400 px aperta o espaçamento, depois diminui
            mt, _, _ = TIT_A.render(t, cap, gap=gap); cc = np.where(mt.max(0) > 0.02)[0]; lt = cc[-1] - cc[0] + 1
            if lt <= 1400: break
            if gap > 45: gap -= 4
            elif cap > 46: cap -= 1
            else: sys.exit('titulo nao cabe: ' + t)
        from alfabetos_amygdala import faixas
        topo = faixas(np.asarray(o))[0][0]   # topo do título no original (o do MONÓLITO é mais baixo)
        linha_alfa(M, 810, topo + 27, t, TIT_A, cap, gap)
        linha_alfa(M, 810, 651.5, '“' + l2 + '”', LEG_A, 21.5); linha_alfa(M, 810, 677.5, l3, LEG_A, 21.5)
        if l4 == DATA:   # a data é igual em português: copia a linha original (cobertura das letras), pixel a pixel
            q = np.asarray(o).astype(np.float32); cov = q[..., :3].min(2) * q[..., 3] / 65025.0
            faixa = np.zeros_like(cov); faixa[704:730] = cov[704:730]
            M = np.maximum(M, np.kron(faixa, np.ones((S, S), np.float32)))
        else: linha_alfa(M, 810, 716.5, l4, LEG_A, 14.0)
        m = Image.fromarray(np.clip(M * 255, 0, 255).astype(np.uint8)); esp = round(gap, 1)
        fundo = limpa(o); print(nome, 'titulo', round(lt), 'px, espaco', esp)
    else:
        for ls, y in AVISO:
            f = capa(17 * S, peso=600, larg=97) if ls == ('Aviso',) else capa(16.5 * S, larg=97)
            for k, l in enumerate(ls):
                lg = linha(d, 960 * S if y >= 283 else 0, (y + 28 * k) * S, l, f); assert lg < 1780 * S, l
        fundo = np.zeros((h, w))
    r = compoe(fundo, np.asarray(m.resize((w, h), Image.BOX)))
    q = np.asarray(o); cor = np.median(q[q[..., 3] > 250][q[q[..., 3] > 250][:, :3].min(1) > 200][:, :3], 0) / 255; r[..., :3] *= cor; print('  cor do texto', np.rint(cor * 255))
    novo = Image.fromarray(np.clip(np.rint(r * 255), 0, 255).astype(np.uint8), 'RGBA'); novo.save(os.path.join(prev, nome + '.png'))
    u = grava(nome, novo); assert len(u) == os.path.getsize(os.path.join(UI, nome + '.uexp'))
    open(os.path.join(dst, nome + '.uexp'), 'wb').write(u); shutil.copyfile(os.path.join(UI, nome + '.uasset'), os.path.join(dst, nome + '.uasset'))
if '--sem-container' not in sys.argv:
    R = os.path.join(P, 'ferramentas_ext', 'retoc', 'retoc.exe'); out = os.path.join(P, 'build', 'Amygdala-Windows_PTBR_Imagens_P.utoc')
    for e in ('utoc', 'ucas', 'pak'):
        if os.path.exists(out[:-4] + e): os.remove(out[:-4] + e)
    r = subprocess.run([R, 'to-zen', '--version', VER, raiz, out], capture_output=True, text=True); print(r.stdout[-600:], r.stderr[-600:])
    if r.returncode: sys.exit('falha no retoc')
    for e in ('utoc', 'ucas', 'pak'): print(e, os.path.getsize(out[:-4] + e))
