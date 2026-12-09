"""
pdf-stack/core.py
Funções de baixo nível para download, detecção de tipo e extração de texto.

Tabelas:
  - Usa pdfplumber para extração estruturada (preserva colunas e linhas).
  - Detecta e faz merge automático de tabelas que cruzam páginas,
    usando heurística de bounding box + análise da primeira linha.
  - Este comportamento é padrão em todos os comandos que extraem tabelas.
"""
from __future__ import annotations

import hashlib
import io
import os
import sys
import tempfile
from pathlib import Path
from typing import Generator, Iterator, List, Optional
from urllib.parse import urlparse

import fitz  # PyMuPDF

try:
    import pdfplumber as _pdfplumber
    HAS_PDFPLUMBER = True
except ImportError:
    HAS_PDFPLUMBER = False


# ---------------------------------------------------------------------------
# Download / resolução de fonte
# ---------------------------------------------------------------------------

def is_url(source: str) -> bool:
    parsed = urlparse(source)
    return parsed.scheme in ("http", "https")


def download(url: str, dest: Optional[Path] = None, timeout: int = 30) -> Path:
    """Baixa um PDF de uma URL e retorna o Path do arquivo salvo."""
    try:
        import requests
    except ImportError:
        raise RuntimeError("requests não instalado. Execute: pip install requests")

    resp = requests.get(url, timeout=timeout, stream=True)
    resp.raise_for_status()

    content_type = resp.headers.get("content-type", "")
    if "pdf" not in content_type and not url.lower().endswith(".pdf"):
        print(f"[aviso] Content-Type '{content_type}' pode não ser PDF.", file=sys.stderr)

    if dest is None:
        fd, tmp_path = tempfile.mkstemp(suffix=".pdf")
        dest = Path(tmp_path)
        os.close(fd)

    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open("wb") as f:
        for chunk in resp.iter_content(chunk_size=65536):
            f.write(chunk)
    return dest


def resolve_source(source: str, cache_dir: Optional[Path] = None) -> Path:
    """
    Recebe um caminho local ou URL.
    URLs são baixadas para cache_dir (ou /tmp) e reutilizadas via hash da URL.
    """
    if not is_url(source):
        p = Path(source)
        if not p.exists():
            raise FileNotFoundError(f"Arquivo não encontrado: {source}")
        return p

    if cache_dir is None:
        cache_dir = Path(tempfile.gettempdir()) / "pdf_stack_cache"

    cache_dir.mkdir(parents=True, exist_ok=True)
    url_hash = hashlib.sha256(source.encode()).hexdigest()[:16]
    filename = Path(urlparse(source).path).name or "document.pdf"
    dest = cache_dir / f"{url_hash}_{filename}"

    if dest.exists():
        print(f"[cache] {dest.name}", file=sys.stderr)
        return dest

    print(f"[download] {source}", file=sys.stderr)
    return download(source, dest)


# ---------------------------------------------------------------------------
# Utilitários gerais
# ---------------------------------------------------------------------------

def has_text_layer(pdf_path: Path, sample_pages: int = 5) -> bool:
    """Heurística: verifica se o PDF possui camada de texto embutida."""
    doc = fitz.open(str(pdf_path))
    total = len(doc)
    sample = min(sample_pages, total)
    char_count = sum(len(doc[i].get_text().strip()) for i in range(sample))
    doc.close()
    return char_count > 50 * sample


def page_count(pdf_path: Path) -> int:
    doc = fitz.open(str(pdf_path))
    n = len(doc)
    doc.close()
    return n


def parse_page_spec(spec: str, total: int) -> List[int]:
    """
    Converte especificação de páginas em lista de índices 0-based.
    Aceita: '1', '1-10', '1,5,10', '1-5,20,30-35', 'all'
    """
    if spec.lower() == "all":
        return list(range(total))
    indices = []
    for part in spec.split(","):
        part = part.strip()
        if "-" in part:
            a, b = part.split("-", 1)
            indices.extend(range(int(a) - 1, int(b)))
        else:
            indices.append(int(part) - 1)
    return sorted(set(p for p in indices if 0 <= p < total))


# ---------------------------------------------------------------------------
# Tabelas — extração com colspan/rowspan + merge entre páginas
# ---------------------------------------------------------------------------

