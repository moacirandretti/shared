#!/usr/bin/env python3
"""
pdf-stack — CLI para download, leitura e busca em PDFs.

Aceita arquivos locais e URLs. Funciona como ferramenta standalone ou
como biblioteca importável por agentes e scripts.

Comandos:
  info      Exibe metadados do PDF (páginas, título, se tem camada de texto).
  read      Extrai o texto de todas as páginas (ou de um intervalo/filtro).
  tables    Extrai apenas as tabelas de cada página (requer pdfplumber).
  search    Busca palavras-chave e retorna trechos contextualizados.
  download  Baixa um PDF de uma URL para um arquivo local.

Uso rápido:
  pdf-stack info    <arquivo_ou_url>
  pdf-stack read    <arquivo_ou_url> [--pages 1-10] [--search palavra1 palavra2]
  pdf-stack read    <arquivo_ou_url> --tables [--table-format markdown|text]
  pdf-stack tables  <arquivo_ou_url> [--pages 1-10] [--search palavra1 palavra2]
  pdf-stack search  <arquivo_ou_url> <palavra1> [palavra2 ...] [--context N]
  pdf-stack download <url> [--out arquivo.pdf]

Formato de saída:
  --format text      (padrão) legível para humanos
  --format json      array JSON completo
  --format jsonl     JSON Lines, 1 objeto por linha (adequado para pipes/agentes)
  --format markdown  Markdown (adequado para LLMs e documentação)

Exemplos:
  pdf-stack read manual.pdf --pages 107-130
  pdf-stack read manual.pdf --search "80 dias" "72 horas" --tables
  pdf-stack tables manual.pdf --pages 14-20 --format markdown
  pdf-stack search https://bcb.gov.br/.../manual.pdf "prazo" --context 5
  pdf-stack info https://bcb.gov.br/.../manual.pdf --format json
  pdf-stack download https://bcb.gov.br/.../manual.pdf --out docs/manual.pdf
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

_HERE = Path(__file__).parent
sys.path.insert(0, str(_HERE))

import core
import output as out


# ---------------------------------------------------------------------------
# Subcomando: info
# ---------------------------------------------------------------------------

def cmd_info(args: argparse.Namespace) -> int:
    for source in args.sources:
        try:
            pdf_path = core.resolve_source(source, _cache_dir(args))
            meta = core.metadata(pdf_path)
            out.write([meta], fmt=args.format)
        except Exception as e:
            print(f"[erro] {source}: {e}", file=sys.stderr)
            return 1
    return 0


# ---------------------------------------------------------------------------
# Subcomando: read
# ---------------------------------------------------------------------------

def cmd_read(args: argparse.Namespace) -> int:
    for source in args.sources:
        try:
            pdf_path = core.resolve_source(source, _cache_dir(args))

            use_ocr = args.ocr
            if not use_ocr and not core.has_text_layer(pdf_path):
                print(
                    f"[aviso] {Path(source).name} parece não ter camada de texto. "
                    "Considere --ocr.",
                    file=sys.stderr,
                )

            if use_ocr:
                gen = core.extract_text_ocr(
                    pdf_path,
                    pages=args.pages,
                    keywords=args.search,
                    dpi=args.dpi,
                    lang=args.lang,
                )
            else:
                gen = core.extract_text(
                    pdf_path,
                    pages=args.pages,
                    keywords=args.search,
                    include_tables=args.tables,
                    table_format=args.table_format,
                )

            count = out.write(gen, fmt=args.format)
            if count == 0:
                print("[info] Nenhuma página correspondeu aos critérios.", file=sys.stderr)

        except Exception as e:
            print(f"[erro] {source}: {e}", file=sys.stderr)
            return 1
    return 0


# ---------------------------------------------------------------------------
# Subcomando: tables
# ---------------------------------------------------------------------------

def cmd_tables(args: argparse.Namespace) -> int:
    if not core.HAS_PDFPLUMBER:
        print("[erro] pdfplumber não instalado. Execute: pip install pdfplumber", file=sys.stderr)
        return 1

    for source in args.sources:
        try:
            pdf_path = core.resolve_source(source, _cache_dir(args))
            gen = core.extract_tables(
                pdf_path,
                pages=args.pages,
                keywords=args.search,
                table_format=args.table_format,
            )
            count = out.write(gen, fmt=args.format)
            if count == 0:
                print(
                    f"[info] Nenhuma tabela encontrada em {Path(source).name} "
                    "para os critérios informados.",
                    file=sys.stderr,
                )
        except Exception as e:
            print(f"[erro] {source}: {e}", file=sys.stderr)
            return 1
    return 0


# ---------------------------------------------------------------------------
# Subcomando: search
# ---------------------------------------------------------------------------

def cmd_search(args: argparse.Namespace) -> int:
    total_hits = 0
    for source in args.sources:
        try:
            pdf_path = core.resolve_source(source, _cache_dir(args))
            gen = core.search(
                pdf_path,
                keywords=args.keywords,
                context_lines=args.context,
                pages=args.pages,
            )
            count = out.write(gen, fmt=args.format)
            total_hits += count
            if count == 0:
                print(f"[info] Nenhuma ocorrência em {Path(source).name}.", file=sys.stderr)
        except Exception as e:
            print(f"[erro] {source}: {e}", file=sys.stderr)
            return 1

    if args.format not in ("json", "jsonl"):
        print(f"\n[total] {total_hits} ocorrência(s).", file=sys.stderr)
    return 0


# ---------------------------------------------------------------------------
# Subcomando: download
# ---------------------------------------------------------------------------

def cmd_download(args: argparse.Namespace) -> int:
    for url in args.urls:
        try:
            if not core.is_url(url):
                print(f"[erro] '{url}' não é uma URL.", file=sys.stderr)
                return 1

            dest = Path(args.out) if args.out else None
            path = core.download(url, dest)
            meta = core.metadata(path)
            print(f"[ok] {path}  ({meta['pages']} páginas)", file=sys.stderr)

            if args.format != "text":
                out.write([meta], fmt=args.format)
            else:
                print(str(path))
        except Exception as e:
            print(f"[erro] {url}: {e}", file=sys.stderr)
            return 1
    return 0


# ---------------------------------------------------------------------------
# Helpers de argparse
# ---------------------------------------------------------------------------

def _cache_dir(args: argparse.Namespace):
    return Path(args.cache_dir) if getattr(args, "cache_dir", None) else None


def _add_common(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--format", "-f",
        choices=["text", "json", "jsonl", "markdown", "md"],
        default="text",
        help="Formato de saída (padrão: text).",
    )
    parser.add_argument(
        "--cache-dir",
        metavar="DIR",
        default=None,
        help="Diretório de cache para PDFs baixados de URLs.",
    )


def _add_pages(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--pages", "-p",
        metavar="SPEC",
        default=None,
        help="Páginas a processar. Ex: '1-10', '5,10,15', '20-30,50'. Padrão: todas.",
    )


def _add_ocr(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--ocr", action="store_true",
        help="Forçar OCR via Tesseract (para PDFs escaneados).",
    )
    parser.add_argument(
        "--dpi", type=int, default=200,
        help="Resolução de renderização para OCR (padrão: 200).",
    )
    parser.add_argument(
        "--lang", default="por",
        help="Idioma para OCR (padrão: por). Ex: 'por+eng'.",
    )


def _add_table_flags(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--no-tables", dest="tables", action="store_false",
        help="Desabilita extração de tabelas (mais rápido para PDFs grandes).",
    )
    parser.set_defaults(tables=True)
    parser.add_argument(
        "--table-format",
        choices=["markdown", "text"],
        default="markdown",
        help="Formato das tabelas extraídas (padrão: markdown).",
    )


# ---------------------------------------------------------------------------
# Parser principal
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pdf-stack",
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--version", action="version", version="pdf-stack 1.1.0")
    sub = parser.add_subparsers(dest="command", required=True)

    # --- info ---
    p_info = sub.add_parser("info", help="Exibe metadados do PDF.")
    p_info.add_argument("sources", nargs="+", metavar="FONTE")
    _add_common(p_info)

    # --- read ---
    p_read = sub.add_parser("read", help="Extrai texto do PDF.")
    p_read.add_argument("sources", nargs="+", metavar="FONTE")
    p_read.add_argument(
        "--search", "-s", nargs="+", metavar="KW",
        help="Filtra páginas que contenham as palavras (OR, case-insensitive).",
    )
    _add_pages(p_read)
    _add_ocr(p_read)
    _add_table_flags(p_read)
    _add_common(p_read)

    # --- tables ---
    p_tables = sub.add_parser(
        "tables",
        help="Extrai somente as tabelas do PDF (requer pdfplumber).",
    )
    p_tables.add_argument("sources", nargs="+", metavar="FONTE")
    p_tables.add_argument(
        "--search", "-s", nargs="+", metavar="KW",
        help="Filtra páginas que contenham as palavras antes de extrair tabelas.",
    )
    _add_pages(p_tables)
    _add_table_flags(p_tables)
    _add_common(p_tables)

    # --- search ---
    p_search = sub.add_parser("search", help="Busca palavras-chave com contexto.")
    p_search.add_argument("sources", nargs="+", metavar="FONTE")
    p_search.add_argument("keywords", nargs="+", metavar="PALAVRA")
    p_search.add_argument(
        "--context", "-c", type=int, default=3, metavar="N",
        help="Linhas de contexto antes/depois do match (padrão: 3).",
    )
    _add_pages(p_search)
    _add_common(p_search)

    # --- download ---
    p_dl = sub.add_parser("download", help="Baixa PDF de uma URL.")
    p_dl.add_argument("urls", nargs="+", metavar="URL")
    p_dl.add_argument("--out", "-o", metavar="ARQUIVO",
                      help="Caminho de destino.")
    _add_common(p_dl)

    return parser


# ---------------------------------------------------------------------------
# Roteamento de args ambíguos em 'search'
# ---------------------------------------------------------------------------

def _split_search_args(args: argparse.Namespace) -> None:
    if args.command != "search":
        return

    all_positional = args.sources + args.keywords
    resolved_sources, resolved_keywords = [], []

    for item in all_positional:
        if core.is_url(item) or Path(item).exists():
            resolved_sources.append(item)
        else:
            resolved_keywords.append(item)

    if not resolved_sources:
        print("[erro] Nenhum arquivo ou URL válido para 'search'.", file=sys.stderr)
        sys.exit(1)
    if not resolved_keywords:
        print("[erro] Nenhuma palavra-chave fornecida para 'search'.", file=sys.stderr)
        sys.exit(1)

    args.sources = resolved_sources
    args.keywords = resolved_keywords


# ---------------------------------------------------------------------------
# Entrypoint
# ---------------------------------------------------------------------------

COMMANDS = {
    "info": cmd_info,
    "read": cmd_read,
    "tables": cmd_tables,
    "search": cmd_search,
    "download": cmd_download,
}


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    _split_search_args(args)
    return COMMANDS[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
