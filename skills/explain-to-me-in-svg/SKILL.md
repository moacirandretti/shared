---
name: explain-to-me-in-svg-v2
description: >
  Use quando o usuário pedir para explicar ou visualizar conceitos técnicos em SVG.
  Gera arquivos .svg educacionais (fundo escuro, tipografia handwriting, ícones limpos)
  acompanhados de .md explicativo. Regra central: uma imagem, um conceito.
---

## Quick Start

```
1. Pergunte: destino dos arquivos, referências visuais, nível do público
2. Valide fontes: ls /tmp/Virgil.woff2 /tmp/JetBrainsMono-Regular.ttf
3. Copie svg_utils.py: cp <skill_dir>/assets/svg_utils.py /tmp/
4. Crie script em /tmp/gen_<slug>.py seguindo o template
5. Execute e valide XML antes de entregar
```

---

## Perguntas obrigatórias (início)

Faça **antes** de criar qualquer arquivo:

1. **Destino:** "Onde salvar os SVGs? (ex: `docs/svg/`, raiz)" → default: `docs/svg-explainers/`
2. **Referências:** "Tem imagens de referência de estilo?" → se sim, calibrar; se não, usar estilo padrão
3. **Público:** "Iniciante ou familiarizado com o sistema?" → ajusta profundidade técnica
4. **Quantidade:** "Número específico de imagens ou quantas forem necessárias?"

---

## Processo

### 1. Coletar dados reais

**Nunca invente dados.** Explore o codebase e banco antes de criar SVGs.

```bash
# Identificar configs
find . -name "*.env" -o -name "config*.json" | grep -v node_modules | head -5

# Ler overview se existir
cat OVERVIEW*.md 2>/dev/null | head -60
```

> ⚠️ Dados servem para **ancorar conceitos**, não para criar dashboards.
> ✅ "Pipeline 91 tem deadline de 72h" — usa dado real para explicar conceito
> ❌ Tabela com "15.215 em IN_ANALYSIS, 3.740 em APPROVED" — isso é relatório

### 2. Validar fontes

```bash
ls -lh /tmp/Virgil.woff2 /tmp/JetBrainsMono-Regular.ttf 2>/dev/null || echo "BAIXAR FONTES"

# Se ausentes:
curl -L -o /tmp/Virgil.woff2 "https://excalidraw.com/Virgil.woff2"
curl -L -o /tmp/JetBrainsMono-Regular.ttf \
  "https://github.com/JetBrains/JetBrainsMono/raw/master/fonts/ttf/JetBrainsMono-Regular.ttf"
```

### 3. Copiar svg_utils.py

```bash
cp <skill_dir>/assets/svg_utils.py /tmp/
```

### 4. Criar script gerador

Cada SVG é gerado por um script Python em `/tmp/gen_<slug>.py`.

**Template obrigatório:**

