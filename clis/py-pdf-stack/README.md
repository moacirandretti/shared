# pdf-stack

CLI reutilizável para download, leitura e busca em PDFs — aceita arquivos locais e URLs.
Projetada para ser usada tanto por humanos quanto por agentes e scripts automatizados.

---

## Instalação

Sem instalação necessária. Requer Python 3.9+ e as bibliotecas abaixo:

```bash
pip install pymupdf requests          # obrigatório
pip install pytesseract pillow        # opcional — apenas para PDFs escaneados (OCR)
sudo apt install tesseract-ocr tesseract-ocr-por  # opcional — Tesseract
```

Tornar executável:

```bash
chmod +x pdf-stack
```

---

## Comandos

### `info` — Metadados do PDF

```bash
./pdf-stack info arquivo.pdf
./pdf-stack info https://exemplo.com/doc.pdf
./pdf-stack info arquivo.pdf --format json
```

Saída (text):
```
  file              : manual_dict.pdf
  path              : /home/.../manual_dict.pdf
  pages             : 146
  has_text_layer    : True
  title             : Manual Operacional do DICT
  author            : Banco Central do Brasil
  ...
```

---

### `read` — Extração de texto

```bash
# Texto completo
./pdf-stack read arquivo.pdf

# Intervalo de páginas
./pdf-stack read arquivo.pdf --pages 107-130

# Apenas páginas que contenham as palavras
./pdf-stack read arquivo.pdf --search "80 dias" "72 horas"

# Combinado: intervalo + filtro por palavra
./pdf-stack read arquivo.pdf --pages 100-146 --search "prazo" "devolução"

# A partir de URL (baixa e faz cache automaticamente)
./pdf-stack read https://bcb.gov.br/.../manual.pdf --pages 107-130

# Formato Markdown (adequado para LLMs)
./pdf-stack read arquivo.pdf --pages 107-110 --format markdown

# JSON Lines (adequado para pipes e agentes)
./pdf-stack read arquivo.pdf --search "MED" --format jsonl

# PDFs escaneados (OCR)
./pdf-stack read arquivo_escaneado.pdf --ocr --dpi 300
```

**Especificação de páginas (`--pages`):**
| Formato | Exemplo | Significado |
|---|---|---|
| Intervalo | `107-130` | Páginas 107 a 130 |
| Lista | `5,10,20` | Páginas 5, 10 e 20 |
| Combinado | `1-5,20,30-35` | Páginas 1–5, 20, 30–35 |
| Todas | `all` | Todas as páginas |

---

### `search` — Busca por palavras-chave

```bash
# Busca simples
./pdf-stack search arquivo.pdf "prazo"

# Múltiplas palavras (OR)
./pdf-stack search arquivo.pdf "80 dias" "72 horas" "90 dias"

# Com mais contexto
./pdf-stack search arquivo.pdf "recuperação de valores" --context 8

# Em múltiplos arquivos
./pdf-stack search a.pdf b.pdf c.pdf "MED" "devolução"

# A partir de URLs
./pdf-stack search https://bcb.gov.br/.../manual.pdf "72 horas"

# Saída JSON Lines (ideal para processar com jq ou agentes)
./pdf-stack search arquivo.pdf "prazo" --format jsonl | jq '.page'

# Restringir a um intervalo de páginas
./pdf-stack search arquivo.pdf "análise" --pages 107-130 --context 5
```

---

### `download` — Download de PDF

```bash
# Baixar com nome automático
./pdf-stack download https://bcb.gov.br/.../manual.pdf

# Especificar destino
./pdf-stack download https://bcb.gov.br/.../manual.pdf --out docs/manual_dict.pdf

# Obter metadados do arquivo baixado em JSON
./pdf-stack download https://bcb.gov.br/.../manual.pdf --format json
```

---

## Formatos de saída (`--format`)

| Formato | Uso |
|---|---|
| `text` | Padrão. Legível para humanos. |
| `json` | Array JSON completo — para consumo por ferramentas. |
| `jsonl` | JSON Lines — 1 objeto por linha, ideal para pipes e agentes. |
| `markdown` | Markdown — ideal para LLMs e documentação. |

---

## Uso como biblioteca Python

```python
import sys
sys.path.insert(0, "caminho/para/pdf-stack")

from core import resolve_source, extract_text, search, metadata

# Baixar e resolver (funciona com arquivo local ou URL)
path = resolve_source("https://bcb.gov.br/.../manual.pdf")

# Metadados
meta = metadata(path)
print(meta["pages"], meta["has_text_layer"])

# Extrair texto de páginas específicas
for page in extract_text(path, pages="107-130", keywords=["prazo"]):
    print(f"Página {page['page']}: {page['text'][:200]}")

# Buscar com contexto
for hit in search(path, keywords=["72 horas", "80 dias"], context_lines=5):
    print(f"p.{hit['page']} [{hit['keyword']}]: {hit['snippet']}")
```

---

## Cache de URLs

PDFs baixados de URLs são armazenados em cache (por padrão em `/tmp/pdf_stack_cache/`).
O nome do arquivo é `<hash16_da_url>_<nome_original>.pdf`.
Para usar um diretório customizado:

```bash
./pdf-stack read https://... --cache-dir ./meu_cache
```

---

## Estrutura

```
py-pdf-stack/
├── pdf-stack         # executável (wrapper)
├── pdf_stack.py      # CLI principal (parse de argumentos + roteamento)
├── core.py           # download, extração, busca, metadados
├── output.py         # formatadores: text, json, jsonl, markdown
├── __init__.py       # permite importar como módulo
└── README.md         # esta documentação
```
