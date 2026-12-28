---
name: sql-oracle-e-postgres
description: SQL avançado em Oracle e PostgreSQL — equivalências Oracle↔Postgres (funções, tipos, PL/SQL↔PL/pgSQL), consultas analíticas, planos de execução, índices, modelagem de tabelas e migrações sem travar. Use para escrever, traduzir, corrigir ou otimizar SQL nos dois bancos.
---

# SQL em Oracle e PostgreSQL

Para quem já trabalha com Oracle e PL/SQL e quer usar o PostgreSQL nos próprios sistemas, ou precisa traduzir SQL de um banco para o outro.

## Como trabalhar

1. Pergunte (ou descubra) **qual banco e qual versão**: Oracle 11g/12c/19c/23ai, PostgreSQL 13–18. Vários recursos dependem dela.
2. Entregue o SQL pronto, comentado em português, e diga o que muda se for rodar no outro banco.
3. Para lentidão: **plano de execução real antes de mexer**. Nada de índice no chute.
4. **Banco de cliente (Oracle do ERP):** só consultas de leitura. UPDATE/DELETE/DDL apenas com o OK explícito do usuário, com o filtro conferido por um SELECT antes e com COMMIT manual. Nunca em massa sem backup.

---

## 1. Oracle → PostgreSQL: o que muda

### Diferenças que causam erro sem aviso

| Assunto | Oracle | PostgreSQL |
|---|---|---|
| Texto vazio | `''` é NULL | `''` é um texto vazio, **não é NULL** |
| Concatenar com NULL | `'a' \|\| NULL` = `'a'` | `'a' \|\| NULL` = NULL → use `concat('a', x)` |
| Divisão de inteiros | `5/2` = 2,5 | `5/2` = 2 → use `5/2.0` ou `5::numeric/2` |
| Tipo DATE | data **com hora** | só data → o equivalente é `timestamp` |
| Data − data | número de dias (com fração) | `date - date` = inteiro; `timestamp - timestamp` = `interval` |
| Nomes sem aspas | viram MAIÚSCULAS | viram minúsculas (`"Cliente"` com aspas é outro nome) |
| DDL | faz COMMIT automático | é transacional: `CREATE/ALTER` voltam com ROLLBACK |
| Erro na transação | só o comando falha | a transação inteira fica abortada até o ROLLBACK (ou use SAVEPOINT) |

### Funções e sintaxe

| Oracle | PostgreSQL |
|---|---|
| `NVL(a, b)` | `COALESCE(a, b)` (também existe no Oracle) |
| `NVL2(a, b, c)` / `DECODE(x, 1, 'A', 'B')` | `CASE WHEN ... THEN ... ELSE ... END` |
| `SYSDATE` / `SYSTIMESTAMP` | `now()` (fixo no início da transação), `clock_timestamp()` (hora real), `current_date` |
| `TRUNC(data)` | `data::date` ou `date_trunc('day', data)` |
| `TRUNC(data, 'MM')` | `date_trunc('month', data)` |
| `ADD_MONTHS(d, 3)` | `d + interval '3 months'` |
| `MONTHS_BETWEEN(a, b)` | `extract(year from age(a, b)) * 12 + extract(month from age(a, b))` |
| `TO_CHAR`, `TO_DATE`, `TO_NUMBER` | existem iguais (máscaras quase iguais: `'DD/MM/YYYY HH24:MI'`) |
| `INSTR(txt, 'x')` | `strpos(txt, 'x')` |
| `SUBSTR`, `LENGTH`, `UPPER`, `TRIM`, `LPAD` | iguais |
| `LISTAGG(x, ',') WITHIN GROUP (ORDER BY x)` | `string_agg(x, ',' ORDER BY x)` |
| `SELECT ... FROM DUAL` | `SELECT ...` (sem FROM) |
| `WHERE ROWNUM <= 10` | `LIMIT 10` ou `FETCH FIRST 10 ROWS ONLY` (Oracle 12c+ também aceita) |
| `seq.NEXTVAL` | `nextval('seq')`; melhor: `GENERATED ALWAYS AS IDENTITY` nos dois |
| `a.id = b.id(+)` | `LEFT JOIN b ON b.id = a.id` |
| `CONNECT BY PRIOR` | `WITH RECURSIVE` (Oracle 11gR2+ também aceita) |
| `MINUS` | `EXCEPT` |
| `MERGE` | `MERGE` (PG 15+) ou `INSERT ... ON CONFLICT` |
| `ROWID` | `ctid` (muda após UPDATE/VACUUM; não guarde) |
| `KEEP (DENSE_RANK FIRST ORDER BY ...)` | `DISTINCT ON` ou `ROW_NUMBER()` |
| Bind `:1`, `:nome` | `$1`, `$2` |
| Sinônimo | não existe; use `search_path` ou view |
| Hints `/*+ INDEX(...) */` | não existem nativamente (extensão `pg_hint_plan`) |

