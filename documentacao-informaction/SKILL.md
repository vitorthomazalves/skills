---
name: documentacao-informaction
description: Escrever documentação no padrão da equipe do Vitor com os 4 modelos oficiais — Notas de Lançamento (Release Notes), Troubleshooting (Base de Conhecimento), Documentação de API e Manual do Usuário —, com a mesma estrutura, cores e fontes, gerando o PDF A4. Use para qualquer documentação de sistema, rotina, erro, versão ou integração.
---

# Documentação no padrão InformAction

Toda documentação segue um dos **4 modelos** desta skill (pasta `modelos/`), com a mesma estrutura de seções, cores e fontes dos modelos de referência de 15/12/2026.

## 1. Escolher o modelo pela pergunta do leitor

| O leitor quer... | Modelo | Arquivo |
|---|---|---|
| saber **o que mudou** numa versão | Notas de Lançamento | `modelos/notas-de-lancamento.html` |
| **resolver um erro** que apareceu | Troubleshooting (Base de Conhecimento) | `modelos/base-de-conhecimento.html` |
| **integrar** um sistema (endpoint, webhook, payload) | Documentação de API | `modelos/documentacao-de-api.html` |
| **aprender a usar** uma rotina, do começo ao fim | Manual do Usuário | `modelos/manual-do-usuario.html` |

- Um documento, um propósito. Se o pedido mistura (ex.: manual + erros comuns), faça dois documentos e ligue um ao outro.
- Pedido que não se encaixa (proposta, relatório, ata): use o modelo mais próximo na formatação e diga isso ao usuário.

## 2. Estrutura obrigatória de cada modelo

**Notas de Lançamento** (índigo `#312e81`, títulos e texto em Georgia)
- Chapéu "Boletim de atualização de produto • [Produto]"; título "Notas de Lançamento — Versão X.Y.Z"; linha com **Data de Liberação** e **Classificação**.
- Resumo em itálico (1–2 frases, em linguagem de negócio).
- 1. Novas funcionalidades · 2. Melhorias de desempenho e usabilidade · 3. Correções de estabilidade (tabela **Referência | Descrição da Correção Aplicada**, referência = ISSUE/chamado). Omita a seção que não tiver item.
- Cada item: **nome em negrito:** quem ganha, o que passa a fazer, onde (tela/menu), com números medidos quando houver.

**Troubleshooting / Base de Conhecimento** (laranja `#c2410c`, Arial)
- Faixa de cabeçalho com chapéu "Base de conhecimento • Diagnóstico e resolução", título do erro e ficha **Código | Componente | Severidade**.
- 1. Sintoma Observado (com a **mensagem de erro exata** na caixa vermelha) · 2. Causa Raiz · 3. Procedimento de Resolução (passos numerados com o caminho de menu em negrito; tabela **Campo | Valor Exemplo | Critério de Verificação** quando há parâmetros; **Cenário A / B** quando a correção depende do diagnóstico; último passo = como confirmar que resolveu).

**Manual do Usuário** (azul `#1e3a8a`, Arial)
- Chapéu "Manual do usuário final • [Produto]"; título "Guia de [Rotina]"; ficha **Módulo | Público-alvo | Versão do sistema**.
- 1. Visão Geral · 2. Pré-requisitos Operacionais (perfil de acesso, cadastros, arquivos) · 3. Procedimento Passo a Passo (uma ação por passo, nomes exatos de menus, botões e campos) · caixa **Nota de Auditoria e Segurança** (bloqueios, estornos, quem pode desfazer) quando houver.

**Documentação de API** (verde-azulado `#0f766e`, cabeçalho escuro `#18181b`, detalhes em fonte mono)
- Cabeçalho com Serviço e Protocolo, título da integração e a rota (**MÉTODO** + URL).
- 1. Propósito da Integração · 2. Especificação Técnica do Endpoint (tabela: Protocolo e Timeout, Content-Type, Autenticação/Header de Segurança) · 3. Payload de Exemplo · 4. Política de Retentativas (tabela **Tentativa | Intervalo | Comportamento**). Acrescente, se existirem, Respostas e Códigos de Erro.
- Payload com dados fictícios. **Nunca** colocar token, segredo ou dado real de cliente.

Rodapé de todos: à esquerda "[Produto] • [tipo] v[versão]" (meta `rodape` do HTML), à direita "Página X de Y".

## 3. Como produzir

1. Copie o modelo escolhido, troque todo texto entre `[colchetes]` e remova seções sem conteúdo. Mantenha classes e o CSS do modelo (cores, fontes e espaçamentos são o padrão).
2. Prints (Manual e Troubleshooting): `<img>` com largura máxima de 100% logo após o passo a que se referem, com legenda curta; recorte só a área que interessa e tampe dados de cliente.
3. Gere o PDF A4:
   ```
   python3 scripts/gerar_pdf.py documento.html documento.pdf
   ```
   (requer Playwright com Chromium ou um Chrome instalado). Abra o PDF e confira: páginas, quebras no meio de tabela, texto entre colchetes esquecido.
4. Entrega padrão: o **PDF**. Se o usuário pedir outro formato (Word, doc do Claude, artigo do Movidesk), mantenha a mesma estrutura de seções e a cor do modelo; no artigo do Movidesk, use o HTML do corpo do modelo.
5. Nome do arquivo: `AAAA-MM-DD-tipo_assunto.pdf` (ex.: `2026-12-15-base_conhecimento_remessa_cnab240.pdf`).

## 4. Escrita

- Português claro, frases curtas, voz ativa. Escreva para o leitor do modelo: cliente/usuário final no Manual e no Troubleshooting, técnico na API, gestor e usuário nas Notas.
- Nomes de menus, telas, botões e campos **exatamente** como aparecem no sistema, em negrito; caminho com `>` (ex.: **Financeiro > Movimentação > Conciliação Bancária**).
- Concreto: valores, limites, exemplos. "Configure corretamente o parâmetro" não ajuda; "preencha **Modalidade da Carteira** com o código do convênio" ajuda.
- Nada de enfeite e jargão de IA: sem "robusto", "abrangente", "perfeito para", "vale ressaltar", "em suma", emojis ou frases de efeito. Sem repetir a mesma informação em duas seções.
- Só escreva o que foi confirmado (tela vista, teste feito, artigo ou ISSUE). O que não foi confirmado fica fora ou é marcado para o autor validar.
- Documento com data e versão do sistema: documentação sem versão envelhece sem ninguém perceber.

## Pronto quando

- [ ] Modelo certo para a pergunta do leitor, com todas as seções obrigatórias e nenhuma vazia.
- [ ] Nenhum texto entre colchetes restante; menus e campos com os nomes reais.
- [ ] Sem dados reais de cliente, senhas ou tokens.
- [ ] PDF gerado e conferido (páginas, quebras, rodapé).
