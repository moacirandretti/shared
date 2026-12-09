"""
svg_utils.py - Utilitários para geração de SVGs educativos estilo Excalidraw

Este módulo fornece funções para criar SVGs com:
- Fundo escuro com grid
- Fontes Virgil (handwriting) e JetBrains Mono embutidas
- Cards, setas animadas, badges, personagens
- Ícones Feather integrados

Uso:
    from svg_utils import svg_header, svg_footer, card, animated_line, person, badge

Dependências de fonte:
    - /tmp/Virgil.woff2
    - /tmp/JetBrainsMono-Regular.ttf
"""
import math
import html as _html
import base64
import urllib.request
import re

# ---------------------------------------------------------------------------
# Escape HTML
# ---------------------------------------------------------------------------
def e(text):
    """Escape HTML - use em todo texto dinâmico."""
    return _html.escape(str(text)) if text else ""

# ---------------------------------------------------------------------------
# Carregamento de fontes
# ---------------------------------------------------------------------------
def _load_font_base64(path):
    """Carrega uma fonte e retorna como base64."""
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("ascii")

# Carregar fontes no momento do import
try:
    VIRGIL_B64 = _load_font_base64("/tmp/Virgil.woff2")
except FileNotFoundError:
    raise FileNotFoundError(
        "Fonte Virgil não encontrada em /tmp/Virgil.woff2\n"
        "Execute: curl -L -o /tmp/Virgil.woff2 'https://excalidraw.com/Virgil.woff2'"
    )

try:
    JBMONO_B64 = _load_font_base64("/tmp/JetBrainsMono-Regular.ttf")
except FileNotFoundError:
    raise FileNotFoundError(
        "Fonte JetBrains Mono não encontrada em /tmp/JetBrainsMono-Regular.ttf\n"
        "Execute: curl -L -o /tmp/JetBrainsMono-Regular.ttf "
        "'https://github.com/JetBrains/JetBrainsMono/raw/master/fonts/ttf/JetBrainsMono-Regular.ttf'"
    )

# ---------------------------------------------------------------------------
# Estrutura do SVG
# ---------------------------------------------------------------------------
def svg_header(w, h):
    """Abre o SVG com fundo escuro, grid, markers e CSS."""
    fonts = (
        f'@font-face {{font-family: "Virgil"; src: url("data:font/woff2;base64,{VIRGIL_B64}") format("woff2");}}\n'
        f'@font-face {{font-family: "JetBrains Mono"; src: url("data:font/truetype;base64,{JBMONO_B64}") format("truetype");}}\n'
    )
    css = (
        '.titulo{font-family:"Virgil";font-size:32px;fill:#F5C518;font-weight:bold}\n'
        '.subtitulo{font-family:"Virgil";font-size:17px;fill:#00D4FF}\n'
        '.narrador{font-family:"Virgil";font-size:13px;fill:#CCCCCC}\n'
        '.personagem{font-family:"Virgil";font-size:13px;fill:#FFD700;font-weight:bold}\n'
        '.fala{font-family:"Virgil";font-size:12px;fill:#FFFFFF;font-style:italic}\n'
        '.label{font-family:"Virgil";font-size:12px;fill:#AAAAAA}\n'
        '.tecnico{font-family:"JetBrains Mono";font-size:11px;fill:#A8FF78}\n'
        '.endpoint{font-family:"JetBrains Mono";font-size:11px;fill:#00D4FF}\n'
        '.tabela{font-family:"JetBrains Mono";font-size:11px;fill:#FF9800;font-weight:bold}\n'
        '.campo{font-family:"JetBrains Mono";font-size:10px;fill:#E0E0E0}\n'
        '.status-ok{font-family:"JetBrains Mono";font-size:11px;fill:#4CAF50;font-weight:bold}\n'
        '.status-err{font-family:"JetBrains Mono";font-size:11px;fill:#F44336;font-weight:bold}\n'
        '.status-run{font-family:"JetBrains Mono";font-size:11px;fill:#FF9800;font-weight:bold}\n'
        '.status-pend{font-family:"JetBrains Mono";font-size:11px;fill:#9C27B0;font-weight:bold}\n'
    )
    markers = (
        '<marker id="arrow-cyan" markerWidth="10" markerHeight="7" refX="9" refY="3.5" orient="auto">'
        '<polygon points="0 0, 10 3.5, 0 7" fill="#00D4FF"/></marker>\n'
        '<marker id="arrow-orange" markerWidth="10" markerHeight="7" refX="9" refY="3.5" orient="auto">'
        '<polygon points="0 0, 10 3.5, 0 7" fill="#FF9800"/></marker>\n'
        '<marker id="arrow-green" markerWidth="10" markerHeight="7" refX="9" refY="3.5" orient="auto">'
        '<polygon points="0 0, 10 3.5, 0 7" fill="#4CAF50"/></marker>\n'
        '<marker id="arrow-red" markerWidth="10" markerHeight="7" refX="9" refY="3.5" orient="auto">'
        '<polygon points="0 0, 10 3.5, 0 7" fill="#F44336"/></marker>\n'
        '<marker id="arrow-purple" markerWidth="10" markerHeight="7" refX="9" refY="3.5" orient="auto">'
        '<polygon points="0 0, 10 3.5, 0 7" fill="#9C27B0"/></marker>\n'
        '<marker id="arrow-yellow" markerWidth="10" markerHeight="7" refX="9" refY="3.5" orient="auto">'
        '<polygon points="0 0, 10 3.5, 0 7" fill="#F5C518"/></marker>\n'
        '<marker id="arrow-pink" markerWidth="10" markerHeight="7" refX="9" refY="3.5" orient="auto">'
        '<polygon points="0 0, 10 3.5, 0 7" fill="#E91E63"/></marker>\n'
        '<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">'
        '<path d="M 40 0 L 0 0 0 40" fill="none" stroke="#ffffff08" stroke-width="0.5"/>'
        '</pattern>\n'
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">\n'
        '<defs>\n<style>\n' + fonts + css + '</style>\n' + markers + '</defs>\n'
        f'<rect width="{w}" height="{h}" fill="#0d0d0d"/>\n'
        f'<rect width="{w}" height="{h}" fill="url(#grid)"/>'
    )