### Tipos

| Oracle | PostgreSQL |
|---|---|
| `VARCHAR2(n)` | `varchar(n)` ou `text` (mesmo desempenho) |
| `NUMBER(p,s)` | `numeric(p,s)` |
| `NUMBER(10)` como chave | `integer` / `bigint` |
| `DATE` | `timestamp` (ou `timestamptz`) |
| `TIMESTAMP WITH TIME ZONE` | `timestamptz` |
| `CLOB` / `BLOB` / `RAW` | `text` / `bytea` / `bytea` |
| `CHAR(1)` 'S'/'N' ou `NUMBER(1)` | `boolean` (Oracle 23ai também tem) |

### PL/SQL → PL/pgSQL

| PL/SQL | PL/pgSQL |
|---|---|
| Package (spec + body) | não existe: um **schema** com funções; variáveis de package → tabela ou `current_setting` |
| `PROCEDURE` | `PROCEDURE` (PG 11+, chamada com `CALL`) ou `FUNCTION ... RETURNS void` |
| `%TYPE`, `%ROWTYPE`, `FOR r IN (SELECT ...) LOOP` | iguais (`FOR r IN SELECT ... LOOP`) |
| `DBMS_OUTPUT.PUT_LINE(x)` | `RAISE NOTICE '%', x;` |
| `RAISE_APPLICATION_ERROR(-20001, 'msg')` | `RAISE EXCEPTION 'msg' USING ERRCODE = 'P0001';` |
| `WHEN NO_DATA_FOUND` | `SELECT ... INTO STRICT` + `WHEN NO_DATA_FOUND`; sem STRICT a variável fica NULL |
| `SQLERRM`, `SQLCODE` | `SQLERRM`, `SQLSTATE` |
| `BULK COLLECT` / `FORALL` | normalmente desnecessário: faça em um único `INSERT ... SELECT` / `UPDATE ... FROM` |
| `PRAGMA AUTONOMOUS_TRANSACTION` | não existe (contorno: extensão `dblink`); log de erro vai para a aplicação |
| Trigger com `:NEW.campo` | função `RETURNS trigger` com `NEW.campo` + `CREATE TRIGGER ... EXECUTE FUNCTION f()` |
| `EXECUTE IMMEDIATE` | `EXECUTE format('... %I ... %L', nome, valor)` (`%I` nome, `%L` valor, contra injeção) |
| COMMIT dentro da rotina | só em `PROCEDURE` chamada fora de transação; em `FUNCTION` não |

---

## 2. Consultas analíticas (valem nos dois)

```sql
-- Top 3 pedidos por cliente
SELECT * FROM (
  SELECT p.*, ROW_NUMBER() OVER (PARTITION BY cliente_id ORDER BY valor DESC, id) AS rn
  FROM pedidos p
) t WHERE rn <= 3;

-- Diferença para o pedido anterior e saldo acumulado
SELECT cliente_id, data, valor,
       valor - LAG(valor) OVER (PARTITION BY cliente_id ORDER BY data) AS dif_anterior,
       SUM(valor) OVER (PARTITION BY cliente_id ORDER BY data
                        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS acumulado
FROM pedidos;

-- Média móvel de 7 dias
SELECT dia, total,
       AVG(total) OVER (ORDER BY dia ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS media_7d
FROM vendas_dia;

-- Subtotais por filial e geral numa consulta (ROLLUP nos dois bancos)
SELECT filial, produto, SUM(valor) AS total
FROM vendas GROUP BY ROLLUP (filial, produto);

-- Árvore (plano de contas, estrutura de produto)
WITH RECURSIVE arvore (id, pai_id, nome, nivel) AS (
  SELECT id, pai_id, nome, 1 FROM contas WHERE pai_id IS NULL
  UNION ALL
  SELECT c.id, c.pai_id, c.nome, a.nivel + 1
  FROM contas c JOIN arvore a ON c.pai_id = a.id
)
SELECT * FROM arvore;   -- no Oracle, sem a palavra RECURSIVE
```

### Só no PostgreSQL

