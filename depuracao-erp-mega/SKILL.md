---
name: depuracao-erp-mega
description: Método para investigar erro difícil no ERP Mega e em Oracle/PL-SQL até a causa raiz — reproduzir, isolar, testar hipóteses, rastrear packages e provar a correção. Use em erro intermitente, que só acontece num cliente, que voltou depois de atualização, ou quando dá vontade de "chutar" uma solução.
---

# Depuração no ERP Mega — causa raiz ou nada

Correção sem reprodução é palpite; correção sem prova é aposta. Este método vale para erro do Mega (tela, processo, nota, integração), package Oracle do cliente e os próprios scripts e agentes da equipe.

## Regras

- **Banco do cliente:** só consultas de leitura. Qualquer UPDATE/DELETE/DDL só com o OK do responsável, SELECT de conferência antes e COMMIT manual. Testar em homologação sempre que existir.
- **Uma mudança por vez.** Se mudou duas coisas e funcionou, você não sabe qual resolveu.
- **Anote tudo** (no ticket, como nota interna): o que testou, resultado, hipótese descartada. Vira base para o próximo caso e para o aprendizado do agente de triagem.

## Fase 1 — Entender e reproduzir

1. **Mensagem exata:** texto completo, código (ORA-xxxxx, rejeição Sefaz, erro do Mega), print e horário. Pedir o print do erro inteiro, não recortado.
2. **Contexto:** cliente, empresa/filial, usuário, rotina e caminho de menu, documento/registro afetado, versão e build do Mega, desde quando.
3. **O que mudou?** Atualização de build, novo parâmetro, nova filial, cadastro alterado, certificado, servidor, regra fiscal nova. "Funcionava ontem" quase sempre tem uma mudança por trás.
4. **Reproduzir:** mesmo usuário, mesmos dados, mesma rotina, de preferência em homologação. Critério de saída: você consegue fazer o erro acontecer quando quiser.
5. Antes de seguir: **procurar o mesmo erro** nos casos já resolvidos do Movidesk (com a ISSUE), na base de conhecimento da InformAction e na Base da Senior (só artigos do ERP MEGA).

Erro que não reproduz: registre as condições de cada ocorrência (horário, usuário, volume, job rodando) até achar o padrão. Intermitente costuma ser concorrência (dois processos no mesmo registro), job agendado, timeout ou dado específico.

## Fase 2 — Isolar "pela metade"

Divida o espaço do problema ao meio e teste a metade, até sobrar o culpado:

| Dimensão | Como dividir |
|---|---|
| Dados | Acontece com todos os documentos ou só com alguns? Qual a diferença entre um que dá erro e um que não dá? |
| Filial / empresa | Outra filial do mesmo cliente tem o erro? Compare os parâmetros das duas. |
| Usuário | Outro usuário com outro perfil consegue? (permissão, preferência do usuário) |
| Período | Documentos até a data X funcionam? Desde quando falha? Cruze com a data de atualização. |
| Cliente | Outro cliente na mesma build tem o erro? Se não, é dado/parâmetro do cliente; se sim, provável defeito da versão (ISSUE). |
| Etapa do processo | Em processo longo (cálculo, integração, geração de arquivo), em qual etapa quebra? |

Comparar "o que funciona" com "o que não funciona" é a ferramenta mais forte: a causa está na diferença.

## Fase 3 — Hipóteses testáveis

Antes de mexer, escreva 2 ou 3 hipóteses em ordem de probabilidade, cada uma com um teste concreto:

```
H1: falta o parâmetro X na filial 2 — teste: comparar a tela de parâmetros da filial 1 e 2
H2: o produto está sem NCM — teste: SELECT no cadastro do produto do item que falha
H3: defeito da build 2026.10 — teste: procurar ISSUE e o mesmo erro em outro cliente na build
```

"Deve ser o banco" não é hipótese. "Se o erro some com outro produto no mesmo documento, é cadastro do produto" é. Teste da mais barata (olhar tela, SELECT) para a mais cara (trace, reprocessar).

