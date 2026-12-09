"""
pdf-stack — biblioteca e CLI para download, leitura e busca em PDFs.

Uso como biblioteca:
    from pdf_stack import core, output

    path = core.resolve_source("https://exemplo.com/doc.pdf")
    for page in core.extract_text(path, pages="1-10", keywords=["prazo"]):
        print(page["text"])

    for hit in core.search(path, keywords=["72 horas"], context_lines=5):
        print(hit["snippet"])

Uso como CLI:
    python pdf_stack.py --help
    python pdf_stack.py info   manual.pdf
    python pdf_stack.py read   manual.pdf --pages 107-130
    python pdf_stack.py search manual.pdf "prazo" "devolução" --format jsonl
    python pdf_stack.py download https://... --out manual.pdf
"""

from . import core, output  # noqa: F401