```sql
-- Último registro por grupo
SELECT DISTINCT ON (ticket_id) ticket_id, id, texto, criado_em
FROM mensagens ORDER BY ticket_id, criado_em DESC;     -- índice: (ticket_id, criado_em DESC)

-- Contagem condicional
SELECT date_trunc('day', criado_em) AS dia,
       COUNT(*) AS total,
       COUNT(*) FILTER (WHERE status = 'pago') AS pagos
FROM pedidos GROUP BY 1;

-- "Para cada cliente, os 5 últimos pedidos" (Oracle 12c+: CROSS APPLY / LATERAL)
SELECT c.id, o.*
FROM clientes c
CROSS JOIN LATERAL (
  SELECT id, valor, criado_em FROM pedidos
  WHERE cliente_id = c.id ORDER BY criado_em DESC LIMIT 5
) o;

-- Insere ou atualiza (idempotente)
INSERT INTO eventos (chave, dados) VALUES ($1, $2::jsonb)
ON CONFLICT (chave) DO UPDATE SET dados = EXCLUDED.dados
RETURNING id;

-- Dias sem movimento aparecendo com zero
SELECT d::date AS dia, COALESCE(SUM(p.valor), 0) AS total
FROM generate_series(date '2026-12-01', date '2026-12-31', interval '1 day') d
LEFT JOIN pagamentos p ON p.pago_em >= d AND p.pago_em < d + interval '1 day'
GROUP BY d ORDER BY d;

-- Usuários ativos por dia, últimos 7 dias e últimos 30 dias
WITH ativos AS (
  SELECT DISTINCT ocorrido_em::date AS dia, usuario_id FROM eventos
),
dias AS (
  SELECT generate_series(MIN(dia), MAX(dia), interval '1 day')::date AS dia FROM ativos
)
SELECT d.dia,
       COUNT(DISTINCT a.usuario_id) FILTER (WHERE a.dia = d.dia)     AS dau,
       COUNT(DISTINCT a.usuario_id) FILTER (WHERE a.dia > d.dia - 7) AS wau,
       COUNT(DISTINCT a.usuario_id)                                  AS mau
FROM dias d JOIN ativos a ON a.dia BETWEEN d.dia - 29 AND d.dia
GROUP BY d.dia ORDER BY d.dia;

-- JSONB
SELECT dados->>'tipo' AS tipo, (dados->'valor')::numeric AS valor
FROM eventos WHERE dados @> '{"tipo": "pagamento"}';   -- índice GIN em dados

-- Busca de texto em português
SELECT id, nome FROM produtos
WHERE to_tsvector('portuguese', nome || ' ' || coalesce(descricao, ''))
      @@ websearch_to_tsquery('portuguese', 'nota fiscal');
```

---

## 3. Desempenho

### Plano de execução

| | Oracle | PostgreSQL |
|---|---|---|
| Plano estimado | `EXPLAIN PLAN FOR ...;` + `SELECT * FROM TABLE(DBMS_XPLAN.DISPLAY);` | `EXPLAIN ...` |
| Plano real | `/*+ GATHER_PLAN_STATISTICS */` + `DBMS_XPLAN.DISPLAY_CURSOR(NULL, NULL, 'ALLSTATS LAST')` | `EXPLAIN (ANALYZE, BUFFERS) ...` (**executa** o comando: em UPDATE/DELETE, rode dentro de `BEGIN; ... ROLLBACK;`) |
| Estatísticas | `DBMS_STATS.GATHER_TABLE_STATS('DONO', 'TABELA')` | `ANALYZE tabela;` |

O que olhar: leitura completa (`TABLE ACCESS FULL` / `Seq Scan`) em tabela grande com filtro seletivo; linhas estimadas muito diferentes das reais (estatística ruim); loop aninhado sobre muitas linhas; ordenação em disco.

### Regras que valem nos dois

- **Não aplique função na coluna do filtro:** `WHERE TRUNC(data) = :d` ignora o índice → `WHERE data >= :d AND data < :d + 1` (Postgres: `+ interval '1 day'`).
- `NOT IN (subconsulta)` com algum NULL não retorna nada → use `NOT EXISTS`.
- `UNION` elimina duplicados (ordena); use `UNION ALL` quando não precisa.
- Paginação grande: em vez de `OFFSET 100000`, continue "depois do último": `WHERE (criado_em, id) < (:ult_data, :ult_id) ORDER BY criado_em DESC, id DESC`.
- Listas enormes no `IN (...)`: Oracle limita a 1.000 itens; no Postgres use `= ANY($1::bigint[])`.
- Índice composto `(a, b, c)` serve para filtros em `a`, `a,b` e `a,b,c`; não para `b` sozinho.
- Chave estrangeira **sem índice** na tabela filha: delete no pai lê a filha inteira (e no Oracle trava a filha). Indexe.

### Índices do PostgreSQL

| Tipo | Quando |
|---|---|
| B-tree (padrão) | igualdade, faixa, ORDER BY |
| Parcial `... WHERE ativo` | consultas só sobre parte da tabela (no Oracle: índice de função com CASE que devolve NULL) |
| De expressão `(lower(email))` | quando o filtro usa a função |
| `INCLUDE (col)` | leitura só do índice |
| GIN | JSONB, arrays, busca de texto, `pg_trgm` para `LIKE '%texto%'` |
| BRIN | tabela enorme só de inserção, filtrada por data |

---

## 4. Modelando tabelas (PostgreSQL)

