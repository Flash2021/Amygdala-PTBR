"""Confere no cmap de cada fonte do jogo se existem todas as letras usadas na traducao (so leitura)."""
import os, sys, glob, struct
sys.stdout.reconfigure(encoding='utf-8')
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
us = set()
for f in glob.glob(os.path.join(P, 'traducao', '*.tsv')):
    for l in open(f, encoding='utf-8').read().split('\n'):
        if l.strip() and not l.startswith('#'): us |= set(l.split('\t', 1)[1])
def cmap(b):
    o = min([x for x in (b.find(m) for m in (b'\0\1\0\0\0', b'OTTO\0')) if 0 <= x < 64] or [-1])
    if o < 0: raise ValueError('sem cabecalho de fonte ' + b[:12].hex())
    n = struct.unpack_from('>H', b, o + 4)[0]; c = None; r = set()
    for i in range(n):
        tag, _, off, _ = struct.unpack_from('>4s3I', b, o + 12 + 16 * i)
        if tag == b'cmap': c = o + off
    for i in range(struct.unpack_from('>H', b, c + 2)[0]):
        pid, eid, off = struct.unpack_from('>HHI', b, c + 4 + 8 * i); s = c + off; fmt = struct.unpack_from('>H', b, s)[0]
        if pid == 1: continue
        if fmt == 4:
            k = struct.unpack_from('>H', b, s + 6)[0] // 2
            fim, ini, dl, ro = (struct.unpack_from(f'>{k}H', b, s + 14 + x) for x in (0, 2 * k + 2, 4 * k + 2, 6 * k + 2))
            for j in range(k):
                for ch in range(ini[j], min(fim[j], 0xFFFE) + 1):
                    if ro[j] == 0: g = (ch + dl[j]) & 0xFFFF
                    else:
                        p = s + 14 + 6 * k + 2 + 2 * j + ro[j] + 2 * (ch - ini[j]); g = struct.unpack_from('>H', b, p)[0] if p + 2 <= len(b) else 0
                    if g: r.add(ch)
        elif fmt == 12:
            for j in range(struct.unpack_from('>I', b, s + 12)[0]):
                a, z, _ = struct.unpack_from('>3I', b, s + 16 + 12 * j); r.update(range(a, z + 1))
    return r
print('letras usadas:', ''.join(sorted(us)))
for raiz in sys.argv[1:]:
    for d, _, fs in os.walk(raiz):
        for f in sorted(fs):
            if f.lower().endswith(('.ufont', '.ttf', '.otf')):
                try: c = cmap(open(os.path.join(d, f), 'rb').read()); print(f'{f:45} {len(c):6} faltam:', ''.join(sorted(x for x in us if ord(x) not in c)) or 'nenhuma')
                except Exception as e: print(f, 'ERRO', e)
