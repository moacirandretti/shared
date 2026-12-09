---
name: gerar-postmortem
description: "Use quando o usuário solicitar a criação de um documento de post-mortem após a resolução de um incidente. Oferece dois modos - entrevista interativa ou extração de contexto existente. Gera documento blameless seguindo práticas do Google SRE Book."
---

## Objetivo

Gerar um documento de post-mortem blameless e estruturado após a resolução de um incidente, seguindo as melhores práticas do Google SRE Book e SRE Workbook. O documento deve:

- Documentar o incidente de forma objetiva e sem culpar pessoas
- Identificar fatores contribuintes (não apenas "causa raiz" única)
- Gerar ações classificadas por tipo (Prevent/Detect/Mitigate)
- Servir como referência para prevenir recorrência

## Antes de começar — Escolha do modo de coleta

**Sempre pergunte ao usuário:**

> "Como deseja coletar as informações do incidente?
> 
> 1. **Entrevista interativa** — Faço perguntas estruturadas uma a uma
> 2. **Extrair do contexto** — Uso informações já disponíveis na conversa, git log, logs e documentos
> 
> Qual prefere?"

### Modo 1: Entrevista interativa

Faça as perguntas abaixo **uma de cada vez**, aguardando resposta:

1. "O que aconteceu? Descreva o problema em uma frase."
2. "Quando começou o impacto para os usuários? (data e hora)"
3. "Quando foi resolvido?"
4. "O que/quem foi afetado? (sistemas, usuários, processos)"
5. "Qual foi o gatilho? (deploy, config, carga, dependência externa)"
6. "Por que o gatilho causou o problema? (o que permitiu que acontecesse)"
7. "Como foi detectado? (alerta, usuário, monitoramento manual)"
8. "Quanto tempo levou para detectar após início do impacto?"
9. "O que foi tentado que NÃO funcionou?" (importante!)
10. "O que resolveu o problema?"
11. "Teve algo que deu sorte? (poderia ter sido pior mas não foi)"

### Modo 2: Extrair do contexto

Colete automaticamente de:
- Conversa atual com o usuário
- `git log` e `git diff` recentes
- Logs de CI/CD se mencionados
- Tickets/issues referenciados
- Qualquer documento compartilhado

Depois, apresente um resumo e pergunte: "Essas informações estão corretas? Falta algo?"

## Classificação de severidade

| Severidade | Critério | Requer post-mortem completo? |
|------------|----------|------------------------------|
| **Crítica** | Sistema indisponível, perda de dados, impacto financeiro direto | Sim, em até 2 dias úteis |
| **Alta** | Funcionalidade crítica indisponível, muitos usuários afetados | Sim, em até 5 dias úteis |
| **Média** | Funcionalidade degradada, impacto limitado | Simplificado, em até 1 semana |
| **Baixa** | Problema menor, workaround disponível | Opcional, apenas registro |

## Métricas de tempo obrigatórias

Sempre calcule e inclua:

| Métrica | Definição |
|---------|-----------|
| **TTD** (Time to Detect) | Tempo desde início do impacto até primeiro alerta/detecção |
| **TTA** (Time to Acknowledge) | Tempo desde detecção até alguém assumir o incidente |
| **TTM** (Time to Mitigate) | Tempo desde assumir até resolver |
| **Impacto total** | Duração total de impacto para usuários |

## Estrutura do documento

Crie o arquivo em `docs/postmortems/YYYY-MM-DD-<slug-descritivo>.md`

