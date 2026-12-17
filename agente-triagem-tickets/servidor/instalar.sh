#!/usr/bin/env bash
# Instala o agente de triagem em /opt/triagem e agenda no cron (seg a sex, 8h às 18h45 de Brasília, a cada 15 min).
set -euo pipefail
DEST=/opt/triagem
ORIG="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$DEST"
cp "$ORIG"/{triagem.py,movidesk.py,ia.py,descobrir.py,encaminhamento.csv,env.exemplo} "$DEST"/
if [ ! -f "$DEST/.env" ]; then cp "$DEST/env.exemplo" "$DEST/.env"; fi
chmod 600 "$DEST/.env"
command -v python3 >/dev/null || { apt-get update && apt-get install -y python3; }
# 11h–21h UTC = 8h–18h em Brasília (UTC-3)
LINHA="*/15 11-21 * * 1-5 cd $DEST && /usr/bin/flock -n /tmp/triagem.lock /usr/bin/python3 triagem.py >> $DEST/cron.log 2>&1"
( crontab -l 2>/dev/null | grep -v 'triagem.py' ; echo "$LINHA" ) | crontab -
echo "Instalado em $DEST. Agendamento:"
crontab -l | grep triagem.py
echo "Próximo passo: nano $DEST/.env  (preencher MOVIDESK_TOKEN e ANTHROPIC_API_KEY)"
