#!/usr/bin/env bash
# Atualização automática do agente de triagem a partir do GitHub (vitorthomazalves/skills).
# O cron roda a cada 15 min; só instala quando há commit novo no main e o código compila.
set -uo pipefail
REPO=/opt/skills-repo
LOG=/opt/triagem/atualizacao.log
cd "$REPO" || exit 1
antes=$(git rev-parse HEAD)
git fetch -q origin main || { echo "$(date '+%F %T') falha no git fetch" >> "$LOG"; exit 1; }
depois=$(git rev-parse origin/main)
[ "$antes" = "$depois" ] && exit 0

# confere o código novo antes de instalar (num diretório temporário)
tmp=$(mktemp -d)
git archive origin/main agente-triagem-tickets/servidor | tar -x -C "$tmp"
if ! python3 -m py_compile "$tmp"/agente-triagem-tickets/servidor/*.py 2>>"$LOG"; then
  echo "$(date '+%F %T') commit ${depois:0:7} NÃO instalado: erro de compilação" >> "$LOG"
  rm -rf "$tmp"; exit 1
fi
rm -rf "$tmp"
git reset -q --hard origin/main
bash agente-triagem-tickets/servidor/instalar.sh >> "$LOG" 2>&1
echo "$(date '+%F %T') atualizado ${antes:0:7} -> ${depois:0:7}: $(git log -1 --format=%s)" >> "$LOG"
