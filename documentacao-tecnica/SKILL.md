---
name: documentacao-tecnica
description: Padrão de documentação técnica do Vitor (InformAction). Use sempre que pedirem uma documentação, release notes, notas de lançamento, artigo de troubleshooting/base de conhecimento, documentação de API/webhook ou manual/guia do usuário — segue a estrutura e o visual dos 4 modelos oficiais.
---

# Documentação Técnica — padrão de 4 modelos

Toda documentação segue **um** destes quatro modelos. Os templates prontos ficam em `templates/`:
copie o arquivo do modelo, troque os `[marcadores]` pelo conteúdo real e mantenha o CSS como está.

| Pedido | Modelo | Template | Cor de destaque |
|---|---|---|---|
| O que mudou numa versão / pacote / build | Notas de Lançamento | `templates/release-notes.html` | azul-marinho `#2b2f7a` |
| Um erro, sua causa e como resolver | Troubleshooting (Base de Conhecimento) | `templates/troubleshooting.html` | terracota `#b4461b` |
| Endpoint, webhook, integração, payload | Documentação de API | `templates/api.html` | verde-azulado `#0f766e` |
| Como o usuário executa uma rotina | Manual do Usuário | `templates/manual.html` | azul royal `#1d4ed8` |

Se o pedido não deixar claro qual modelo usar, pergunte antes de escrever.

## Regras comuns aos 4 modelos

- **Idioma:** português do Brasil, tom impessoal e direto ("Acesse o menu…", "Clique em…").
- **Cabeçalho:** linha de categoria em CAIXA-ALTA espaçada e colorida (ex.: `MANUAL DO USUÁRIO FINAL • [PRODUTO]`) acima do título.
- **Seções numeradas** (`1.`, `2.`, `3.`…) com título colorido e fio horizontal.
- **Rodapé:** à esquerda `[Produto/Equipe] • [Tipo do documento + versão ou código]`; à direita `Página X de Y`.
- **Convenções de texto:**
  - Caminhos de menu e nomes de botões, abas e campos em **negrito**, com `>` entre os níveis: **Financeiro > Movimentação > Conciliação Bancária**.
  - Exemplos e nomes de telas/apps em *itálico*.
  - Códigos, valores literais, perfis, extensões, tabelas e campos do banco, status de API e mensagens de erro em fonte monoespaçada.
  - Números de impacto em negrito (ex.: reduzido em **65%**).
- **Uma página sempre que possível.** Para caber, enxugue o texto; não diminua a fonte.
- **Fontes:** Inter/Arial no corpo (Georgia só nas Release Notes) e JetBrains Mono/Consolas no código.

## Estrutura de cada modelo

### 1. Notas de Lançamento (Release Notes)
Categoria `BOLETIM DE ATUALIZAÇÃO DE PRODUTO • [PRODUTO]` → título `Notas de Lançamento — Versão X.Y.Z` → linha `Data de Liberação | Classificação` → resumo em itálico com barra lateral.
1. **Novas Funcionalidades (Features):** lista; cada item começa com o nome em negrito e dois-pontos.
2. **Melhorias de Desempenho e Usabilidade:** mesmo formato.
3. **Correções de Estabilidade (Bug Fixes):** tabela `Referência | Descrição da Correção Aplicada`, com o nº do ticket em monoespaçado. A descrição começa com "Corrigido um comportamento em que…" ou "Resolvida a falha de…".
Omita uma seção que não tenha itens.

### 2. Troubleshooting (Base de Conhecimento)
Bloco de cabeçalho com fundo claro: categoria `BASE DE CONHECIMENTO • DIAGNÓSTICO E RESOLUÇÃO`, título curto do erro e faixa `Código | Componente | Severidade`.
1. **Sintoma Observado:** o que o usuário fazia e o que ocorre, e depois a mensagem **literal** no bloco vermelho monoespaçado.
2. **Causa Raiz:** o porquê, com campos e parâmetros em negrito.
3. **Procedimento de Resolução:** passos numerados. Quando houver o que conferir, use a tabela de cabeçalho escuro `Campo de Configuração | Valor Exemplo | Critério de Verificação`. Quando houver caminhos diferentes, use *Cenário A (…)* e *Cenário B (…)* como subitens. O último passo é reprocessar ou validar.
Para o MegaERP, a causa e a solução vêm da pesquisa na Base de Conhecimento da Senior e do banco do cliente; não invente parâmetros.

### 3. Documentação de API
Cabeçalho escuro: `SERVIÇO: [nome]` à esquerda e `PROTOCOLO: [...]` à direita, título, e a linha do endpoint com o método em destaque.
1. **Propósito da Integração:** quem é notificado/consome e quando.
2. **Especificação Técnica do Endpoint:** tabela de chave e valor (Protocolo e Timeout, Content-Type, Header de Segurança/Autenticação…).
3. **Payload de Exemplo (EVENTO):** JSON real e indentado em bloco de código.
4. **Tabela final** conforme o caso: Política de Retentativas, Códigos de Retorno ou Campos do Payload, com cabeçalho na cor de destaque.

### 4. Manual do Usuário
Categoria `MANUAL DO USUÁRIO FINAL • [PRODUTO]` → título `Guia de …` → tabela de metadados `MÓDULO | PÚBLICO-ALVO | VERSÃO DO SISTEMA` com fio azul embaixo.
1. **Visão Geral:** o que a rotina faz e por quê (1 parágrafo).
2. **Pré-requisitos Operacionais:** lista (perfil de acesso em chip monoespaçado, cadastros prévios, arquivos necessários).
3. **Procedimento Passo a Passo:** passos numerados, um clique ou ação por passo.
Termina com o quadro azul **Nota de [Auditoria e Segurança / Atenção]** quando houver uma restrição, um efeito irreversível ou uma permissão especial.

## Entrega

- **Padrão:** um doc (artefato de documento) seguindo a estrutura acima, quando a pessoa não pedir formato.
- **PDF:** preencha o template HTML e rode
  `python scripts/render_pdf.py documento.html documento.pdf`
  (requer `pip install playwright` e `python -m playwright install chromium`). O script gera o rodapé com a numeração de páginas automaticamente.
- **Word (.docx) / Markdown / Obsidian:** mantenha a mesma ordem de seções, a numeração e as convenções de texto. No Obsidian, use callouts (`> [!info]`, `> [!warning]`) para a nota final e o bloco de erro, e propriedades no frontmatter para os metadados (código, módulo, versão, severidade).
- Nome do arquivo: `[Tipo] - [Assunto].pdf`, ex.: `Troubleshooting - Erro na Geração de Remessa CNAB 240.pdf`.
