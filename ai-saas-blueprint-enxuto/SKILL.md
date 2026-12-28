---
name: ai-saas-blueprint-enxuto
description: Planejar um SaaS com IA vendido no Brasil, do zero ao lançamento — modelo de cobrança, preço por valor, isolamento entre clientes, billing com Pix/boleto e nota fiscal, custo de IA por cliente, trials, limites de plano e métricas.
---

# SaaS com IA — versão enxuta

Um SaaS com IA tem três camadas que precisam fechar a conta juntas: o **produto** (o que o cliente vê), a **cobrança** (como ele paga) e o **custo** (quanto cada cliente gasta de IA e infraestrutura). A maioria dos produtos de IA quebra na terceira.

Use esta skill para planejar o produto antes de escrever código e para revisar um SaaS que já existe.

## Como trabalhar

1. Pergunte primeiro: quem é o cliente (empresa ou pessoa, porte), que resultado ele obtém e como isso é medido. Sem isso, não proponha preço.
2. Siga as etapas abaixo na ordem. Entregue cada uma como decisão + motivo, curto.
3. **Números de mercado são referência, não regra.** Diga de onde vem cada número ou trate como hipótese a validar.
4. **Preços de modelos de IA e de ferramentas mudam com frequência.** Consulte o preço atual (site do fornecedor) antes de calcular custo; nunca use preço de memória.
5. Assuntos fiscais e jurídicos: dê o mapa e recomende validar com contador/advogado.

## 1. Modelo de cobrança (antes do código)

| Mecanismo | Quando usar | Cuidado |
|---|---|---|
| Por usuário (seat) | O valor cresce com o time que usa | Cliente corta usuários para economizar |
| Por uso (créditos, documentos, chamadas) | O valor é proporcional ao uso | Receita menos previsível; exige medição confiável |
| Plano fixo + excedente | Uso previsível com picos | Cobrança-surpresa gera reclamação; avise antes |
| Por resultado | Resultado mensurável e atribuível | Difícil medir; disputa com cliente |

Regra prática: no primeiro produto, **plano fixo por faixas de volume**. Cobrança por uso só quando a medição estiver madura.

## 2. Preço por valor

- **Estime o valor econômico** para o cliente: receita a mais ou custo/horas economizados por mês. Preço costuma ficar numa fração desse valor, não no custo nem no "preço do concorrente".
- **Pesquise disposição a pagar** com 10–30 clientes ideais (Van Westendorp): a partir de que preço é caro demais, caro mas aceitável, um bom negócio, barato demais a ponto de desconfiar.
- **3 planos**, diferenciados por **volume** (usuários, documentos, créditos), não por recursos essenciais cortados. O cliente deve subir de plano porque cresceu, não porque faltou algo básico.
- Plano do meio é o principal (marque como "mais escolhido"); plano anual com desconto (ex.: 2 meses grátis) melhora caixa e retenção.
- **Conta de margem:** preço por cliente ≥ ~3× o custo direto dele (IA + infraestrutura), para cobrir suporte, impostos e taxas. Ajuste pela realidade do produto.

## 3. Isolamento entre clientes (multitenancy)

Padrão para começar: **um banco PostgreSQL com Row-Level Security (RLS)**, coluna `tenant_id` em toda tabela com dados de cliente.

```sql
ALTER TABLE documentos ENABLE ROW LEVEL SECURITY;
ALTER TABLE documentos FORCE ROW LEVEL SECURITY;   -- vale também para o dono da tabela
CREATE POLICY isolamento ON documentos
  USING (tenant_id = current_setting('app.tenant_id')::uuid);
-- A aplicação faz SET app.tenant_id = '<id>' no início de cada requisição/transação.
```

Riscos reais do RLS (teste cada um):
- O RLS **não vale para superusuário nem para papel com `BYPASSRLS`**, e não vale para o **dono da tabela** se não houver `FORCE ROW LEVEL SECURITY`. A aplicação deve conectar com um usuário próprio, que não seja dono das tabelas.
- Esquecer de definir o tenant na conexão (pool de conexões reaproveitadas) mostra dados do cliente anterior ou nenhum dado: defina sempre por transação.
- Banco separado por cliente só quando um contrato ou regulação exigir.

## 4. Cobrança no Brasil

