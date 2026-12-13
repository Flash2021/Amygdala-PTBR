"""Le texturas cooked (uexp com 1 mip embutido) do Amygdala. Uso: textura.py <pasta saida> nome [nome...]"""
import os, sys, struct, re
from PIL import Image
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UI = os.path.join(P, 'extraido', 'Amygdala', 'Content', 'StigmaStudios', 'UI')
def abre(nome):
    """devolve (bytes do uexp, inicio dos pixels, tamanho, largura, altura, formato)"""
    b = open(os.path.join(UI, nome + '.uexp'), 'rb').read()
    m = re.search(rb'PF_[A-Za-z0-9]+\0', b); fmt = m.group()[:-1].decode(); i = m.start() - 4   # int32 tamanho da string
    w, h, d = struct.unpack_from('<3i', b, i - 12)
    tam = {'PF_DXT1': 8, 'PF_DXT5': 16, 'PF_BC7': 16, 'PF_BC4': 8}.get(fmt)
    n = ((w + 3) // 4) * ((h + 3) // 4) * tam if tam else w * h * {'PF_B8G8R8A8': 4, 'PF_G8': 1}[fmt]
    # depois dos pixels vem SizeX, SizeY, SizeZ do mip
    cand = [k for k in range(m.end(), min(m.end() + 200, len(b) - n - 11)) if struct.unpack_from('<2i', b, k + n) == (w, h)]
    return b, cand, n, w, h, fmt
def imagem(nome):
    b, c, n, w, h, fmt = abre(nome); px = b[c[0]:c[0] + n]
    if fmt == 'PF_B8G8R8A8': return Image.frombytes('RGBA', (w, h), px, 'raw', 'BGRA')
    W, H = (w + 3) // 4 * 4, (h + 3) // 4 * 4
    num = {'PF_DXT1': 1, 'PF_DXT5': 3, 'PF_BC7': 7, 'PF_BC4': 4}[fmt]
    return Image.frombytes('RGBA', (W, H), px, 'bcn', num).crop((0, 0, w, h))
if __name__ == '__main__':
    os.makedirs(sys.argv[1], exist_ok=True)
    for x in sys.argv[2:]:
        b, c, n, w, h, f = abre(x); print(x, f, w, h, 'pixels', n, 'inicio', c, 'uexp', len(b))
        if c: imagem(x).save(os.path.join(sys.argv[1], x + '.png'))
