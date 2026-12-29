---
name: n8n-primeiros-passos
description: Começar com o n8n do zero e montar automações confiáveis para a equipe de suporte — onde instalar, conceitos básicos, primeiros fluxos com Movidesk e e-mail, credenciais, tratamento de erro e cuidados de produção. Use para planejar, montar, revisar ou corrigir fluxos do n8n.
---

# n8n — primeiros passos e fluxos que não quebram

O n8n monta automações ligando "caixinhas" (nós): **um gatilho** (horário, webhook, novo e-mail) e **ações** (chamar API, filtrar, transformar, enviar e-mail ou mensagem). Bom para integrações e rotinas da equipe sem escrever um programa inteiro.

## Como trabalhar

1. Comece pelo **problema**, não pela ferramenta: o que hoje é feito à mão, com que frequência e quanto tempo leva.
2. Desenhe o fluxo em 4 a 8 passos em texto antes de abrir o n8n (gatilho → busca → filtro → ação → aviso de erro).
3. Monte e teste com dados reais em modo de teste; só ative depois de ver a execução completa dar certo.
4. O que já funciona em outro lugar (ex.: o agente de triagem em Python) **não precisa migrar**. O n8n entra para o que é novo.

## 1. Onde rodar

| Opção | Quando | Cuidados |
|---|---|---|
| **n8n Cloud** (assinatura) | Para começar rápido, sem manter servidor | Custo mensal por volume de execuções: conferir os planos atuais no site |
| **No VPS (Docker)** — ex.: o da Hostinger | Para ter controle e custo fixo; a Hostinger tem modelo de VPS com n8n | Memória: confira se o VPS aguenta o n8n junto com o que já roda nele; HTTPS e backup por sua conta |
| **No seu PC** (`npx n8n` ou Docker Desktop) | Só para aprender e testar | Desligou o PC, parou tudo; webhooks externos não chegam |

- A licença do n8n permite uso interno da empresa; revender o n8n como serviço para terceiros não. Confira os termos atuais se for oferecer algo a clientes.
- **Auto-hospedado:** guarde em lugar seguro a `N8N_ENCRYPTION_KEY` (sem ela, todas as credenciais salvas se perdem), use HTTPS com domínio (`WEBHOOK_URL`), ligue a limpeza de execuções antigas (`EXECUTIONS_DATA_PRUNE=true`, `EXECUTIONS_DATA_MAX_AGE`) e faça backup do volume de dados. Com poucos fluxos, o banco padrão (SQLite) serve; com volume, Postgres.

## 2. Conceitos que você vai usar todo dia

- **Workflow:** o fluxo inteiro. **Nó:** cada passo. **Execução:** cada vez que o fluxo roda (fica no histórico, com os dados de cada nó: é ali que se depura).
- **Gatilhos:** *Schedule Trigger* (horário), *Webhook* (outro sistema avisa), gatilhos de app (novo e-mail, nova linha na planilha), *Manual* (para testar).
- **Dados:** cada nó recebe e devolve uma lista de itens em JSON. Para usar um valor: expressão `{{ $json.campo }}`; de outro nó: `{{ $('Nome do nó').item.json.campo }}`.
- **Nós mais usados:** *HTTP Request* (qualquer API, como a do Movidesk), *Edit Fields (Set)*, *IF* / *Switch*, *Filter*, *Merge*, *Loop Over Items*, *Wait*, *Code* (JavaScript ou Python para o que não dá com nós), *Send Email*, *Google Sheets*.
- **Credenciais:** cadastradas uma vez em *Credentials* e escolhidas no nó. Token nunca escrito no meio do fluxo nem em nó Code.

## 3. Primeiros fluxos sugeridos para o suporte

1. **Resumo diário dos tickets** — Schedule (8h, seg a sex) → HTTP Request na API do Movidesk (tickets abertos) → Code agrupa por analista e status → e-mail ou mensagem para a equipe.
2. **Ticket parado** — Schedule (de hora em hora) → busca tickets sem ação há mais de X horas úteis → avisa o responsável.
3. **Cliente respondeu** — tickets que voltaram de "aguardando cliente" com resposta nova → avisa o analista.
4. **Lembrete de apontamento** — Schedule no fim do dia → confere o aponta → lembra quem não lançou.

Comece pelo 1: é só leitura, não altera nada no Movidesk e mostra rápido o valor.

**API do Movidesk:** limite de cerca de 10 requisições por minuto. Peça só os campos necessários (`$select`), filtre na própria consulta (`$filter`) e, em laços, coloque um *Wait* entre as chamadas. Token em credencial do tipo *Query Auth* ou equivalente, nunca na URL digitada no nó.

## 4. Regras para não quebrar

- **Fluxo de erro global:** crie um workflow com o gatilho *Error Trigger* que manda e-mail ou mensagem com nome do fluxo, nó que falhou, mensagem e link da execução. Em cada fluxo, *Settings > Error Workflow* aponta para ele. Falha silenciosa é o pior caso.
- **Timeout e nova tentativa:** no *HTTP Request*, defina *Timeout* (ex.: 30 s) e, em *Settings*, *Retry On Fail* (3 tentativas, espera de alguns segundos). Erro 400/401/404 não adianta repetir.
- **Não processar duas vezes:** gatilho de horário pode pegar o mesmo ticket na rodada seguinte, e webhook pode chegar repetido. Guarde o que já foi tratado (planilha, banco ou *data store*) e filtre antes de agir.
- **Tipos no IF:** `"true"` (texto) não é `true` (booleano), e `"10"` não é `10`. Converta antes de comparar; use `.trim()` em textos.
- **Webhook:** a *Test URL* só funciona enquanto você testa; integrações usam a *Production URL*, que só responde com o fluxo **ativo**.
- **Fluxos pequenos:** um fluxo por objetivo; partes repetidas viram sub-workflow (*Execute Workflow*).
- **Nome nos nós:** "Busca tickets abertos" em vez de "HTTP Request1". Renomear um nó quebra expressões que o citam: confira depois.
- **Backup e versão:** exporte os fluxos (menu *Download* ou API) para uma pasta versionada antes de grandes mudanças. Não guarde credenciais nesse export.
- **Ações que escrevem** (alterar ticket, enviar ao cliente): teste com um ticket de teste e comece com aviso interno, antes de automatizar a escrita.

## Armadilhas

- Começar pelo fluxo mais complexo (o que altera tickets) em vez do de leitura.
- Deixar o fluxo ativo sem fluxo de erro: ele para e ninguém fica sabendo.
- Rodar a cada minuto o que pode rodar de hora em hora: estoura o limite da API e o histórico.
- Perder a chave de criptografia no VPS: recadastrar todas as credenciais.
- Guardar dados de cliente em planilha pública ou em nó de log.

## Pronto quando

- [ ] O problema e o fluxo estão escritos em poucos passos.
- [ ] Credenciais cadastradas em *Credentials*; nada sensível nos nós.
- [ ] Timeout, nova tentativa e controle de duplicidade nos pontos certos.
- [ ] Fluxo de erro global configurado e testado (forçando uma falha).
- [ ] Execução real conferida no histórico antes de ativar; export de backup feito.