```sql
CREATE TABLE pedidos (
  id          bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,  -- ou uuid: uuidv7() no PG 18, gen_random_uuid() antes
  empresa_id  bigint NOT NULL REFERENCES empresas(id),
  cliente_id  bigint NOT NULL REFERENCES clientes(id) ON DELETE RESTRICT,
  valor       numeric(12,2) NOT NULL CHECK (valor >= 0),          -- dinheiro: numeric, nunca float
  status      text NOT NULL DEFAULT 'aberto'
              CHECK (status IN ('aberto', 'pago', 'cancelado')),
  criado_em   timestamptz NOT NULL DEFAULT now(),                 -- sempre com fuso
  excluido_em timestamptz                                         -- exclusão lógica: NULL = ativo
);
CREATE INDEX ON pedidos (cliente_id);                                -- FK sempre indexada
CREATE INDEX ON pedidos (empresa_id, criado_em DESC) WHERE excluido_em IS NULL;
```

- Comece normalizado (3ª forma normal). Duplicar dado (ex.: nome do cliente no pedido) só com motivo medido.
- Regras de negócio simples ficam no banco (NOT NULL, CHECK, FK), não só na aplicação.
- Dinheiro: `numeric(12,2)` em reais **ou** `bigint` em centavos; escolha um.
- Use id interno sequencial nas FKs; se o id aparece em URL pública, use uuid para não ser "adivinhável".

### Vários clientes no mesmo banco (RLS)

```sql
ALTER TABLE pedidos ENABLE ROW LEVEL SECURITY;
ALTER TABLE pedidos FORCE ROW LEVEL SECURITY;   -- vale também para o dono da tabela
CREATE POLICY por_empresa ON pedidos
  USING (empresa_id = current_setting('app.empresa_id')::bigint)
  WITH CHECK (empresa_id = current_setting('app.empresa_id')::bigint);
-- A aplicação, em cada requisição: SET LOCAL app.empresa_id = '42';
```

Superusuário e papéis com `BYPASSRLS` ignoram a RLS: a aplicação conecta com um usuário comum. Teste trocando o `app.empresa_id` e conferindo que os dados do outro cliente não aparecem.

### Migrações sem travar a tabela

- Sempre comece com `SET lock_timeout = '3s';`: se não conseguir a trava, falha em vez de enfileirar todo mundo atrás.
- **Coluna nova com valor padrão constante** (`ADD COLUMN x text NOT NULL DEFAULT 'a'`): é instantâneo desde o PG 11.
- **Tornar NOT NULL uma coluna que já existe** sem travar escrita:
  ```sql
  ALTER TABLE pedidos ADD CONSTRAINT pedidos_x_nn CHECK (x IS NOT NULL) NOT VALID;
  -- preencher os NULL em lotes (UPDATE ... WHERE id IN (SELECT id ... LIMIT 5000)), repetindo até acabar
  ALTER TABLE pedidos VALIDATE CONSTRAINT pedidos_x_nn;   -- lê a tabela sem bloquear escrita
  ALTER TABLE pedidos ALTER COLUMN x SET NOT NULL;        -- PG 12+: usa a CHECK validada, sem nova leitura
  ALTER TABLE pedidos DROP CONSTRAINT pedidos_x_nn;
  ```
- **Índice em tabela em uso:** `CREATE INDEX CONCURRENTLY` (fora de transação). Se falhar, fica INVALID: `DROP INDEX CONCURRENTLY` e recrie.
- **Renomear ou trocar coluna:** crie a nova → aplicação grava nas duas → copie em lotes → aplicação lê da nova → remova a antiga numa versão seguinte.
- Toda migração tem o caminho de volta escrito e testado.

---

## Armadilhas mais comuns na troca de banco

- Consulta que funcionava no Oracle "perde" linhas no Postgres porque `campo = ''` não é mais `campo IS NULL`.
- Cálculo de percentual zerado por divisão de inteiros.
- `DATE` do Oracle migrado como `date` no Postgres: a hora some.
- Nomes de tabela criados com aspas e maiúsculas (`"PEDIDOS"`) obrigam aspas para sempre.
- Esperar COMMIT automático depois de DDL: no Postgres, sem COMMIT o `CREATE TABLE` some no ROLLBACK.
- `SELECT *` em código de produção: quebra quando a tabela ganha colunas.

## Pronto quando

- [ ] O SQL roda na versão do banco do usuário (indicada no topo da resposta).
- [ ] Diferenças Oracle ↔ Postgres que afetam o resultado foram apontadas.
- [ ] Em otimização: plano antes e depois, com o índice justificado pela consulta que o usa.
- [ ] Em banco de cliente: só leitura, ou alteração com OK explícito, SELECT de conferência e COMMIT manual.
- [ ] Em modelagem: tipos, FKs indexadas, CHECKs e migração sem travar.
