#!/usr/bin/env python3
"""Descobre no Movidesk o código (id) e a equipe de cada analista e grava analistas.json.
Rode uma vez depois de preencher o .env:  python3 descobrir.py
"""
import json, os, sys
from movidesk import Movidesk
from triagem import CFG, EQUIPE, AQUI, log

tok = CFG.get("MOVIDESK_TOKEN")
if not tok:
    sys.exit("Preencha MOVIDESK_TOKEN no arquivo .env")
md = Movidesk(tok, print)
pessoas = md.pessoas_agentes()
por_nome = {}
for p in pessoas:
    por_nome.setdefault((p.get("businessName") or "").strip().lower(), []).append(p)

saida = {}
for nome in EQUIPE:
    achados = [p for p in por_nome.get(nome.lower(), []) if p.get("isActive", True)]
    if len(achados) != 1:
        print(f"!! {nome}: {len(achados)} cadastros encontrados; confira o nome no Movidesk")
        continue
    p = achados[0]
    time_ = md.ultimo_time_do_analista(p["id"])
    if not time_:
        times = p.get("teams") or []
        time_ = times[0] if times else None
    saida[nome] = {"id": p["id"], "time": time_}
    print(f"{nome}: id={p['id']}  equipe={time_}")

if len(saida) == len(EQUIPE):
    json.dump(saida, open(os.path.join(AQUI, "analistas.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("analistas.json gravado.")
else:
    print("analistas.json NÃO gravado: corrija os nomes acima.")
