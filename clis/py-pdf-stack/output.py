"""
pdf-stack/output.py
Formatadores de saída: texto, JSON, JSON Lines e Markdown.
Recebem iteráveis de dicts produzidos por core.py e escrevem em um stream.

Formato dos dicts de tabela (campo 'tables'):
  [{ "formatted": str, "pages": [int, ...], "rows": int, "cols": int }, ...]
"""
from __future__ import annotations

import json
import sys
from typing import Iterable, TextIO


SEP = "─" * 60


# ---------------------------------------------------------------------------
# Helpers internos
# ---------------------------------------------------------------------------

def _table_header(t: dict, idx: int) -> str:
    pages = t.get("pages", [])
    rows = t.get("rows", "?")
    cols = t.get("cols", "?")
    if len(pages) > 1:
        span = f"páginas {pages[0]}–{pages[-1]}"
    elif pages:
        span = f"página {pages[0]}"
    else:
        span = ""
    span_str = f"  [{span}]" if span else ""
    return f"[Tabela {idx}{span_str}  —  {rows} linhas × {cols} colunas]"


# ---------------------------------------------------------------------------
# Formatador de texto (padrão)
# ---------------------------------------------------------------------------

def fmt_text(items: Iterable[dict], stream: TextIO = sys.stdout) -> int:
    count = 0
    for item in items:
        count += 1

        if "page" in item:
            stream.write(f"\n{SEP}\n")
            stream.write(f" Página {item['page']}/{item['total']}  —  {item['file']}\n")
            stream.write(f"{SEP}\n")

        if "keyword" in item:
            # Resultado de search
            stream.write(f" Palavra : {item['keyword']}\n")
            stream.write(f" Linha   : {item['line']}\n")
            if "snippet" in item:
                stream.write(f" Trecho  :\n{item['snippet']}\n")

        elif "tables" in item and "text" not in item:
            # Resultado de extract_tables puro
            for i, t in enumerate(item["tables"], 1):
                stream.write(f"\n{_table_header(t, i)}\n")
                stream.write(t["formatted"])
                stream.write("\n")

        elif "text" in item:
            stream.write(item["text"])
            if item.get("tables"):
                stream.write("\n[Tabelas desta página]\n")
                for i, t in enumerate(item["tables"], 1):
                    stream.write(f"\n{_table_header(t, i)}\n")
                    stream.write(t["formatted"])
                    stream.write("\n")

        else:
            # Metadados ou dicts genéricos
            for k, v in item.items():
                stream.write(f"  {k:<24}: {v}\n")

    return count


# ---------------------------------------------------------------------------
# Formatador JSON
# ---------------------------------------------------------------------------

def fmt_json(items: Iterable[dict], stream: TextIO = sys.stdout) -> int:
    result = list(items)
    json.dump(result, stream, ensure_ascii=False, indent=2)
    stream.write("\n")
    return len(result)


# ---------------------------------------------------------------------------
# Formatador JSON Lines
# ---------------------------------------------------------------------------

def fmt_jsonl(items: Iterable[dict], stream: TextIO = sys.stdout) -> int:
    count = 0
    for item in items:
        json.dump(item, stream, ensure_ascii=False)
        stream.write("\n")
        count += 1
    return count


# ---------------------------------------------------------------------------
# Formatador Markdown
# ---------------------------------------------------------------------------

def fmt_markdown(items: Iterable[dict], stream: TextIO = sys.stdout) -> int:
    count = 0
    for item in items:
        count += 1

        if "keyword" in item:
            stream.write("\n---\n")
            stream.write(f"**Arquivo:** `{item['file']}`  \n")
            stream.write(f"**Página:** {item['page']}/{item['total']}  \n")
            stream.write(f"**Palavra-chave:** `{item['keyword']}`  \n")
            stream.write(f"**Linha:** {item['line']}  \n")
            if "snippet" in item:
                stream.write(f"\n```\n{item['snippet']}\n```\n")

        elif "tables" in item and "text" not in item:
            # extract_tables puro
            stream.write(f"\n---\n## Página {item['page']} / {item['total']} — `{item['file']}`\n\n")
            for i, t in enumerate(item["tables"], 1):
                pages = t.get("pages", [])
                span = (
                    f" _(páginas {pages[0]}–{pages[-1]})_"
                    if len(pages) > 1
                    else f" _(página {pages[0]})_" if pages else ""
                )
                stream.write(f"### Tabela {i}{span}\n\n")
                stream.write(t["formatted"])
                stream.write("\n\n")

        elif "text" in item:
            stream.write(f"\n---\n## Página {item['page']} / {item['total']} — `{item['file']}`\n\n")
            stream.write(item["text"])
            if item.get("tables"):
                stream.write("\n### Tabelas\n\n")
                for i, t in enumerate(item["tables"], 1):
                    pages = t.get("pages", [])
                    span = (
                        f" _(páginas {pages[0]}–{pages[-1]})_"
                        if len(pages) > 1
                        else ""
                    )
                    stream.write(f"**Tabela {i}**{span}\n\n")
                    stream.write(t["formatted"])
                    stream.write("\n\n")

        else:
            # Metadados
            stream.write(f"\n## Metadados — `{item.get('file', '')}`\n\n")
            stream.write("| Campo | Valor |\n|---|---|\n")
            for k, v in item.items():
                stream.write(f"| {k} | {v} |\n")

    return count


# ---------------------------------------------------------------------------
# Roteador
# ---------------------------------------------------------------------------

FORMATTERS = {
    "text": fmt_text,
    "json": fmt_json,
    "jsonl": fmt_jsonl,
    "markdown": fmt_markdown,
    "md": fmt_markdown,
}


def write(items: Iterable[dict], fmt: str = "text", stream: TextIO = sys.stdout) -> int:
    formatter = FORMATTERS.get(fmt.lower())
    if not formatter:
        raise ValueError(f"Formato desconhecido: '{fmt}'. Opções: {list(FORMATTERS)}")
    return formatter(items, stream)