# Colunas/linhas com menos que estes valores são separadores visuais (bordas duplas do PDF)
_GAP_COL_PT = 10   # pontos (~3.5mm)
_GAP_ROW_PT = 4    # pontos (~1.4mm)

# Distância máxima do topo para considerar continuação de tabela da página anterior
_CONTINUATION_TOP_THRESHOLD = 150


def _snap_idx(val: float, lst: List[float], tol: float = 3.0) -> int:
    """Índice do elemento mais próximo de val em lst, dentro da tolerância."""
    best = min(range(len(lst)), key=lambda i: abs(lst[i] - val))
    return best if abs(lst[best] - val) <= tol else -1


def _extract_page_table(page, t_obj) -> List[List[str]]:
    """
    Extrai uma tabela de uma página com suporte total a:
    - Remoção de colunas/linhas separadoras visuais (bordas duplas do PDF)
    - colspan e rowspan (células que se estendem por múltiplas colunas/linhas)
    - Fusão de sub-linhas de cabeçalho (ex: "Etapas do" / "fluxo" → "Etapas do fluxo")
    - Expansão de rowspan em linhas separadas (células de dados com multi-valores)
    """
    cells = t_obj.cells
    if not cells:
        return []

    # --- 1. Descobrir bordas X e Y de todas as células ---
    all_x = sorted(set(round(c[0], 1) for c in cells) | set(round(c[2], 1) for c in cells))
    all_y = sorted(set(round(c[1], 1) for c in cells) | set(round(c[3], 1) for c in cells))

    col_widths  = [all_x[i+1] - all_x[i] for i in range(len(all_x) - 1)]
    row_heights = [all_y[i+1] - all_y[i] for i in range(len(all_y) - 1)]

    # --- 2. Filtrar segmentos separadores visuais ---
    real_col_segs = [i for i, w in enumerate(col_widths)  if w >= _GAP_COL_PT]
    real_row_segs = [i for i, h in enumerate(row_heights) if h >= _GAP_ROW_PT]

    if not real_col_segs or not real_row_segs:
        # Fallback: tabela simples sem separadores
        rows = t_obj.extract()
        return [[str(c).replace("\n", " ").strip() if c else "" for c in row] for row in rows] if rows else []

    ncols = len(real_col_segs)
    nrows = len(real_row_segs)

    col_seg_to_log = {seg: i for i, seg in enumerate(real_col_segs)}
    row_seg_to_log = {seg: i for i, seg in enumerate(real_row_segs)}

    # --- 3. Para cada célula, calcular spans lógicos e extrair texto ---
    cell_data: List[tuple] = []  # (r0_log, c0_log, r1_log, c1_log, text)

    for cell in cells:
        x0, y0, x1, y1 = cell
        c0_raw = _snap_idx(round(x0, 1), all_x)
        c1_raw = _snap_idx(round(x1, 1), all_x) - 1
        r0_raw = _snap_idx(round(y0, 1), all_y)
        r1_raw = _snap_idx(round(y1, 1), all_y) - 1

        if any(v < 0 for v in [c0_raw, c1_raw, r0_raw, r1_raw]):
            continue

        crop = page.within_bbox((x0, y0, x1, y1))
        text = (crop.extract_text() or "").replace("\n", " ").strip()

        # Mapear segmentos brutos → índices lógicos
        c0_log = c1_log = r0_log = r1_log = None
        for seg in range(c0_raw, c1_raw + 1):
            if seg in col_seg_to_log:
                log = col_seg_to_log[seg]
                if c0_log is None: c0_log = log
                c1_log = log
        for seg in range(r0_raw, r1_raw + 1):
            if seg in row_seg_to_log:
                log = row_seg_to_log[seg]
                if r0_log is None: r0_log = log
                r1_log = log

        if None in (c0_log, r0_log):
            continue
        if c1_log is None: c1_log = c0_log
        if r1_log is None: r1_log = r0_log

        cell_data.append((r0_log, c0_log, r1_log, c1_log, text))

    if not cell_data:
        return []

    # --- 4. Preencher grade lógica (apenas célula de origem, sem duplicar rowspan) ---
    grid: List[List[Optional[str]]] = [[None] * ncols for _ in range(nrows)]
    for r0, c0, r1, c1, text in cell_data:
        if r0 < nrows and c0 < ncols and grid[r0][c0] is None:
            grid[r0][c0] = text

    result = [[c or "" for c in row] for row in grid]

    # --- 5. Fundir sub-linhas de cabeçalho ---
    # Ex: row["Etapas do", ...] seguida de row["fluxo", ...] → row["Etapas do fluxo", ...]
    def _is_subheader(row: List[str]) -> bool:
        non_empty = [c for c in row if c.strip()]
        return 0 < len(non_empty) <= 2 and all(len(c.split()) <= 3 for c in non_empty)

    merged: List[List[str]] = []
    i = 0
    while i < len(result):
        row = result[i]
        if i + 1 < len(result) and not _is_subheader(row) and _is_subheader(result[i + 1]):
            new_row = list(row)
            for j, cell in enumerate(result[i + 1]):
                if cell.strip():
                    if new_row[j].strip():
                        new_row[j] = new_row[j].rstrip() + " " + cell.strip()
                    else:
                        new_row[j] = cell
            merged.append(new_row)
            i += 2
        else:
            merged.append(row)
            i += 1

    return merged


