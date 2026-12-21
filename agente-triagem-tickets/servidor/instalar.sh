#!/usr/bin/env bash
# Instala o agente de triagem em /opt/triagem e agenda no cron (seg a sex, 8h às 18h45 de Brasília, a cada 15 min).
set -euo pipefail
DEST=/opt/triagem
ORIG="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$DEST"
cp "$ORIG"/{triagem.py,movidesk.py,ia.py,historico.py,aprendizado.py,kb.py,descobrir.py,encaminhamento.csv,env.exemplo} "$DEST"/
if [ ! -f "$DEST/.env" ]; then cp "$DEST/env.exemplo" "$DEST/.env"; fi
chmod 600 "$DEST/.env"
command -v python3 >/dev/null || { apt-get update && apt-get install -y python3; }
# leitura de anexos PDF (pdftotext / pdftoppm)
command -v pdftotext >/dev/null || { apt-get update -qq && apt-get install -y -qq poppler-utils >/dev/null; }
# leitura de planilhas .xls (Excel antigo)
python3 -c 'import xlrd' 2>/dev/null || { apt-get update -qq && apt-get install -y -qq python3-xlrd >/dev/null; }
# horários em UTC (Brasília = UTC-3): 7h30 e 7h45, e depois a cada 15 min das 8h às 18h45
CMD="cd $DEST && /usr/bin/flock -n /tmp/triagem.lock /usr/bin/python3 triagem.py >> $DEST/cron.log 2>&1"
# aprendizado: seg a sex às 19h30 de Brasília (22h30 UTC), depois da última triagem do dia
APR="cd $DEST && /usr/bin/flock /tmp/triagem.lock /usr/bin/python3 aprendizado.py >> $DEST/cron.log 2>&1"
# atualização automática pelo GitHub: a cada 15 min, fora dos minutos da triagem (espera a triagem terminar)
ATU="/usr/bin/flock -w 600 /tmp/triagem.lock /bin/bash /opt/skills-repo/agente-triagem-tickets/servidor/atualizar.sh"
( crontab -l 2>/dev/null | grep -v 'triagem.py' | grep -v 'aprendizado.py' | grep -v 'atualizar.sh' ; echo "30,45 10 * * 1-5 $CMD" ; echo "*/15 11-21 * * 1-5 $CMD" ; echo "30 22 * * 1-5 $APR" ; echo "7,22,37,52 * * * * $ATU" ) | crontab -
echo "Instalado em $DEST. Agendamento:"
crontab -l | grep -E 'triagem.py|aprendizado.py|atualizar.sh'
echo "Próximo passo: nano $DEST/.env  (preencher MOVIDESK_TOKEN e ANTHROPIC_API_KEY)"
