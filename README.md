# Skills

Skills do Claude criadas por Vitor Alves.

| Skill | Descrição |
|---|---|
| [vista-em-corte](vista-em-corte/) | Gera no Canva uma imagem realista em corte (cutaway) de um objeto e escreve a descrição técnica dos componentes internos. |
| [escotismo-novo-programa](escotismo-novo-programa/) | Base de consulta do Novo Programa Educativo dos Escoteiros do Brasil (manuais do escotista, guias do jovem e guias de especialidades). |
| [documentacao-tecnica](documentacao-tecnica/) | Padrão de documentação técnica em 4 modelos (Release Notes, Troubleshooting, API e Manual do Usuário), com templates HTML e geração de PDF. |
| [prompt-engineering-enxuto](prompt-engineering-enxuto/) | Escrever ou melhorar prompts e skills para uso no chat do Claude: estrutura em blocos, exemplos bons e ruins, modelo de resposta e divisão em etapas. |
| [agentic-app-patterns-enxuto](agentic-app-patterns-enxuto/) | Projetar agentes que rodam no chat do Claude como skills: instruções, ferramentas, ciclo, limites e critério de parada. |
| [agente-fechamento-do-dia](agente-fechamento-do-dia/) | Agente que confere os tickets do Movidesk contra o aponta, completa o que faltou, lança as horas no PSOffice e entrega o resumo do dia. |
| [agente-triagem-tickets](agente-triagem-tickets/) | Agente de triagem de tickets do Movidesk: classifica, pesquisa a Base da Senior, sugere a resposta, atribui o analista pela tabela de encaminhamento e avisa o cliente. |
| [ai-saas-blueprint-enxuto](ai-saas-blueprint-enxuto/) | Planejar um SaaS com IA vendido no Brasil: modelo de cobrança, preço por valor, isolamento entre clientes (RLS), Pix/boleto e NFS-e, custo de IA por cliente, trials, limites e métricas. |
| [customer-support-automation-enxuto](customer-support-automation-enxuto/) | Atendimento com IA para suporte B2B (Movidesk etc.): níveis de confiança (resolver, sugerir, encaminhar), base de conhecimento com dono e revisão, passagem com contexto, SLA por contrato e métricas. |
| [sql-oracle-e-postgres](sql-oracle-e-postgres/) | SQL avançado em Oracle e PostgreSQL: equivalências Oracle↔Postgres (funções, tipos, PL/SQL↔PL/pgSQL), consultas analíticas, planos de execução, índices, modelagem e migrações sem travar. |
| [depuracao-erp-mega](depuracao-erp-mega/) | Método para investigar erro difícil no ERP Mega e em Oracle/PL-SQL até a causa raiz: reproduzir, isolar, testar hipóteses, rastrear packages e provar a correção. |
| [agente-ia-em-producao](agente-ia-em-producao/) | Manter um agente de IA em produção confiável, medido, barato e de pé: citar ou se abster, casos de referência, custo de tokens e resiliência a falhas de API. |
| [criar-servidor-mcp](criar-servidor-mcp/) | Criar servidores MCP em Python (SDK 2.x) para dar ao Claude acesso a sistemas da equipe, com Oracle dos clientes só para leitura, testes no MCP Inspector e conexão ao Claude Desktop/Code. |
| [documentacao-informaction](documentacao-informaction/) | Documentação no padrão da equipe com os 4 modelos (Notas de Lançamento, Base de Conhecimento, API e Manual do Usuário), com modelos HTML e script que gera o PDF A4. |
| [n8n-primeiros-passos](n8n-primeiros-passos/) | Começar com o n8n do zero: onde instalar, conceitos, primeiros fluxos com o Movidesk, credenciais, fluxo de erro e cuidados de produção. |

## Como instalar

Cada pasta tem o `SKILL.md` e um pacote `.skill` (zip da pasta da skill). Para usar no Claude, baixe o arquivo `.skill` e envie em **Configurações → Capacidades → Skills** (ou copie a pasta para `~/.claude/skills/` no Claude Code).

## Créditos

Os textos em `escotismo-novo-programa/referencias/` são da literatura oficial da União dos Escoteiros do Brasil (UEB) e pertencem aos seus autores.