- **Gateway com Pix, boleto e cartão recorrente.** Compare as opções atuais (ex.: Stripe, Asaas, Pagar.me, Mercado Pago, Iugu) em taxas, recorrência, Pix automático e emissão de nota; confirme no site de cada uma o que suportam hoje.
- **Estrutura mínima:** 1 cliente de cobrança por **empresa** (não por usuário), 1 assinatura ativa por cliente, webhooks de assinatura e pagamento.
- **Webhooks idempotentes:** o gateway reenvia eventos. Grave o ID do evento e ignore repetidos, senão cobra ou ativa duas vezes.
- **Nota fiscal de serviço (NFS-e):** SaaS é prestação de serviço; a emissão e os impostos (ISS municipal, regime como Simples Nacional, transição da reforma tributária) dependem do município e da empresa. Defina com o contador antes de cobrar o primeiro cliente; muitos gateways emitem a NFS-e automaticamente.
- **LGPD:** contrato/termos com papel de operador de dados, política de privacidade, registro do que é enviado ao provedor de IA, e caminho para o cliente pedir exclusão.
- Inadimplência: aviso antes de vencer, nova tentativa automática, e só depois restrição de acesso. Nunca corte sem aviso.

## 5. Custo de IA por cliente (onde a margem some)

- **Registre cada chamada à IA** com: cliente, recurso usado, modelo, tokens de entrada e saída, custo calculado. Um ponto central (gateway próprio ou serviço de proxy) facilita isso, além de retry e troca de modelo.
- **Custo por chamada** = tokens de entrada × preço de entrada + tokens de saída × preço de saída (preços atuais do modelo).
- **Limite de gasto por cliente/mês** (hard cap). Sem ele, um cliente abusivo consome a margem de muitos.
- **Alavancas de margem**, nesta ordem: modelo menor onde a qualidade basta; cache de prompt do provedor (a leitura de trechos em cache costuma custar bem menos — veja a tabela atual); cache de respostas idênticas; processamento em lote (batch) para tarefas que podem esperar.
- **Acompanhe toda semana:** custo de IA ÷ receita mensal, custo médio por cliente e por plano, clientes fora da curva.

## 6. Trial e limites de plano

| Tipo | Quando usar |
|---|---|
| Trial por tempo (7–14 dias) | O cliente vê valor rápido |
| Trial por créditos | Produto por uso; limita o seu custo |
| Plano grátis permanente | Só com muito volume e custo baixo por usuário |

- Pedir cartão no trial tende a converter mais e atrair menos curiosos, mas reduz cadastros; teste no seu público.
- Avise o fim do trial com antecedência (ex.: 3 dias e 1 dia antes) e rebaixe de plano em vez de bloquear de surpresa.
- **Verifique o limite antes de toda operação cara** e, ao atingir, mostre o uso, o limite e o caminho de upgrade. Nunca degrade em silêncio.
- Avise aos 80% do limite.

## 7. Métricas mínimas e retenção

- **Uma métrica principal** que represente valor entregue (ex.: documentos processados aprovados por semana), não cadastros ou acessos.
- **Eventos mínimos:** cadastro, primeiro valor obtido, ação principal, upgrade/downgrade, cancelamento (com motivo).
- **Retenção primeiro:** antes de gastar com aquisição, veja se os clientes de cada mês continuam usando depois de 30 e 90 dias.
- **Sinais de risco de cancelamento:** queda forte de uso semana a semana, cliente pago sem acesso há 2+ semanas, falhas repetidas no recurso principal, downgrade. Para cada um, uma ação: contato pessoal, ajuda no recurso principal, correção prioritária, pesquisa do motivo.
- **Contas de saúde:** margem bruta, receita recorrente mensal (MRR), cancelamento mensal, custo de aquisição (CAC) por canal, payback do CAC. Defina metas a partir dos seus primeiros meses, não de benchmark genérico.

## Stack sugerida para começar

Escolha o que você já domina; troque só com motivo.

| Camada | Opção comum |
|---|---|
| Autenticação | Supabase Auth, Auth.js ou Clerk |
| Banco | PostgreSQL (Supabase, Neon ou servidor próprio) |
| Backend | Next.js ou FastAPI |
| Filas/tarefas | Fila simples (cron, BullMQ, Inngest) |
| Cobrança | Gateway com Pix/boleto + NFS-e |
| Erros e logs | Sentry + log das chamadas de IA |

## Armadilhas

- Preço copiado do concorrente sem saber o valor entregue.
- Cobrar por uso sem medição confiável.
- Sem limite de gasto de IA por cliente.
- Webhook processado duas vezes.
- Aplicação conectando ao banco como dona das tabelas (RLS ignorado).
- Começar a cobrar sem definir a nota fiscal e os impostos.
- Receita crescendo com o custo de IA crescendo mais rápido.

## Pronto quando

- [ ] Cliente ideal, valor entregue e métrica principal definidos.
- [ ] Planos e preços justificados pelo valor e pela margem (≥ ~3× o custo direto).
- [ ] RLS ativo com `FORCE` e usuário de aplicação sem privilégio de dono.
- [ ] Gateway com Pix/boleto, webhooks idempotentes e NFS-e definida com o contador.
- [ ] Custo de IA registrado por cliente, com limite mensal.
- [ ] Trial, avisos de limite e fluxo de inadimplência definidos.
- [ ] Painel semanal com margem, MRR, cancelamento e custo de IA ÷ receita.
