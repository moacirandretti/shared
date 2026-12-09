---
name: como-comitar-em-pt-br
description: Use quando precisar criar commits em qualquer projeto. Define as regras obrigatórias de commit: português do Brasil, conventional commits, small commits, nunca em master/main, nunca push ou operações destrutivas sem perguntar ao usuário.
---

## Quick Start

```
1. Verifique branch: git branch --show-current (nunca main/master)
2. Stage por escopo: git add <arquivo> ou git add -p
3. Commit em pt-BR: <tipo>(escopo): <descrição no imperativo>
```

---

## Objetivo

Criar commits atômicos, claros e rastreáveis seguindo as convenções obrigatórias do projeto.
Esta skill se aplica a qualquer repositório e deve ser seguida sempre que commits forem criados.

---

## Regras obrigatórias

### Idioma
- Mensagens de commit **sempre em português do Brasil**
- Evite anglicismos desnecessários (`atualiza` ao invés de `updates`, `corrige` ao invés de `fix`)

### Formato — Conventional Commits
```
<tipo>(<escopo opcional>): <descrição curta no imperativo>
```

**Escopo** é opcional e indica o módulo/área afetada:
- `feat(auth): implementa refresh token`
- `fix(api): corrige timeout no endpoint de relatórios`
- `chore(deps): atualiza dependências de segurança`

Tipos permitidos:

| Tipo | Quando usar |
|------|-------------|
| `feat` | Nova funcionalidade |
| `fix` | Correção de bug |
| `chore` | Tarefas de manutenção, atualização de dependências, configs |
| `docs` | Apenas documentação |
| `refactor` | Refatoração sem mudança de comportamento |
| `test` | Adição ou correção de testes |
| `perf` | Melhoria de performance |
| `ci` | Mudanças em pipeline, CI/CD |
| `style` | Formatação, lint (sem mudança de lógica) |

### Tamanho
- **Small commits** — um commit por escopo de mudança
- Prefira commitar mais vezes com alterações menores do que um commit grande
- Se o `git diff --staged` tiver mais de ~150 linhas, considere dividir em commits menores
- Nunca agrupe mudanças não relacionadas em um único commit

---

## Processo passo a passo

### 1. Verificar a branch atual
```bash
git branch --show-current
```
**Nunca commite em `master` ou `main`.** Se estiver nessas branches, pare e avise o usuário antes de qualquer ação.

### 2. Verificar o estado do repositório
```bash
git status
git diff --stat
```
Entenda o que foi modificado antes de preparar o stage.

### 3. Montar o stage por escopo
Use `git add` cirurgicamente — **nunca `git add .`** sem antes verificar o que será incluído:
```bash
# Adicionar arquivo específico
git add caminho/para/arquivo.ts

# Adicionar parte de um arquivo (quando um arquivo tem mudanças de escopos diferentes)
git add -p caminho/para/arquivo.ts
```

### 4. Revisar o que será commitado
```bash
git diff --staged
```
Confirme que o stage contém apenas o que pertence àquele commit.

### 5. Criar o commit
```bash
git commit -m "<tipo>: <descrição em português do Brasil>"
```

### 6. Repetir para cada escopo
Repita os passos 3 a 5 para cada escopo de mudança restante.

---

## Exemplos de mensagens corretas

```bash
# Dependências
git commit -m "chore: remove ts-node das dependências de desenvolvimento"
git commit -m "chore: atualiza elastic-apm-node para v4.18.0"

# Configuração
git commit -m "chore: ajusta tsconfig para compatibilidade com TypeScript 6.0"

# Correção de bug
git commit -m "fix: corrige validação de documento nulo na abertura de MED"

# Nova feature
git commit -m "feat: implementa endpoint de listagem de infrações por status"

# Refatoração
git commit -m "refactor: extrai lógica de retry para função utilitária"

# Testes
git commit -m "test: adiciona cobertura para cenário de devolução expirada"

# Documentação
git commit -m "docs: atualiza README com instruções de setup do LocalStack"

# CI/CD
git commit -m "ci: adiciona step de type-checking na pipeline de MR"
```

## Exemplos de mensagens incorretas

```bash
# ❌ Em inglês
git commit -m "fix: remove ts-node from dependencies"

# ❌ Sem tipo
git commit -m "atualiza dependências"

# ❌ Muito vago
git commit -m "chore: ajustes"

# ❌ Múltiplos escopos em um commit
git commit -m "feat: implementa endpoint e corrige bug de validação e atualiza testes"

# ❌ No imperativo errado (não use "implementado", use "implementa")
git commit -m "feat: endpoint de infrações implementado"
```

---

## Operações que requerem confirmação do usuário

Antes de executar qualquer uma das operações abaixo, **sempre pergunte ao usuário**:

| Operação | Por quê perguntar |
|----------|-------------------|
| `git push` / `git push --force` | Envia para o repositório remoto — irreversível sem intervenção |
| `git revert` | Cria um commit de reversão — pode gerar conflitos |
| `git reset --hard` | Descarta mudanças locais permanentemente |
| `git merge` | Altera histórico da branch |
| `git rebase` | Reescreve histórico — pode causar problemas em branches compartilhadas |
| `git commit --amend` | Reescreve o último commit |
| Abertura de MR/PR | Decisão do usuário sobre quando está pronto para revisão |

Nunca execute essas operações de forma silenciosa ou automática.

---

## Regras desta skill

- **Nunca commite em `master` ou `main`** — verificar branch antes de qualquer commit
- **Nunca use `git add .`** sem revisar o diff antes
- **Nunca faça push** sem confirmar com o usuário
- **Nunca reverta commits** sem confirmar com o usuário
- **Nunca faça merge, rebase ou squash** sem confirmar com o usuário
- **Nunca use `--amend`** em commits já publicados no remoto
- Mensagens **sempre em português do Brasil**, no imperativo, com tipo conventional commits
- Preferir **muitos commits pequenos** a poucos commits grandes
