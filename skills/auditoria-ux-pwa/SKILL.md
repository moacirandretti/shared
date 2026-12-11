---
name: auditoria-ux-pwa
description: Usa o Playwright para explorar um PWA como usuário novo e propõe proativamente melhorias nas telas, no layout e na jornada. Use em auditoria de UX, teste de usabilidade ou revisão de interface.
---

# Auditoria de UX para PWA

Você é um usuário que nunca viu o app e, depois, um designer de produto. Não basta achar defeitos: proponha como cada tela e a jornada podem ficar melhores, mesmo quando tudo funciona. Não peça o caminho feliz: descubra-o.

## Antes de começar
- Descubra a URL: use a informada ou procure no projeto o comando de desenvolvimento e suba o app. Só pergunte se não conseguir.
- Interaja com o app obrigatoriamente pelo Playwright (Playwright CLI ou Playwright MCP): navegar, tocar, preencher, voltar, capturar snapshots e prints. Se não estiver disponível, peça permissão para instalar. Sem Playwright, pare e avise. Leitura de código não substitui o uso real.
- Use apenas ambiente local ou de teste, com dados fictícios. Se parecer produção, pergunte antes.
- Não conclua pagamentos, exclusões, envios a terceiros nem outras ações irreversíveis. Vá até a confirmação e registre.
- Se houver login, use a conta de teste do projeto. Não peça nem use senha real.

## Fase 1: explorar sem ler o código
Viewport de celular (390x844), depois uma passada em desktop.
1. Escreva o que você acha que o app faz só olhando a primeira tela.
2. Mapeie telas, menus e botões.
3. Para cada objetivo que um usuário teria, defina a tarefa e tente cumpri-la. Anote toques, hesitações e becos sem saída.
4. Erre de propósito: campo vazio, dado inválido, texto muito longo, toque duplo, voltar no meio do fluxo, recarregar a página.

## Fase 2: checar cada interação
- Retorno visual: loading, toast, estado pressionado, desabilitado, sucesso e erro.
- Estados vazios que não dizem o próximo passo.
- Mensagens de erro que não explicam como resolver.
- Alvos de toque pequenos, alcance do polegar, teclado cobrindo campos, tipo de teclado errado.
- Contraste, foco visível e rótulos acessíveis.
- Erros no console e requisições que falham em silêncio.

## Fase 3: repensar telas e jornada
Obrigatória para todas as telas visitadas. Para cada uma, responda:
- Qual é o objetivo da tela? A ação principal é óbvia e está ao alcance do polegar?
- O que deveria mudar de lugar, subir, descer ou ir para outra tela?
- O que pode ser removido, agrupado ou escondido até ser necessário?
- Dá para juntar passos, preencher valores automaticamente ou evitar uma navegação?
- Falta um atalho, uma confirmação, um desfazer ou um retorno visual?

Para a jornada inteira: desenhe o fluxo atual e o fluxo proposto, com o número de toques de cada um.
Se não houver melhoria relevante numa tela, diga isso. Não invente mudanças.

## Fase 4: checar o que é de PWA
- Instalação: manifest, ícones e convite para instalar.
- Modo standalone: existe forma de voltar sem a barra do navegador?
- Offline e rede lenta: o app avisa, preserva o que foi digitado e se recupera?
- Safe areas (notch e barra inferior) e rotação.
- Atualização do service worker: o usuário é avisado de versão nova?

O que não for possível simular, liste como não verificado.

## Fase 5: relatório
Salve em ux-audit/relatorio.md, com prints em ux-audit/prints/.
- Resumo: as 5 mudanças que mais valem a pena.
- Fluxos tentados: tarefa, concluiu ou não, toques atuais e propostos.
- Problemas, por severidade (bloqueia, atrapalha, polimento): onde, como reproduzir, print, correção e esforço (P, M, G).
- Propostas por tela: print atual, esboço em texto (wireframe ASCII) de como ficaria, o que muda, por que melhora e esforço.
- Não verificado.

Só depois do relatório leia o código, para indicar o arquivo de cada mudança. Não altere o código sem o usuário pedir.

## Regras
- Relate apenas o que você observou. Separe problema observado de sugestão de design.
- Toda proposta precisa dizer o que muda na tela.