def svg_footer():
    """Fecha a tag </svg>."""
    return "</svg>"

# ---------------------------------------------------------------------------
# Elementos animados
# ---------------------------------------------------------------------------
def animated_line(x1, y1, x2, y2, color="#00D4FF", marker="arrow-cyan", dur="1.2s",
                  dash=8, gap=4, label=None, label_color=None):
    """Seta animada com stroke-dashoffset."""
    total = dash + gap
    out = (
        f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
        f'stroke="{color}" stroke-width="2.5" stroke-dasharray="{dash} {gap}" '
        f'marker-end="url(#{marker})">'
        f'<animate attributeName="stroke-dashoffset" from="{total}" to="0" '
        f'dur="{dur}" repeatCount="indefinite"/></line>'
    )
    if label:
        mx, my = (x1 + x2) // 2, (y1 + y2) // 2 - 8
        lc = label_color or color
        out += (
            f'\n<text x="{mx}" y="{my}" text-anchor="middle" '
            f'font-family="Virgil" font-size="11" fill="{lc}">{e(label)}</text>'
        )
    return out

def animated_path(d, color="#00D4FF", marker="arrow-cyan", dur="1.5s", dash=8, gap=4):
    """Path animado para setas curvas."""
    return (
        f'<path d="{d}" fill="none" stroke="{color}" stroke-width="2.5" '
        f'stroke-dasharray="{dash} {gap}" marker-end="url(#{marker})">'
        f'<animate attributeName="stroke-dashoffset" from="{dash+gap}" to="0" '
        f'dur="{dur}" repeatCount="indefinite"/></path>'
    )

# ---------------------------------------------------------------------------
# Cards e containers
# ---------------------------------------------------------------------------
def card(x, y, w, h, title, rows, stroke="#00D4FF", fill="#0d1a2e",
         pulse=False, title_class="tabela"):
    """Card de dados com título e linhas de texto."""
    out = (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="2" rx="8" ry="8"'
    )
    if pulse:
        out += (
            f'><animate attributeName="stroke-width" values="2;4;2" '
            f'dur="1.5s" repeatCount="indefinite"/></rect>\n'
        )
    else:
        out += "/>\n"
    out += f'<text x="{x+10}" y="{y+20}" class="{title_class}">{e(title)}</text>\n'
    cy = y + 38
    for cls, txt in rows:
        out += f'<text x="{x+10}" y="{cy}" class="{cls}">{e(txt)}</text>\n'
        cy += 16
    return out