def _is_continuation(prev_rows: List[List], curr_rows: List[List], top_gap: float) -> bool:
    """
    Heurística para detectar se uma tabela é continuação da anterior.
    """
    if top_gap >= _CONTINUATION_TOP_THRESHOLD or not curr_rows or not prev_rows:
        return False

    curr_first = curr_rows[0]

    # Critério A: primeiras colunas vazias = célula quebrada pelo salto de página
    if all((c or "").strip() == "" for c in curr_first[:2]):
        return True

    # Critério B: mesma estrutura de cabeçalho → nova tabela independente
    prev_first = [(c or "").strip() for c in prev_rows[0]]
    curr_first_stripped = [(c or "").strip() for c in curr_first]
    if curr_first_stripped == prev_first and any(c for c in prev_first):
        return False

    # Critério C: mesma quantidade de colunas + gap pequeno → continuação provável
    if len(curr_first) == len(prev_rows[0]):
        return True

    return False


def _merge_continuation(pending_rows: List[List], new_rows: List[List]) -> List[List]:
    """Faz merge de linhas de continuação, fundindo célula quebrada se necessário."""
    if not new_rows:
        return pending_rows

    curr_first = new_rows[0]
    first_cols_empty = all((c or "").strip() == "" for c in curr_first[:2])

    if first_cols_empty and pending_rows:
        last = list(pending_rows[-1])
        for col_idx, cell in enumerate(curr_first):
            if col_idx < len(last):
                prev_cell = (last[col_idx] or "").strip()
                new_cell = (cell or "").strip()
                if prev_cell and new_cell:
                    last[col_idx] = f"{prev_cell} {new_cell}"
                elif new_cell:
                    last[col_idx] = new_cell
            else:
                last.append(cell or "")
        return pending_rows[:-1] + [last] + new_rows[1:]

    return pending_rows + new_rows



# ---------------------------------------------------------------------------
# Formatação de tabelas
# ---------------------------------------------------------------------------

def _normalize_rows(rows: List[List], ncols: int) -> List[List[str]]:
    """Normaliza células: strings, sem newlines, colunas equalizadas."""
    result = []
    for row in rows:
        norm = [str(c).replace("\n", " ").strip() if c is not None else "" for c in row]
        while len(norm) < ncols:
            norm.append("")
        result.append(norm[:ncols])
    return result


def _table_to_markdown(rows: List[List], ncols: int) -> str:
    if not rows:
        return ""
    norm = _normalize_rows(rows, ncols)
    widths = [max(max(len(r[i]) for r in norm), 3) for i in range(ncols)]
    def fmt(row: List[str]) -> str:
        return "| " + " | ".join(c.ljust(widths[i]) for i, c in enumerate(row)) + " |"
    sep = "| " + " | ".join("-" * w for w in widths) + " |"
    return "\n".join([fmt(norm[0]), sep] + [fmt(r) for r in norm[1:]])


def _table_to_text(rows: List[List], ncols: int) -> str:
    if not rows:
        return ""
    norm = _normalize_rows(rows, ncols)
    return "\n".join(" | ".join(r) for r in norm)


def _format_table(table: dict, fmt: str) -> str:
    rows = table["rows"]
    ncols = max(table.get("ncols", 0), max(len(r) for r in rows) if rows else 0)
    if fmt == "markdown":
        return _table_to_markdown(rows, ncols)
    return _table_to_text(rows, ncols)


