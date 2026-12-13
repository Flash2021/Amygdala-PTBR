r"""Monta a tradução PT-BR do Amygdala.
- lê dados/textos.json (namespace/chave/texto) e traducao/*.tsv (idx -> PT)
- textos iguais no original recebem a mesma tradução
- grava build/pak/Amygdala/Content/Localization/Game/{Game.locmeta, en-US/Game.locres}
  (o motor só tem dados ICU de inglês, então o PT vai no slot da cultura en-US)
- empacota build/Amygdala-Windows_PTBR_P.pak com repak (v11, mount ../../../)
"""
import os, sys, json, struct, zlib, glob, re, subprocess, shutil
sys.stdout.reconfigure(encoding='utf-8')
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CULTURA = 'en-US'

textos = json.load(open(os.path.join(P, 'dados', 'textos.json'), encoding='utf-8'))
trad_idx = {}
for f in sorted(glob.glob(os.path.join(P, 'traducao', '*.tsv'))):
    for n, linha in enumerate(open(f, encoding='utf-8').read().split('\n'), 1):
        if not linha.strip() or linha.startswith('#'): continue
        idx, pt = linha.split('\t', 1)
        idx = int(idx)
        if idx in trad_idx: sys.exit(f'idx repetido {idx} em {os.path.basename(f)}:{n}')
        trad_idx[idx] = pt.replace('\\n', '\n')

def norm(s): return s.replace('\r\n', '\n')
por_src = {}
erros = 0
for idx, pt in trad_idx.items():
    src = textos[idx]['src']
    k = norm(src)
    if k in por_src and por_src[k] != pt:
        print(f'aviso: textos iguais com traduções diferentes (idx {idx}): {src[:60]!r}')
    por_src.setdefault(k, pt)
    # checagens: tags, marcadores e formas PT-PT
    for pad in (r'\{[0-9]+\}', r'\{\{[0-9,]+\}\}', r'<Warning>', r'</>', r'<img [^>]*/>'):
        if sorted(re.findall(pad, src)) != sorted(re.findall(pad, pt)):
            print(f'ERRO tags idx {idx} ({pad}): {src[:50]!r}'); erros += 1
    if re.search(r'\b(tu|teu|tua|vós|vosso|vossa|connosco|facto|ecrã|rato)\b', pt, re.I) or re.search(r'\w-(me|te|lhe|nos|vos)\b(?!-)', pt) and re.search(r'\b(dá|diz|faz|perdoa|ajuda)-me\b', pt):
        print(f'aviso PT-PT idx {idx}: {pt[:60]!r}')
if erros: sys.exit(f'{erros} erro(s) de tags')

# entradas do locres
entradas = {}  # ns -> {key: (src, pt)}
for t in textos:
    k = norm(t['src'])
    if k not in por_src: continue
    pt = por_src[k]
    if '\r\n' in t['src']: pt = pt.replace('\r\n', '\n').replace('\n', '\r\n')
    entradas.setdefault(t['ns'], {})[t['key']] = (t['src'], pt)

def crc_ue(s):
    """FCrc::StrCrc32: cada unidade UTF-16 entra como 4 bytes LE no CRC32 padrão."""
    u = s.encode('utf-16-le')
    b = b''.join(u[i:i + 2] + b'\0\0' for i in range(0, len(u), 2))
    return zlib.crc32(b) & 0xFFFFFFFF

def fstr(s):
    if s == '': return struct.pack('<i', 0)
    try:
        b = s.encode('ascii'); return struct.pack('<i', len(b) + 1) + b + b'\0'
    except UnicodeEncodeError:
        b = s.encode('utf-16-le'); return struct.pack('<i', -(len(b) // 2 + 1)) + b + b'\0\0'

LOCRES_MAGIC = struct.pack('<4I', 0x7574140E, 0xFC034A67, 0x9D90154A, 0x1B7F37C3)
strings, idx_str = [], {}
corpo = bytearray(struct.pack('<I', len(entradas)))
n_ent = 0
for ns in sorted(entradas):
    corpo += fstr(ns) + struct.pack('<I', len(entradas[ns]))
    for key in sorted(entradas[ns]):
        src, pt = entradas[ns][key]
        if pt not in idx_str: idx_str[pt] = len(strings); strings.append(pt)
        corpo += fstr(key) + struct.pack('<Ii', crc_ue(src), idx_str[pt]); n_ent += 1
cab = LOCRES_MAGIC + struct.pack('<B', 1)  # versão 1 = Compact
off = len(cab) + 8 + len(corpo)
arr = struct.pack('<i', len(strings)) + b''.join(fstr(s) for s in strings)
locres = cab + struct.pack('<q', off) + bytes(corpo) + arr

LOCMETA_MAGIC = struct.pack('<4I', 0xA14CEE4F, 0x83554868, 0xBD464C6C, 0x7C50DA70)
culturas = ['en', CULTURA]
locmeta = LOCMETA_MAGIC + struct.pack('<B', 1) + fstr('en') + fstr('en/Game.locres') + struct.pack('<i', len(culturas)) + b''.join(fstr(c) for c in culturas)

B = os.path.join(P, 'build'); PK = os.path.join(B, 'pak')
shutil.rmtree(PK, ignore_errors=True)
LOC = os.path.join(PK, 'Amygdala', 'Content', 'Localization', 'Game')
os.makedirs(os.path.join(LOC, CULTURA))
open(os.path.join(LOC, CULTURA, 'Game.locres'), 'wb').write(locres)
open(os.path.join(LOC, 'Game.locmeta'), 'wb').write(locmeta)
print(f'traduções: {len(trad_idx)} ids, {len(por_src)} textos únicos -> {n_ent} entradas no locres ({len(strings)} strings)')

pak = os.path.join(B, 'Amygdala-Windows_PTBR_P.pak')
if os.path.exists(pak): os.remove(pak)
repak = os.path.join(P, 'ferramentas_ext', 'repak', 'repak.exe')
r = subprocess.run([repak, 'pack', '--version', 'V11', '--mount-point', '../../../', PK, pak], capture_output=True, text=True)
print(r.stdout.strip(), r.stderr.strip())
if r.returncode or not os.path.exists(pak): sys.exit('falha no repak')
print('pak:', pak, os.path.getsize(pak), 'bytes')
