"""Gera dados\lista.tsv: textos visíveis (sem lixo de editor), um por linha: idx, arquivo, ns, key, texto."""
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
t = json.load(open(os.path.join(P, 'dados', 'textos.json'), encoding='utf-8'))
RUIM = ('Engine/', 'Amygdala/Content/Chameleon/', 'Amygdala/Content/Enums/', 'Amygdala/Content/AtmosphericHouse/Enums')
n = 0
with open(os.path.join(P, 'dados', 'lista.tsv'), 'w', encoding='utf-8') as o:
    for i, x in enumerate(t):
        a = x['arquivos'][0].replace('\\', '/')
        if a.startswith(RUIM): continue
        n += 1
        o.write(f"{i}\t{a.split('/')[-1]}\t{x['ns']}\t{x['key']}\t{x['src']!r}\n")
print(n)