```python
import sys, io, contextlib, html

sys.path.insert(0, '/tmp')
with contextlib.redirect_stdout(io.StringIO()):
    from svg_utils import *

def e(text):
    """Escape obrigatório para texto em SVG."""
    return html.escape(str(text))

OUT = "/caminho/definido/nome.svg"

# ── 4 PASSES (z-order) ──────────────────────────────────────────────────────
pass1 = []  # fundos: rects de containers
pass2 = []  # ícones: formas decorativas
pass3 = []  # setas: lines/paths
pass4 = []  # textos: sempre por cima

# ── DETECÇÃO DE COLISÃO ─────────────────────────────────────────────────────
_placed_rects = []

def place_rect(x, y, w, h, label="", *, fill="", stroke="", rx=8, extra=""):
    """Adiciona rect com detecção de colisão."""
    for r in _placed_rects:
        ox = min(x+w, r['x']+r['w']) - max(x, r['x'])
        oy = min(y+h, r['y']+r['h']) - max(y, r['y'])
        if ox > 0 and oy > 0 and ox * oy > 100:
            raise ValueError(f"COLISÃO: '{label}' com '{r['label']}'")
    _placed_rects.append({'x': x, 'y': y, 'w': w, 'h': h, 'label': label})
    attrs = f'x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}"'
    if fill:   attrs += f' fill="{fill}"'
    if stroke: attrs += f' stroke="{stroke}" stroke-width="2"'
    if extra:  attrs += f' {extra}'
    pass1.append(f'<rect {attrs}/>')

# ── SEU CÓDIGO AQUI ─────────────────────────────────────────────────────────

# Exemplo:
place_rect(40, 40, 300, 80, "header", fill="#0d1a2e", stroke="#4FC3F7")
pass2.append(feather("database", 50, 50, size=28, color="#4FC3F7"))
pass4.append(f'<text x="90" y="75" class="titulo">{e("Meu Conceito")}</text>')

# ── MONTAR E VALIDAR ────────────────────────────────────────────────────────
import xml.dom.minidom as _m

parts = [svg_header(800, 600)] + pass1 + pass2 + pass3 + pass4 + [svg_footer()]
svg = "\n".join(parts)

try:
    _m.parseString(svg.encode())
except Exception as ex:
    raise ValueError(f"XML inválido: {ex}")

if len(svg.encode()) < 200_000:
    raise ValueError(f"SVG muito pequeno ({len(svg.encode())} bytes) - fontes não embutidas?")

with open(OUT, "w") as f:
    f.write(svg)
print(f"✓ {len(svg.encode())//1024}KB → {OUT}")
```

### 5. Executar e validar

```bash
python3 /tmp/gen_<slug>.py
# Deve imprimir: ✓ XXXKB → /caminho/arquivo.svg
```

### 6. Criar markdown complementar

Para cada `nome.svg`, criar `nome.md` que **aprofunda** (não narra) o conceito:

```markdown
# Título do conceito

Parágrafo de contexto (2-3 frases).

## Como funciona

Explicação técnica detalhada, código, queries.

## Dados reais

Números e exemplos do sistema (aqui sim, não no SVG).

## Tabelas/endpoints relacionados

Lista das tabelas e APIs envolvidas.
```

---

## Regras de estilo visual

| Elemento | Especificação |
|----------|---------------|
| Fundo | `#181c24` (cinza escuro) |
| Cards | `#0d1a2e` com borda colorida, `rx="8"` |
| Texto título | Virgil 32px, `#FFFFFF` |
| Texto corpo | Virgil 18-22px, `#E0E0E0` |
| Texto código | JetBrains Mono 14px, `#4FC3F7` |
| Cores de destaque | `#FF9800` (laranja), `#4FC3F7` (azul), `#9C27B0` (roxo), `#4CAF50` (verde) |

**Regra de ícones:** pelo menos 1 ícone Feather a cada 3 elementos técnicos.

| Conceito | Ícone |
|----------|-------|
| Banco/tabela | `database` |
| API/servidor | `server` |
| Fila/mensagem | `inbox`, `send` |
| Tempo/deadline | `clock` |
| Usuário | `user` |
| Erro | `alert-triangle` |
| Sucesso | `check-circle` |
| Fluxo | `git-branch` |

---

## Funções disponíveis (svg_utils.py)

```python
svg_header(width, height)      # Abre <svg> com estilos e fontes embutidas
svg_footer()                   # Fecha </svg>
feather(name, x, y, size, color)  # Ícone Feather posicionado
arrow(x1, y1, x2, y2, color)   # Seta com marker-end
```

---

## Regras

- **Uma imagem, um conceito** — se precisar de >5 blocos, divida em 2 SVGs
- **Dados reais no markdown, conceitos no SVG** — SVG responde "como funciona?", não "quantos existem?"
- **Sempre use `place_rect()`** — nunca `pass1.append('<rect...')` direto
- **Sempre use `e()`** — para todo texto dinâmico (evita quebra de XML)
- **Valide XML antes de entregar** — o script deve passar sem erros
- **SVG >200KB** — se menor, fontes não estão embutidas

---

## Exemplo de output

Veja `assets/example.svg` para referência visual do estilo esperado.
