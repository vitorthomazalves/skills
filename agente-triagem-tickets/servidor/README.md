# Agente de triagem — versão servidor

Roda no VPS (Ubuntu) de segunda a sexta, às 7h30, 7h45 e depois a cada 15 minutos das 8h às 18h45 (Brasília), usando a API do Movidesk e a API do Claude. Só usa Python 3 padrão, sem bibliotecas extras.

## Instalação

```bash
git clone --depth 1 https://github.com/vitorthomazalves/skills /opt/skills-repo
bash /opt/skills-repo/agente-triagem-tickets/servidor/instalar.sh
nano /opt/triagem/.env          # preencher MOVIDESK_TOKEN e ANTHROPIC_API_KEY
cd /opt/triagem && python3 descobrir.py   # gera analistas.json (ids e equipes)
python3 triagem.py              # primeira execução em MODO=teste
cat relatorio_teste.txt         # conferir as triagens
```

Para ativar de verdade: mudar `MODO=teste` para `MODO=real` no `.env`.

## Arquivos

| Arquivo | O que é |
|---|---|
| `triagem.py` | O agente (classifica, encaminha, pesquisa, sugere e grava) |
| `movidesk.py` | API do Movidesk (máx. 10 chamadas/min) |
| `ia.py` | API do Claude, busca de artigos na Base da Senior e leitura dos prints |
| `aprendizado.py` | Aprendizado diário: compara sugestões da IA com as respostas da equipe e grava regras em aprendizados.json/.md (`--remover N`, `--listar`, carga inicial `--dias 30 --max 60`) |
| `kb.py` | Base de conhecimento da InformAction no Movidesk: cópia local (kb.json) e busca do artigo do cenário |
| `historico.py` | Base local dos tickets dos últimos 90 dias (historico.json) para achar casos parecidos; carga inicial: `python3 historico.py --carregar` |
| `descobrir.py` | Descobre id e equipe de cada analista no Movidesk |
| `encaminhamento.csv` | Tabela de encaminhamento |
| `.env` | Tokens e ajustes (fica só no servidor) |
| `triagem.log`, `cron.log` | Registro das execuções |

## Atualizar

```bash
cd /opt/skills-repo && git pull && bash agente-triagem-tickets/servidor/instalar.sh
```
O `.env` e o `analistas.json` são mantidos.

## Trava de segurança

Se uma gravação no Movidesk não conferir (nota interna ou responsável não aparecem depois do envio), o agente cria o arquivo `/opt/triagem/PAUSADO` e para de gravar. Depois de verificar o ticket citado no arquivo, apague-o para liberar: `rm /opt/triagem/PAUSADO`.

## Atualização automática

O cron roda `atualizar.sh` a cada 15 min (minutos 7, 22, 37 e 52): se houver commit novo no `main` do GitHub e o código compilar, ele instala (`instalar.sh`). Histórico em `/opt/triagem/atualizacao.log`. Para desligar, apague a linha `atualizar.sh` do `crontab -e`.