def _extract_all_tables(pdf_path: Path) -> List[dict]:
    """
    Extrai todas as tabelas do PDF com:
    - Suporte a colspan/rowspan via _extract_page_table
    - Merge automático entre páginas via _is_continuation/_merge_continuation
    Retorna lista de dicts: { rows, pages, ncols }
    """
    if not HAS_PDFPLUMBER:
        raise RuntimeError("pdfplumber não instalado. Execute: pip install pdfplumber")

    merged_tables: List[dict] = []
    pending: Optional[dict] = None

    with _pdfplumber.open(str(pdf_path)) as pdf:
        for page_num, page in enumerate(pdf.pages):
            found = page.find_tables()

            if not found:
                if pending is not None:
                    merged_tables.append(pending)
                    pending = None
                continue

            for t_obj in found:
                rows = _extract_page_table(page, t_obj)
                if not rows:
                    continue

                top_gap = t_obj.bbox[1]

                if pending is not None and _is_continuation(pending["rows"], rows, top_gap):
                    pending["rows"] = _merge_continuation(pending["rows"], rows)
                    pending["pages"].append(page_num + 1)
                else:
                    if pending is not None:
                        merged_tables.append(pending)
                    pending = {
                        "rows": rows,
                        "pages": [page_num + 1],
                        "ncols": max(len(r) for r in rows) if rows else 0,
                    }

    if pending is not None:
        merged_tables.append(pending)

    return merged_tables


# ---------------------------------------------------------------------------
# Extração de texto — streaming página a página
# ---------------------------------------------------------------------------

def extract_text(
    pdf_path: Path,
    pages: Optional[str] = None,
    keywords: Optional[List[str]] = None,
    include_tables: bool = True,
    table_format: str = "markdown",
) -> Generator:
    """
    Gera dicionários por página com texto extraído via PyMuPDF.
    Cada dict: { page (1-based), total, file, text, tables? }

    include_tables=True (padrão): inclui tabelas estruturadas via pdfplumber,
    com merge automático entre páginas. As tabelas são associadas à página em que
    iniciam. Se uma tabela cruza múltiplas páginas, ela aparece na primeira página
    e o campo 'table_pages' lista todas as páginas envolvidas.

    Processa uma página por vez — uso de memória constante independente do tamanho.
    keywords: filtra páginas (OR, case-insensitive).
    """
    doc = fitz.open(str(pdf_path))
    total = len(doc)
    indices = set(parse_page_spec(pages, total) if pages else range(total))

    # Pré-processa todas as tabelas com merge entre páginas
    tables_by_start_page: dict = {}
    if include_tables and HAS_PDFPLUMBER:
        try:
            all_tables = _extract_all_tables(pdf_path)
            for t in all_tables:
                start = t["pages"][0] - 1  # 0-based
                if start not in tables_by_start_page:
                    tables_by_start_page[start] = []
                tables_by_start_page[start].append(t)
        except Exception as e:
            print(f"[aviso] Falha ao extrair tabelas: {e}", file=sys.stderr)

    for i in sorted(indices):
        text = doc[i].get_text()

        if keywords:
            tl = text.lower()
            if not any(kw.lower() in tl for kw in keywords):
                continue

        item: dict = {"page": i + 1, "total": total, "file": pdf_path.name, "text": text}

        page_tables = tables_by_start_page.get(i, [])
        if page_tables:
            item["tables"] = [
                {
                    "formatted": _format_table(t, table_format),
                    "pages": t["pages"],
                    "rows": len(t["rows"]),
                    "cols": t["ncols"],
                }
                for t in page_tables
            ]

        yield item

    doc.close()


def extract_text_ocr(
    pdf_path: Path,
    pages: Optional[str] = None,
    keywords: Optional[List[str]] = None,
    dpi: int = 200,
    lang: str = "por",
) -> Generator:
    """
    Gera dicionários por página com texto extraído via OCR (Tesseract).
    Libera memória de cada imagem imediatamente após o OCR.
    """
    try:
        import pytesseract
        from PIL import Image
    except ImportError:
        raise RuntimeError(
            "pytesseract e Pillow não instalados. Execute: pip install pytesseract pillow"
        )

    doc = fitz.open(str(pdf_path))
    total = len(doc)
    indices = parse_page_spec(pages, total) if pages else list(range(total))
    mat = fitz.Matrix(dpi / 72, dpi / 72)

    for i in indices:
        print(f"  OCR {i + 1}/{total}...", file=sys.stderr, end="\r")
        pix = doc[i].get_pixmap(matrix=mat)
        img = Image.open(io.BytesIO(pix.tobytes("png")))
        text = pytesseract.image_to_string(img, lang=lang)
        img.close()
        del pix

        if keywords:
            tl = text.lower()
            if not any(kw.lower() in tl for kw in keywords):
                continue

        yield {"page": i + 1, "total": total, "file": pdf_path.name, "text": text}

    doc.close()
    print("", file=sys.stderr)


