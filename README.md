# Amygdala — Tradução PT-BR

**Tradução PT-BR: Flash21** · versão 1.1 · para a versão Steam do jogo

## Baixar

👉 **[Baixe o instalador na página de Releases](https://github.com/Flash2021/Amygdala-PTBR/releases/latest)** (`Amygdala_Traducao_PTBR_v1.1.exe`).

1. Feche o jogo.
2. Execute o instalador. Ele encontra o jogo sozinho (ou selecione o executável na pasta do jogo).
3. Abra o jogo pela Steam.

Se a Steam restaurar os arquivos do jogo, é só executar o instalador de novo. Para remover, desinstale pelo Windows (Configurações > Aplicativos). Mais detalhes no [LEIAME](instalador/LEIAME.txt).

## Sobre a tradução

Tradução completa para português do Brasil.

- Menu principal, pausa e configurações
- Modo foto, álbum, inventário e itens
- Tutoriais, avisos, todas as notas, ecos e textos da história
- Legendas das cenas, finais e créditos
- Imagens com texto (aviso inicial e nomes das criaturas)

O português é instalado como um pacote extra (`_P.pak`), sem alterar os arquivos originais. O instalador tem a opção de ligar/desligar o português.

## Apoie o tradutor

A tradução é **gratuita**. Se ela te ajudou e você quiser apoiar o trabalho (totalmente opcional):

**LivePix: https://livepix.gg/flash21**

<img src="apoio_livepix.png" alt="QR code do LivePix de Flash21" width="220">

## O que tem neste repositório

| Pasta | Conteúdo |
|---|---|
| `traducao/` | `01_interface.tsv` e `02_historia.tsv` (índice ⇥ texto em PT) |
| `dados/` | Textos originais extraídos (`textos.json`, `lista.tsv`) |
| `texturas/` | Imagens com texto: `original_en/` e `pt/` |
| `ferramentas/` | Scripts Python (varredura dos textos, geração do `Game.locres` e dos pacotes, imagens) |
| `instalador/` | Script do Inno Setup, LEIAME e imagens |

Os arquivos `.tsv` são texto puro (UTF-8): uma linha por texto, `\n` marca quebra de linha.
Encontrou um erro? Abra uma *issue* dizendo onde aparece e como está.

## Como gerar a tradução a partir do código

Requer Python 3.12 e o jogo instalado.

1. Baixe [repak](https://github.com/trumank/repak) e [retoc](https://github.com/trumank/retoc) (CLI para Windows) em `ferramentas_ext/`.
2. `python ferramentas/build.py` — gera `Game.locres`, `Game.locmeta` e o pacote `_P.pak`.
3. `python ferramentas/build_imagens_jogo.py` — gera o pacote das imagens (Pillow, numpy).
4. Compile `instalador/Amygdala_PTBR.iss` no Inno Setup 6.

## Aviso

Tradução feita por fãs, gratuita e sem vínculo com as empresas detentoras do jogo.
Os direitos do jogo, dos textos originais e das imagens originais pertencem a Antonino Truisi / Stigma Studios.
Este repositório não contém o jogo: é preciso ter a versão Steam original.