# ---------------------------------------------------------------------------
# Personagens e elementos visuais
# ---------------------------------------------------------------------------
def person(cx, cy, name, color="#FFD700", subtitle=None, speech=None):
    """Personagem com círculo, nome e balão opcional."""
    out = (
        f'<circle cx="{cx}" cy="{cy}" r="30" fill="{color}" stroke="#ffffff22" stroke-width="1">'
        f'<animate attributeName="opacity" values="1;0.85;1" dur="3s" repeatCount="indefinite"/>'
        '</circle>\n'
        f'<text x="{cx}" y="{cy+5}" text-anchor="middle" font-family="Virgil" '
        f'font-size="14" fill="#0d0d0d" font-weight="bold">{e(name[:2])}</text>\n'
        f'<text x="{cx}" y="{cy+50}" text-anchor="middle" class="personagem">{e(name)}</text>'
    )
    if subtitle:
        out += (
            f'\n<text x="{cx}" y="{cy+66}" text-anchor="middle" '
            f'class="label">{e(subtitle)}</text>'
        )
    if speech:
        bw = max(len(speech) * 7, 100)
        bx = cx - bw // 2
        by = cy - 60
        out += (
            f'\n<rect x="{bx}" y="{by}" width="{bw}" height="24" '
            f'fill="#222222" stroke="#555555" stroke-width="1" rx="4"/>'
            f'\n<polygon points="{cx-5},{by+24} {cx+5},{by+24} {cx},{by+34}" fill="#222222"/>'
            f'\n<text x="{cx}" y="{by+16}" text-anchor="middle" class="fala">{e(speech)}</text>'
        )
    return out

def badge(x, y, text, color):
    """Pastilha colorida de label."""
    w = len(text) * 7.5 + 12
    return (
        f'<rect x="{x}" y="{y-13}" width="{w}" height="17" fill="{color}" rx="4"/>\n'
        f'<text x="{x+6}" y="{y}" font-family="JetBrains Mono" font-size="10" '
        f'fill="#0d0d0d" font-weight="bold">{e(text)}</text>'
    )

def divider(x, y, w, label, color="#444444"):
    """Linha divisória tracejada com label."""
    return (
        f'<line x1="{x}" y1="{y}" x2="{x+w}" y2="{y}" '
        f'stroke="{color}" stroke-width="1" stroke-dasharray="4 4"/>\n'
        f'<text x="{x + w//2}" y="{y-5}" text-anchor="middle" '
        f'font-family="Virgil" font-size="11" fill="{color}">{e(label)}</text>'
    )

# ---------------------------------------------------------------------------
# Ícones
# ---------------------------------------------------------------------------
def feather(name, x, y, size=40, color="#00D4FF", stroke_width=2):
    """
    Baixa e incorpora um ícone Feather redimensionado.
    
    Args:
        name: nome do arquivo sem .svg (ex: 'database', 'server', 'zap')
        x, y: posição
        size: tamanho (original é 24x24)
        color: cor do stroke
        stroke_width: espessura do traço
    
    Ícones úteis: database, server, cloud, zap, git-branch, cpu, clock,
                  users, alert-triangle, check-circle, x-circle, inbox,
                  send, layers, lock, unlock, activity, file-text
    """
    url = f"https://raw.githubusercontent.com/feathericons/feather/main/icons/{name}.svg"
    try:
        with urllib.request.urlopen(url, timeout=5) as r:
            svg_content = r.read().decode()
        # Extrair apenas os paths/shapes internos
        inner = re.sub(r'<svg[^>]*>', '', svg_content)
        inner = re.sub(r'</svg>', '', inner).strip()
        # Escalar de 24x24 para o tamanho desejado
        scale = size / 24
        return f'''<g transform="translate({x},{y}) scale({scale})"
                     stroke="{color}" stroke-width="{stroke_width}"
                     fill="none" stroke-linecap="round" stroke-linejoin="round">
                     {inner}
                   </g>'''
    except Exception:
        # Fallback: círculo simples se não conseguir baixar
        return f'<circle cx="{x + size//2}" cy="{y + size//2}" r="{size//2}" stroke="{color}" fill="none"/>'

def arrow(x1, y1, x2, y2, color="#00D4FF", marker="arrow-cyan"):
    """Seta estática simples (sem animação)."""
    return (
        f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
        f'stroke="{color}" stroke-width="2" marker-end="url(#{marker})"/>'
    )
