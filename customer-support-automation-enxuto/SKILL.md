---
name: customer-support-automation-enxuto
description: Desenhar ou revisar atendimento com IA para suporte B2B (help desk como o Movidesk): níveis de confiança para decidir quando a IA responde, sugere ou passa para o humano, base de conhecimento com dono e revisão, passagem com contexto, SLA por contrato e métricas que importam.
---

# Atendimento com IA — versão enxuta (suporte B2B)

Bom atendimento com IA não é "o bot resolver tudo": é a IA resolver o que tem certeza, preparar o resto para o analista e nunca deixar o cliente sem retorno. Esta skill é para suporte B2B (sistemas, ERP, SaaS) operado num help desk como o Movidesk, Zendesk ou Freshdesk.

## Como trabalhar

1. Pergunte: canais (e-mail, portal, WhatsApp, telefone), volume por dia, tamanho da equipe, o que já é automatizado e onde estão os gargalos.
2. Proponha mudanças em ordem de impacto, cada uma com o que muda para o cliente e para o analista.
3. Metas numéricas de mercado são referência: defina as metas a partir das primeiras semanas medidas.
4. **Transparência:** o cliente sabe quando fala com um assistente automático. Não disfarce a IA de humano.

## 1. Três níveis de resposta

Toda mensagem é classificada (assunto, gravidade, humor do cliente) e recebe uma **confiança**:

| Nível | Quando | O que acontece |
|---|---|---|
| **Resolver** | Pergunta coberta por artigo revisado, sem risco (ex.: "onde emito a 2ª via?") | A IA responde ao cliente, identificada como assistente |
| **Sugerir** | Hipótese forte, mas precisa de olhar técnico | A IA escreve nota interna com a resposta pronta; o analista revisa e envia |
| **Encaminhar** | Causa desconhecida, cliente irritado, risco (dados, financeiro, fiscal) | Vai direto ao analista com o contexto montado, sem sugestão forçada |

- Comece só com **Sugerir** (a IA nunca fala sozinha com o cliente). Libere **Resolver** depois de medir que as sugestões de confiança Alta acertam quase sempre.
- Rebaixe a confiança quando: cliente irritado ou ameaçando cancelar, urgência alta (sistema parado, prazo legal), várias dúvidas na mesma mensagem, ou falta de dados/prints.
- **Recalibre todo mês:** compare a confiança declarada com o que o analista de fato fez.

## 2. Base de conhecimento que a IA consegue usar

- **Um artigo por problema**, com: sintoma e mensagem de erro exata, causa, passo a passo, exceções, produto/versão a que se aplica.
- **Dono e data de revisão** em cada artigo. Artigo sem revisão há mais de 6–12 meses: a IA avisa "conferir se continua válido" e perde prioridade.
- Fontes em ordem de confiança: base própria da equipe → casos já resolvidos (com o que de fato resolveu e a correção do fornecedor, se houver) → base do fabricante (só do produto do cliente).
- **A IA nunca inventa** política, prazo, preço, tela ou parâmetro que não esteja numa fonte. Sem fonte, diz que precisa confirmar.

## 3. Passagem para o analista (sem perder contexto)

A nota que o analista recebe traz, em poucas linhas:

- Cliente, produto/versão, e os **chamados dele nos últimos 30 dias** (quantos, quais estão em aberto).
- **Humor do cliente** e se ele já cobrou retorno.
- Resumo do problema, mensagem de erro exata (inclusive a dos prints e anexos) e a sequência do que o cliente disse.
- Confiança, causa provável, resposta sugerida, casos parecidos e artigos.

Ao passar para humano, o cliente recebe aviso de que o chamado foi encaminhado e para quem; nunca silêncio.

## 4. SLA por contrato

- Defina **primeira resposta** e **solução** por prioridade e por contrato (ex.: crítico = sistema parado ou prazo legal).
- Ordene a fila por prioridade e depois por antiguidade; chamado perto de estourar o SLA sobe.
- Fora do expediente: resposta automática com o horário de retorno e o canal de emergência, se houver.

## 5. Respostas prontas (macros)

- Macro é base, não texto final: o analista ajusta 1–2 frases ao caso.
- Use variáveis (nome, número do chamado, prazo) e tom de pessoa, sem "Prezado cliente, comunicamos que...".
- Revise as macros quando um artigo mudar.

## 6. Métricas que importam

| Métrica | O que mostra |
|---|---|
| Tempo até a primeira resposta | Se o cliente fica esperando |
| Tempo até a solução | Eficiência real |
| **Reabertura em 7 dias** | Se "resolvido" era mesmo resolvido |
| Resolvido no primeiro retorno | Qualidade da primeira resposta |
| Acerto da IA por nível de confiança | Se a confiança declarada é confiável |
| Satisfação (CSAT) pós-atendimento | Percepção do cliente |

Não meça sozinhos: volume de chamados, mensagens enviadas, tempo logado.

## 7. Sinais de risco de perder o cliente

- Vários chamados abertos ao mesmo tempo, cobranças de retorno repetidas, humor irritado em sequência, menção a cancelar/Procon/jurídico, chamado crítico reaberto.
- Ação: avisar a liderança e o responsável pela conta, com o histórico, antes que o cliente cancele.

## Armadilhas

- IA respondendo ao cliente sem medir antes o acerto das sugestões.
- Confiança alta com cliente irritado: humano primeiro.
- Base sem dono: envelhece e a IA passa a errar com segurança.
- Usar artigo de outro produto do mesmo fabricante (ex.: ERP Senior em ticket do ERP Mega).
- "Resolvido" sem medir reabertura.
- Passagem ao humano sem avisar o cliente.

## Pronto quando

- [ ] Toda mensagem recebe confiança (Alta/Média/Baixa) com motivo, e a IA só responde ao cliente no nível liberado.
- [ ] Artigos com dono, data de revisão e aviso de artigo antigo.
- [ ] Nota para o analista com contexto do cliente, humor, erro exato e sugestão.
- [ ] SLA por contrato e fila ordenada por prioridade.
- [ ] Reabertura, tempo de resposta e acerto por confiança medidos todo mês.
