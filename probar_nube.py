# -*- coding: utf-8 -*-
"""Prueba de la nube con el guion de estilo referencia (sheriff + vino).

Uso: python probar_nube.py [ruta_guion.json]
"""
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

import render_nube  # noqa: E402

ruta_guion = sys.argv[1] if len(sys.argv) > 1 else os.path.join(AQUI, "guion_ref.json")
guion = json.load(open(ruta_guion, encoding="utf-8-sig"))
proyecto = os.path.join(AQUI, "prueba_estilo_nube")
os.makedirs(proyecto, exist_ok=True)
print("GUION:", guion.get("titulo"), "| escenas:", len(guion.get("escenas", [])), flush=True)
destino = render_nube.renderizar(guion, "historieta", proyecto, timeout_total=1800)
print("RESULTADO:", destino, flush=True)
