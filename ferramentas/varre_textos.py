r"""Varre os assets legados (extraido\) atrás de FText serializados:
  [int32 flags][int8 history=0][FString namespace][FString key][FString source]  -> localizável por .locres
  [int32 flags][int8 history=-1][int32 bHasCultureInvariant=1][FString texto]    -> NÃO localizável
Saída: dados\textos.json (lista única por namespace/chave) e dados\invariantes.json."""
import os, sys, struct, json, re, collections
sys.stdout.reconfigure(encoding='utf-8')
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EX = os.path.join(P, 'extraido'); OUT = os.path.join(P, 'dados'); os.makedirs(OUT, exist_ok=True)

def fstring(b, p):
    if p + 4 > len(b): return None, p
    n = struct.unpack_from('<i', b, p)[0]; p += 4
    if n == 0: return '', p
    if 0 < n < 20000:
        raw = b[p:p + n]
        if len(raw) != n or raw[-1] != 0: return None, p
        try: s = raw[:-1].decode('utf-8')
        except UnicodeDecodeError:
            try: s = raw[:-1].decode('latin-1')
            except Exception: return None, p
        if '\0' in s: return None, p
        return s, p + n
    if -20000 < n < 0:
        m = -n * 2; raw = b[p:p + m]
        if len(raw) != m or raw[-2:] != b'\0\0': return None, p
        try: s = raw[:-2].decode('utf-16le')
        except UnicodeDecodeError: return None, p
        if '\0' in s: return None, p
        return s, p + m
    return None, p

KEY = re.compile(r'^[0-9A-F]{32}$|^[A-Za-z0-9_\-\. ]{1,80}$')
textos = {}; inv = collections.Counter(); por_arquivo = collections.Counter()
for raiz, _, fs in os.walk(EX):
    for f in fs:
        if not f.endswith(('.uexp', '.uasset')): continue
        caminho = os.path.join(raiz, f); rel = os.path.relpath(caminho, EX)
        b = open(caminho, 'rb').read()
        # history 0 (Base) — sem pular depois de achar (falsos positivos longos escondiam textos reais)
        i = 3
        while True:
            i = b.find(b'\x00', i + 1)
            if i == -1: break
            # i = posição do byte de history; flags antes
            ns, p = fstring(b, i + 1)
            if ns is None or len(ns) > 200: continue
            key, p2 = fstring(b, p)
            if not key or not KEY.match(key): continue
            src, p3 = fstring(b, p2)
            if src is None or not src.strip(): continue
            flags = struct.unpack_from('<i', b, i - 4)[0]
            if not (0 <= flags < 0x400): continue
            k = (ns, key)
            if k not in textos:
                textos[k] = {'ns': ns, 'key': key, 'src': src, 'arquivos': [rel]}
                por_arquivo[rel] += 1
            elif rel not in textos[k]['arquivos']:
                textos[k]['arquivos'].append(rel)
        # history -1 com texto invariável
        for m in re.finditer(rb'\xff\x01\x00\x00\x00', b):
            s, p = fstring(b, m.end())
            if s and s.strip() and re.search('[A-Za-z]{3}', s): inv[(rel, s)] += 1
lst = sorted(textos.values(), key=lambda t: (t['arquivos'][0], t['key']))
json.dump(lst, open(os.path.join(OUT, 'textos.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump([{'arquivo': a, 'texto': s} for (a, s) in sorted(inv)], open(os.path.join(OUT, 'invariantes.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
srcs = {t['src'] for t in lst}
print(f'textos localizáveis: {len(lst)} (únicos por conteúdo: {len(srcs)}, {sum(len(s) for s in srcs)} caracteres)')
print(f'textos invariáveis (não traduzíveis por locres): {len(inv)}')
pasta = collections.Counter()
for t in lst: pasta['/'.join(t['arquivos'][0].replace('\\', '/').split('/')[:3])] += 1
for k, v in pasta.most_common(25): print(f'  {v:5d} {k}')
