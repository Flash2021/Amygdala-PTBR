"""Pente fino do Amygdala (so leitura): cobertura, strings fora de FText, fontes, tamanhos e consistencia."""
import os, re, sys, json, glob, io, struct, collections
sys.stdout.reconfigure(encoding='utf-8')
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); EX = os.path.join(P, 'extraido')
T = json.load(open(os.path.join(P, 'dados', 'textos.json'), encoding='utf-8'))
tr = {}
for f in glob.glob(os.path.join(P, 'traducao', '*.tsv')):
    for l in open(f, encoding='utf-8').read().split('\n'):
        if l.strip() and not l.startswith('#'): i, t = l.split('\t', 1); tr[int(i)] = t.replace('\\n', '\n')
n = lambda s: s.replace('\r\n', '\n'); por = {n(T[i]['src']): t for i, t in tr.items()}
print('== 1. FText sem traducao (fora codigos de tecla)')
g = collections.defaultdict(list)
for i, t in enumerate(T):
    if n(t['src']) in por: continue
    a = t['arquivos'][0].replace('\\', '/')
    if a.startswith('Engine/') or '/Enums/' in a or 'UE_To_Shortcode' in a or not re.search('[A-Za-z]{2}', t['src']): continue
    g[a.split('/')[-1]].append((i, t['src'][:70].replace('\r\n', ' / ')))
for a, v in g.items(): print(a, len(v), v[:60] if 'Enum' not in a else v[:3])
print('\n== 2. Invariantes'); print(open(os.path.join(P, 'dados', 'invariantes.json'), encoding='utf-8').read()[:2500])
print('\n== 3. FString soltas com cara de frase (fora de FText)')
conh = {n(t['src']) for t in T}; achou = collections.defaultdict(set)
pad = re.compile(rb'[\x20-\x7e\r\n\xc2-\xe2\x80-\xbf]{6,}\x00')
for raiz, _, fs in os.walk(os.path.join(EX, 'Amygdala')):
    for f in fs:
        if not f.endswith('.uexp'): continue
        b = open(os.path.join(raiz, f), 'rb').read()
        if len(b) > 400e6: continue
        for m in pad.finditer(b):
            # o comprimento (int32) vem logo antes da string; testa as posicoes possiveis
            s = m.group()[:-1]; k = m.start()
            for d in range(0, 4):
                q = k + d
                if q >= 4 and struct.unpack_from('<i', b, q - 4)[0] == len(s) - d + 1: s = s[d:]; break
            else: continue
            x = s.decode('utf-8', 'replace')
            if n(x) in conh or len(x.split()) < 3 or '/' in x[:2] or re.search(r'[{};=]|::|\.uasset|Node|^\W', x): continue
            achou[x].add(f)
for x, a in sorted(achou.items(), key=lambda z: sorted(z[1])[0]): print(sorted(a)[:2], repr(x[:140]))
print('\n== 4. Fontes'); usados = set(''.join(tr.values())) - set('\n')
try:
    from fontTools.ttLib import TTFont
    for raiz, _, fs in os.walk(EX):
        for f in fs:
            if not f.endswith(('.ufont', '.ttf', '.otf')): continue
            try: c = TTFont(os.path.join(raiz, f), fontNumber=0).getBestCmap(); print(f, len(c), 'faltam:', ''.join(sorted(x for x in usados if ord(x) not in c)) or 'nenhuma')
            except Exception as e: print(f, 'erro', e)
except ImportError: print('sem fontTools')
print('\n== 5. Crescimento de tamanho')
for i, t in sorted(tr.items()):
    s = n(T[i]['src'])
    if len(s) <= 45 and len(t) > max(len(s) * 1.6, len(s) + 8): print(i, T[i]['arquivos'][0].split(os.sep)[-1], repr(s), '->', repr(t))
print('-- legendas'); [print(i, len(n(T[i]['src'])), len(t), T[i]['arquivos'][0].split(os.sep)[-1]) for i, t in sorted(tr.items()) if 1691 <= i <= 1724 and len(t) > len(n(T[i]['src'])) * 1.12]
print('\n== 6. Ortografia suspeita')
for i, t in sorted(tr.items()):
    if re.search(r'  +\S|\s[,.;!?]|\b(\w{2,}) \1\b|\bsozinho\b|\bpreso\b|\bpronto\b', t) : print(i, re.findall(r'.{0,25}(?:  +\S|\s[,.;!?]|\bsozinho\b|\bpreso\b|\bpronto\b).{0,25}', t)[:3])