# ---------------------------------------------------------------------------
# Extração exclusiva de tabelas (com merge entre páginas)
# ---------------------------------------------------------------------------

def extract_tables(
    pdf_path: Path,
    pages: Optional[str] = None,
    keywords: Optional[List[str]] = None,
    table_format: str = "markdown",
) -> Generator:
    """
    Gera dicionários com as tabelas encontradas, com merge automático entre páginas.
    Cada dict: { page, total, file, tables: [{formatted, pages, rows, cols}] }

    'page' refere-se à página de início da tabela.
    'tables[n].pages' lista todas as páginas que a tabela ocupa.

    keywords: filtra páginas pelo texto (OR, case-insensitive).
    """
    if not HAS_PDFPLUMBER:
        raise RuntimeError("pdfplumber não instalado. Execute: pip install pdfplumber")

    total = page_count(pdf_path)
    indices = set(parse_page_spec(pages, total) if pages else range(total))

    # Texto das páginas para filtragem por keyword (via fitz, leve)
    page_texts: dict = {}
    if keywords:
        doc = fitz.open(str(pdf_path))
        for i in indices:
            page_texts[i] = doc[i].get_text().lower()
        doc.close()

    all_tables = _extract_all_tables(pdf_path)

    for t in all_tables:
        start_page_1based = t["pages"][0]
        start_idx = start_page_1based - 1

        # Filtra por intervalo de páginas solicitado
        if start_idx not in indices:
            continue

        # Filtra por keyword no texto da página de início
        if keywords and start_idx in page_texts:
            if not any(kw.lower() in page_texts[start_idx] for kw in keywords):
                continue

        yield {
            "page": start_page_1based,
            "total": total,
            "file": pdf_path.name,
            "tables": [
                {
                    "formatted": _format_table(t, table_format),
                    "pages": t["pages"],
                    "rows": len(t["rows"]),
                    "cols": t["ncols"],
                }
            ],
        }


# ---------------------------------------------------------------------------
# Busca por palavras-chave
# ---------------------------------------------------------------------------

def search(
    pdf_path: Path,
    keywords: List[str],
    context_lines: int = 3,
    pages: Optional[str] = None,
) -> Generator:
    """
    Busca palavras-chave no PDF e emite hits com contexto.
    Cada dict: { page, total, file, keyword, line, snippet }
    """
    doc = fitz.open(str(pdf_path))
    total = len(doc)
    indices = parse_page_spec(pages, total) if pages else list(range(total))

    for i in indices:
        lines = doc[i].get_text().splitlines()
        for line_idx, line in enumerate(lines):
            ll = line.lower()
            for kw in keywords:
                if kw.lower() in ll:
                    start = max(0, line_idx - context_lines)
                    end = min(len(lines), line_idx + context_lines + 1)
                    yield {
                        "page": i + 1,
                        "total": total,
                        "file": pdf_path.name,
                        "keyword": kw,
                        "line": line.strip(),
                        "snippet": "\n".join(lines[start:end]),
                    }
                    break

    doc.close()


# ---------------------------------------------------------------------------
# Metadados
# ---------------------------------------------------------------------------

def metadata(pdf_path: Path) -> dict:
    doc = fitz.open(str(pdf_path))
    meta = doc.metadata or {}
    total = len(doc)
    has_text = has_text_layer(pdf_path)
    doc.close()
    return {
        "file": pdf_path.name,
        "path": str(pdf_path.resolve()),
        "pages": total,
        "has_text_layer": has_text,
        "pdfplumber_available": HAS_PDFPLUMBER,
        "title": meta.get("title", ""),
        "author": meta.get("author", ""),
        "subject": meta.get("subject", ""),
        "creator": meta.get("creator", ""),
        "producer": meta.get("producer", ""),
        "creation_date": meta.get("creationDate", ""),
        "mod_date": meta.get("modDate", ""),
    }