## Fase 4 — Rastrear no Oracle

```sql
-- Onde a package quebrou (linha exata), dentro de um bloco de teste
BEGIN
  pck_exemplo.processa(p_id => 123);
EXCEPTION WHEN OTHERS THEN
  DBMS_OUTPUT.PUT_LINE(SQLERRM);
  DBMS_OUTPUT.PUT_LINE(DBMS_UTILITY.FORMAT_ERROR_BACKTRACE);  -- package e linha de origem
  ROLLBACK;
END;
/

-- Código da linha apontada
SELECT line, text FROM all_source
WHERE owner = 'DONO' AND name = 'PCK_EXEMPLO' AND type = 'PACKAGE BODY'
  AND line BETWEEN 1180 AND 1200 ORDER BY line;

-- Objetos inválidos (comum depois de atualização)
SELECT owner, object_name, object_type, last_ddl_time
FROM all_objects WHERE status = 'INVALID' AND owner = 'DONO';

-- O que mudou recentemente
SELECT object_name, object_type, last_ddl_time FROM all_objects
WHERE owner = 'DONO' AND last_ddl_time > SYSDATE - 7 ORDER BY last_ddl_time DESC;

-- Travas: quem está segurando o registro
SELECT s.sid, s.serial#, s.username, s.program, s.event, s.seconds_in_wait
FROM v$session s WHERE s.blocking_session IS NOT NULL;   -- requer permissão nas V$
```

- Erros comuns e o que significam: **ORA-01403** (SELECT INTO sem linha: dado faltando), **ORA-01422** (SELECT INTO com mais de uma linha: dado duplicado), **ORA-00001** (chave duplicada), **ORA-01400** (NULL em coluna obrigatória), **ORA-06502** (valor maior que a variável ou conversão), **ORA-04068/04061** (package recompilada durante a sessão: reconectar), **ORA-00054/00060** (trava/deadlock), **ORA-20xxx** (mensagem de negócio do próprio sistema: leia o texto).
- Depois de achar a linha, **descubra qual dado** levou até ali (o registro que não existe, que está duplicado, que veio NULL). Esse dado é a pista da causa.

## Fase 5 — Corrigir e provar

1. **Causa raiz, não sintoma.** Pergunte "por quê?" até chegar no que, corrigido, impede o erro de voltar:
   - Sintoma: a nota não transmite. → Por quê? CST inválido. → Por quê? O produto foi cadastrado sem a regra fiscal. → Por quê? A importação de produtos não preenche esse campo. **Causa raiz:** a importação.
2. **Menor correção possível:** parâmetro, cadastro, script pontual ou ISSUE para a Senior quando é defeito do produto (com o passo a passo de reprodução, prints e o backtrace).
3. **Prova:** o mesmo caso que falhava agora funciona, e um caso que já funcionava continua funcionando. Sem isso, não está resolvido.
4. **Feche o ciclo:** registre no ticket causa, correção e ISSUE. Se o cenário vai se repetir, sugira um artigo na base da InformAction.

## Armadilhas

- Corrigir o dado do documento e não a origem: o erro volta no próximo.
- Recompilar ou reprocessar "para ver se resolve" sem entender: pode mascarar a causa e apagar a pista.
- Confiar no relato sem ver o print ou a tela: o cliente descreve o que acha que aconteceu.
- Investigar em produção o que dá para reproduzir em homologação.
- Encerrar o ticket com "não ocorreu mais" sem saber o porquê.

## Pronto quando

- [ ] O erro foi reproduzido (ou o padrão das ocorrências foi registrado).
- [ ] A causa raiz está escrita no ticket, com a evidência (consulta, print, backtrace).
- [ ] A correção foi provada no caso que falhava e não quebrou outro.
- [ ] ISSUE aberta ou citada quando é defeito do produto; artigo sugerido se o caso vai se repetir.
