# shared

Public collection of AI agent skills and utility CLIs.

*[Português](#português) abaixo.*

---

## 🛠️ Skills

Skills are reusable instructions that teach coding agents how to perform specific tasks. Compatible with [Kiro](https://kiro.dev), [Claude Code](https://claude.ai), [Cursor](https://cursor.sh), [GitHub Copilot](https://github.com/features/copilot) and [70+ other agents](https://github.com/vercel-labs/skills/blob/main/docs/agents.md).

### Installation

```bash
# Install a specific skill
npx skills add moacirandretti/shared --skill como-comitar-em-pt-br

# Install all skills
npx skills add moacirandretti/shared
```

### Available skills

| Skill | Description |
|-------|-------------|
| [auditoria-ux-pwa](skills/auditoria-ux-pwa) | Explores a PWA with Playwright and proposes UX and screen improvements (written in Portuguese) |
| [como-comitar-em-pt-br](skills/como-comitar-em-pt-br) | Commit rules in Brazilian Portuguese following conventional commits |
| [explain-to-me-in-svg](skills/explain-to-me-in-svg) | Generates educational Excalidraw-style SVGs to explain technical concepts |
| [gerar-postmortem](skills/gerar-postmortem) | Creates blameless post-mortem documents following Google SRE practices |

## 🖥️ CLIs

Standalone command-line tools.

### py-pdf-stack

Python CLI for downloading, reading, searching, and extracting tables from PDFs.

```bash
# Install dependencies
pip install pymupdf requests pdfplumber

# Usage
./clis/py-pdf-stack/pdf-stack info document.pdf
./clis/py-pdf-stack/pdf-stack read document.pdf --pages 1-10
./clis/py-pdf-stack/pdf-stack search document.pdf "keyword"
```

Features:
- Download and cache PDFs from URLs
- Text and table extraction
- Keyword search with context
- OCR for scanned PDFs (optional)
- Output in text, json, jsonl, or markdown

[Full documentation](clis/py-pdf-stack/README.md)

## 📄 License

[Apache 2.0](LICENSE)

---

# Português

Coleção pública de skills para agentes de IA e CLIs utilitárias.

## 🛠️ Skills

Skills são instruções reutilizáveis que ensinam agentes de código a executar tarefas específicas. Compatíveis com [Kiro](https://kiro.dev), [Claude Code](https://claude.ai), [Cursor](https://cursor.sh), [GitHub Copilot](https://github.com/features/copilot) e [outros 70+ agentes](https://github.com/vercel-labs/skills/blob/main/docs/agents.md).

### Instalação

```bash
# Instalar uma skill específica
npx skills add moacirandretti/shared --skill como-comitar-em-pt-br

# Instalar todas as skills
npx skills add moacirandretti/shared
```

### Skills disponíveis

| Skill | Descrição |
|-------|-----------|
| [auditoria-ux-pwa](skills/auditoria-ux-pwa) | Explora um PWA com Playwright e propõe melhorias de UX e de telas |
| [como-comitar-em-pt-br](skills/como-comitar-em-pt-br) | Regras de commit em português do Brasil seguindo conventional commits |
| [explain-to-me-in-svg](skills/explain-to-me-in-svg) | Gera SVGs educativos estilo Excalidraw para explicar conceitos técnicos |
| [gerar-postmortem](skills/gerar-postmortem) | Cria documentos de post-mortem blameless seguindo práticas do Google SRE |

## 🖥️ CLIs

Ferramentas de linha de comando standalone.

### py-pdf-stack

CLI Python para download, leitura, busca e extração de tabelas em PDFs.

```bash
# Instalar dependências
pip install pymupdf requests pdfplumber

# Uso
./clis/py-pdf-stack/pdf-stack info documento.pdf
./clis/py-pdf-stack/pdf-stack read documento.pdf --pages 1-10
./clis/py-pdf-stack/pdf-stack search documento.pdf "palavra-chave"
```

Funcionalidades:
- Download e cache de PDFs via URL
- Extração de texto e tabelas
- Busca por palavras-chave com contexto
- OCR para PDFs escaneados (opcional)
- Saída em text, json, jsonl ou markdown

[Documentação completa](clis/py-pdf-stack/README.md)

## 📄 Licença

[Apache 2.0](LICENSE)
