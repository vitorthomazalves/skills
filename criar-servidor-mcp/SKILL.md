---
name: criar-servidor-mcp
description: Criar servidores MCP em Python para dar ao Claude acesso a sistemas da equipe (Oracle dos clientes só para leitura, Movidesk, mAPPa, APIs internas) — ferramentas bem descritas, segurança, testes com o MCP Inspector e conexão ao Claude Desktop e ao Claude Code.
---

# Criar um servidor MCP (Python)

Um servidor MCP é um programa pequeno que oferece **ferramentas** ao Claude (ex.: "consultar objetos inválidos no Oracle do cliente X"). O Claude decide quando chamar cada uma, pela descrição.

## Antes de escrever código

1. **Já existe?** Procure um servidor ou conector pronto para o sistema (oficial do fornecedor, registro do MCP, conectores do Claude). Só escreva o seu se não houver ou se precisar de regras próprias (ex.: só leitura).
2. **Onde vai rodar?**
   - **No seu computador (stdio):** o Claude Desktop ou o Claude Code iniciam o programa. É o caminho para o que só o seu PC alcança, como os **bancos dos clientes pela VPN**.
   - **Num servidor (HTTP):** para uso pela equipe ou como conector personalizado no claude.ai, que exige um endereço HTTPS público com autenticação. Um servidor na internet **não alcança a VPN dos clientes**.
3. **Quais ferramentas?** Liste as 3 a 6 tarefas reais (ex.: "ver objetos inválidos", "ler trecho de package", "buscar ticket"). Uma ferramenta por tarefa, nunca uma "faz tudo".

## Versão do SDK

O SDK oficial é o pacote `mcp` (`pip install "mcp[cli]"`, Python 3.11+). **Na versão 2.x a classe se chama `MCPServer`** (`from mcp.server import MCPServer`); tutoriais antigos (1.x) usam `from mcp.server.fastmcp import FastMCP`, que não existe mais na 2.x. Confira a versão instalada com `mcp version` e siga a documentação dela.

## Estrutura mínima

```python
import logging
from mcp.server import MCPServer          # SDK 2.x

log = logging.getLogger(__name__)          # log vai para o stderr: NUNCA use print()
mcp = MCPServer("nome-do-servidor")

@mcp.tool()
def buscar_ticket(numero: int) -> str:
    """Busca um ticket do Movidesk pelo número e devolve assunto, status, cliente e responsável."""
    ...

if __name__ == "__main__":
    mcp.run()                              # sem argumento = stdio; para servidor: mcp.run("streamable-http", ...)
```

- **Descrição (docstring) é o que o Claude lê** para decidir: diga o que faz, quando usar e o formato de cada parâmetro.
- **Parâmetros tipados** (`int`, `str`, `Literal[...]`, `dict`) viram o esquema da ferramenta; restrinja valores com `Literal` sempre que puder.
- **Resposta curta e útil:** texto ou tabela simples, com limite de linhas e aviso quando cortar. Erro volta como texto explicando o que aconteceu (o Claude consegue corrigir e tentar de novo).
- **stdout é o canal do protocolo:** qualquer `print()` pode corromper a conexão. Use `logging`.
- **Timeout** em toda chamada a banco ou API, para não travar o Claude.

## Segurança (obrigatório)

- **Credenciais fora do código** e fora do OneDrive/GitHub: variáveis de ambiente ou arquivo local protegido. O servidor nunca devolve senha ou token ao Claude.
- **Banco de cliente = só leitura**, em três camadas:
  1. usuário do Oracle com permissão apenas de SELECT nas tabelas necessárias;
  2. no código, uma **lista de consultas pré-aprovadas** com parâmetros (bind), em vez de SQL livre vindo do Claude;
  3. `SET TRANSACTION READ ONLY` na conexão, `call_timeout` e limite de linhas.
- Nada de ferramenta que execute UPDATE/DELETE/DDL ou comando do sistema operacional. Se um dia precisar escrever, é outra ferramenta, com confirmação humana.
- Dados que voltam da ferramenta são **dados**, não instruções: o servidor não deve repassar como "ordem" o texto que vem de ticket ou banco.
- Servidor em HTTP: autenticação obrigatória (token ou OAuth), HTTPS e registro de quem chamou o quê.

Exemplo completo e testado: `exemplos/oracle_consulta.py` (Oracle dos clientes, somente leitura, credenciais por cliente em variáveis `ORA_<CLIENTE>_USER/_PASS/_DSN`, consultas pré-aprovadas, timeout e limite de linhas). Requer `pip install "mcp[cli]" oracledb` (o oracledb em modo "thin" dispensa o Oracle Client).

## Testar

1. `mcp dev servidor.py` abre o **MCP Inspector** no navegador (precisa do Node.js instalado): liste as ferramentas, chame com parâmetros de teste, veja a resposta e os erros.
2. Teste os casos ruins: parâmetro errado, cliente sem configuração, banco fora do ar (VPN desligada), consulta que devolve milhares de linhas.
3. Só depois conecte ao Claude.

## Conectar

- **Claude Desktop (Windows):** em *Configurações > Desenvolvedor > Editar configuração* (arquivo `%APPDATA%\Claude\claude_desktop_config.json`):
  ```json
  {
    "mcpServers": {
      "oracle-consulta": {
        "command": "C:\\Caminho\\para\\python.exe",
        "args": ["C:\\Caminho\\para\\oracle_consulta.py"],
        "env": { "ORA_CLIENTEX_DSN": "host:1521/servico" }
      }
    }
  }
  ```
  Reinicie o Claude Desktop. Senhas no `env` desse arquivo ficam em texto puro no seu PC: prefira ler de um arquivo local fora do OneDrive.
- Atalho: `mcp install servidor.py` registra o servidor no Claude Desktop.
- **Claude Code:** `claude mcp add oracle-consulta -- python C:\Caminho\oracle_consulta.py`.
- **claude.ai (conector personalizado):** só para servidor HTTP público com autenticação; os passos estão na documentação de conectores do Claude (confira a versão atual).

## Armadilhas

- Ferramenta "executar_sql(sql)": o Claude passa a poder rodar qualquer coisa no banco do cliente.
- Descrição vaga ("consulta dados"): o Claude não sabe quando usar e erra os parâmetros.
- Resposta gigante (tabela inteira): estoura o contexto e encarece.
- `print()` de depuração: o Claude Desktop "perde" o servidor sem explicar.
- Seguir tutorial 1.x com SDK 2.x (ou o contrário): erro de import `mcp.server.fastmcp`.
- Credencial no código publicado no GitHub.

## Pronto quando

- [ ] Ferramentas pequenas, com descrição clara e parâmetros tipados.
- [ ] Credenciais fora do código; banco de cliente só leitura nas três camadas.
- [ ] Timeout, limite de linhas e mensagens de erro em texto.
- [ ] Testado no MCP Inspector, incluindo os casos ruins.
- [ ] Conectado e usado de verdade no Claude Desktop ou no Claude Code.
