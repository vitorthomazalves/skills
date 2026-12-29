import logging, os
import oracledb
from mcp.server import MCPServer

log = logging.getLogger(__name__)
mcp = MCPServer("oracle-consulta")

CONSULTAS = {
    "objetos_invalidos": (
        "SELECT owner, object_name, object_type, last_ddl_time FROM all_objects "
        "WHERE status = 'INVALID' AND owner = :dono ORDER BY object_name"),
    "fonte_package": (
        "SELECT line, text FROM all_source WHERE owner = :dono AND name = :nome "
        "AND type = 'PACKAGE BODY' AND line BETWEEN :de AND :ate ORDER BY line"),
}
LIMITE_LINHAS = 200

def conectar(cliente: str):
    # Credenciais por cliente no ambiente (nunca no código): ORA_<CLIENTE>_USER / _PASS / _DSN
    p = f"ORA_{cliente.upper()}_"
    con = oracledb.connect(user=os.environ[p + "USER"], password=os.environ[p + "PASS"], dsn=os.environ[p + "DSN"])
    con.call_timeout = 30_000          # ms: nenhuma consulta trava o Claude
    con.cursor().execute("SET TRANSACTION READ ONLY")
    return con

@mcp.tool()
def consultar(cliente: str, consulta: str, parametros: dict) -> str:
    """Roda uma consulta de leitura pré-aprovada no Oracle do cliente.
    consulta: um de objetos_invalidos (dono) ou fonte_package (dono, nome, de, ate)."""
    if consulta not in CONSULTAS:
        return f"Consulta desconhecida. Disponíveis: {', '.join(CONSULTAS)}"
    try:
        with conectar(cliente) as con:
            cur = con.cursor()
            cur.execute(CONSULTAS[consulta], parametros)
            colunas = [c[0] for c in cur.description]
            linhas = cur.fetchmany(LIMITE_LINHAS)
    except KeyError as e:
        return f"Cliente sem configuração: falta a variável {e}"
    except oracledb.Error as e:
        log.warning("erro Oracle em %s/%s: %s", cliente, consulta, e)
        return f"Erro do Oracle: {e}"
    corpo = "\n".join(" | ".join(str(v) for v in l) for l in linhas)
    aviso = f"\n(limitado a {LIMITE_LINHAS} linhas)" if len(linhas) == LIMITE_LINHAS else ""
    return " | ".join(colunas) + "\n" + corpo + aviso

if __name__ == "__main__":
    mcp.run()