```markdown
# Post-Mortem: <Título descritivo do incidente>

**Incident ID:** <ID>  
**Data do Incidente:** YYYY-MM-DD  
**Data da Resolução:** YYYY-MM-DD  
**Severidade:** Crítica | Alta | Média | Baixa  
**Sistema Afetado:** <identificação>  
**Autor:** <equipe>  
**Status:** Rascunho | Em revisão | Final  
**Facilitador:** <pessoa de outra equipe, não envolvida na resposta>  

---

## Resumo Executivo

<3-4 linhas: O que quebrou, como foi detectado, o que está mudando. Escreva por último.>

---

## Métricas de Tempo

| Métrica | Valor |
|---------|-------|
| **TTD** (Time to Detect) | X min |
| **TTA** (Time to Acknowledge) | X min |
| **TTM** (Time to Mitigate) | X min |
| **Impacto total para usuários** | X min |

---

## Linha do Tempo (UTC-3)

| Data/Hora | Evento | Fonte |
|-----------|--------|-------|
| YYYY-MM-DD HH:MM | <evento> | <log/alerta/chat/etc> |

**Inclua obrigatoriamente:**
- O gatilho (mesmo se horas antes da detecção)
- Caminhos errados investigados (dead ends)
- Eventos de comunicação (status page, notificações)

---

## Impacto

- **Quantidade:** <números, não adjetivos - "1.400 requisições" não "muitas requisições">
- **Quem foi afetado:** <usuários, sistemas, processos>
- **O que experimentaram:** <erro, lentidão, indisponibilidade>
- **Duração:** <tempo de impacto>
- **Custo:** <tickets de suporte, SLA, error budget consumido>

---

## Causa Raiz e Fatores Contribuintes

### Gatilho

<O que disparou o incidente - deploy, config, carga, etc>

### Fatores Contribuintes

| Pergunta | Análise |
|----------|---------|
| **Por que foi possível?** | <o que permitiu que o gatilho causasse problema> |
| **Por que não foi detectado antes?** | <testes, staging, review> |
| **Por que a detecção demorou X min?** | <thresholds de alerta, sinais faltando> |
| **Por que a mitigação demorou X min?** | <contexto faltando, hipótese errada inicial> |

### Como fez sentido no momento

<Reconstrua o que cada pessoa sabia no momento da decisão. "O engenheiro de plantão foi ao banco primeiro porque 80% dos incidentes anteriores eram de banco." Isso NÃO é culpa - é contexto.>

### Onde tivemos sorte

<Near misses - o que poderia ter sido pior mas não foi. Ex: "Nenhuma fraude passou durante a janela">

### O que funcionou bem

1. <item>
2. <item>

---

## Ações de Melhoria

| # | Ação | Tipo | Responsável | Prazo | Ticket | Status |
|---|------|------|-------------|-------|--------|--------|
| 1 | <ação específica e mensurável> | Prevent | <nome, não equipe> | YYYY-MM-DD | <link> | Pendente |
| 2 | <ação> | Detect | <nome> | YYYY-MM-DD | <link> | Pendente |
| 3 | <ação> | Mitigate | <nome> | YYYY-MM-DD | <link> | Pendente |

**Tipos de ação:**
- **Prevent:** Evita que o problema ocorra
- **Detect:** Detecta mais rápido quando ocorrer
- **Mitigate:** Reduz impacto/tempo de resolução

**Regra:** Cada ação deve ser pequena o suficiente para fechar em 30 dias.

### Considerado e rejeitado

| Ideia | Motivo da rejeição |
|-------|-------------------|
| <ideia descartada> | <por que não faz sentido> |

<Documentar ideias rejeitadas evita que sejam repropostas no próximo incidente>

---

## Owners e Follow-up

| Papel | Pessoa |
|-------|--------|
| Dono do documento até fechar ações | <nome> |
| Check de 30 dias | <nome>, <data> |
| Aprovado como final | <cargo/nome> |

---

## Queries/Comandos Úteis

### <Título>

```sql
-- Propósito: <o que essa query verifica>
<query com placeholders como <ID>>
```

---

## Referências

- <PR/MR relacionado>
- <Runbook usado>
- <Dashboard de monitoramento>
- <Incidentes anteriores similares>
```

## Regras de escrita blameless

### Use roles na narrativa, nomes só nos owners

✅ "O engenheiro de plantão investigou o banco por 15 minutos"
❌ "João investigou o banco por 15 minutos"

Nomes aparecem **apenas** na tabela de ações (quem é responsável por cada item).

### Elimine linguagem contrafactual

❌ "Deveria ter verificado", "Falhou em notar", "Negligenciou"
✅ "O alerta não foi reconhecido por 14 minutos" (fato que pode ser corrigido)

### Dead ends são dados, não vergonha

Sempre inclua investigações que não deram resultado. "19 minutos verificando o banco que estava saudável" é informação valiosa — mostra onde a observabilidade falhou.

### "Erro humano" é onde a investigação COMEÇA, não termina

Se a causa raiz diz "erro humano", pergunte: "Por que esse erro foi possível? O que o sistema deveria ter impedido?"

## Regras desta skill

- **Sempre** pergunte o modo de coleta antes de começar
- **Sempre** salve em `docs/postmortems/`
- **Sempre** use UTC-3 na linha do tempo
- **Sempre** inclua métricas TTD/TTA/TTM
- **Sempre** classifique ações como Prevent/Detect/Mitigate
- **Sempre** documente "Considerado e rejeitado"
- **Sempre** inclua a seção "Onde tivemos sorte"
- **Sempre** use roles na narrativa, nomes só nos owners
- **Nunca** use linguagem que atribui culpa ("deveria ter", "falhou em")
- **Nunca** omita dead ends — caminhos errados são aprendizado
- **Nunca** deixe ações sem dono individual (nome, não equipe)
- **Nunca** crie ações maiores que 30 dias

## Referências

Baseado em:
- [Google SRE Book - Chapter 15: Postmortem Culture](https://sre.google/sre-book/postmortem-culture/)
- [Google SRE Book - Appendix D: Example Postmortem](https://sre.google/sre-book/example-postmortem/)
- [Google SRE Workbook - Postmortem Culture](https://sre.google/workbook/postmortem-culture/)
- [Etsy - Blameless PostMortems and a Just Culture](https://www.etsy.com/codeascraft/blameless-postmortems)
