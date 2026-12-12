# -*- coding: utf-8 -*-
"""Convierte nuestro guion tecnico (guion.json del panel) a la ficha del
motor de estudio-animado (motor_shorts.py, mundo vertical 1080x1920).

Uso: python convertir_ficha.py <guion.json> <ficha.json> [estilo]
Los tiempos de gesto van en "palavra:N" (inicio de la N-esima palabra de
toda la narracion), igual que el motor original.
"""
import json
import sys
import unicodedata


def _sin_acento(t):
    return "".join(c for c in unicodedata.normalize("NFD", t or "") if unicodedata.category(c) != "Mn").lower()


def _cenario(escena):
    t = _sin_acento((escena.get("texto_voz") or "") + " " + (escena.get("descripcion_visual") or ""))
    if any(w in t for w in ("mar", "playa", "oceano", "barco", "vela")):
        return "marAbertoV"
    if any(w in t for w in ("bosque", "montana", "naturaleza", "campo", "arbol")):
        return "terrenoCimaV"
    if any(w in t for w in ("calle", "ciudad", "noche", "techo", "azotea", "rua")):
        return "ruaComercioV"
    if any(w in t for w in ("cafe", "restaurante", "casa", "cuarto", "habitacion", "oficina", "banco", "negocio", "dinero", "escuela", "hospital")):
        return "quartoV"
    return "fundoLisoV"


def _seg_escena(esc):
    try:
        return float(esc.get("segundos_real") or esc.get("segundos") or 3.5)
    except Exception:
        return 3.5


def _acciones(escena, t_inicio, palabras_globales):
    """Acciones del actor principal en el instante de cada palabra.

    Sin archivo de tiempos por palabra (palavras) usamos segundos calculados:
    la palabra wi empieza en t_inicio + seg * wi/len(palabras) de su escena.
    """
    acciones = [{"t": round(t_inicio, 2), "piscar": True}]
    texto = (escena.get("texto_voz") or escena.get("texto") or "")
    palabras = texto.split()
    seg = _seg_escena(escena)
    for wi, w in enumerate(palabras):
        wl = _sin_acento(w).strip(".,!?¡¿")
        tn = round(t_inicio + seg * (wi / max(1, len(palabras))), 2)
        if any(k in wl for k in ("camina", "corre", "llega", "entra")):
            acciones.append({"t": tn, "andar_ate": 760, "dur": 1.6})
        elif any(k in wl for k in ("mira", "olha", "aqui", "esto", "vea", "observa")):
            acciones.append({"t": tn, "gesto": "apontar", "lado": "d", "dur": 1.0})
        elif any(k in wl for k in ("gana", "gano", "triunfa", "celebra", "campeon", "vence", "victoria")):
            acciones.append({"t": tn, "gesto": "comemorar", "lado": "d", "dur": 1.1})
            acciones.append({"t": tn, "expressao": "feliz"})
        elif any(k in wl for k in ("piensa", "pregunta", "misterio", "duda", "porque")):
            acciones.append({"t": tn, "gesto": "pensar", "lado": "d", "dur": 1.2})
            acciones.append({"t": tn, "expressao": "preocupado"})
        elif any(w in wl for w in ("increible", "sorpresa", "wow", "descubre", "impresionante")):
            acciones.append({"t": tn, "expressao": "surpreso"})
            acciones.append({"t": tn, "gesto": "susto", "lado": "d", "dur": 0.8})
    return acciones


def convertir(guion, estilo="historieta"):
    escenas = guion.get("escenas", [])
    planos = []
    textos = []
    t_acum = 0.0
    palabras_globales = 0
    for i, esc in enumerate(escenas):
        seg = float(esc.get("segundos_real") or esc.get("segundos") or 3.5)
        tipo = _cenario(esc)
        actor = {
            "id": "eu",
            "rig": "principal",
            "x": 300,
            "pes": 1450,
            "escala": 0.62,
            "fala": True,
            "acoes": _acciones(esc, t_acum, palabras_globales),
        }
        plano = {
            "t": round(t_acum, 2),
            "cenario": {"tipo": tipo},
            "camera": [
                {"t": round(t_acum, 2), "zoom": 1.0, "x": 540, "y": 960},
                {"t": round(t_acum + seg * 0.55, 2), "zoom": 1.16, "x": 470, "y": 980, "ease": "power2.inOut"},
            ],
            "atores": [actor],
            "objetos": [],
        }
        planos.append(plano)
        cap = (esc.get("texto_pantalla") or esc.get("texto") or "").strip()
        if cap:
            textos.append({
                "t": round(t_acum + 0.05, 2),
                "texto": cap.upper(),
                "x": 540, "y": 1680, "tam": 54,
                "ate": round(t_acum + seg, 2),
            })
        palabras_globales += len((esc.get("texto_voz") or esc.get("texto") or "").split())
        t_acum += seg
    total = round(t_acum, 2)
    if guion.get("titulo"):
        textos.insert(0, {
            "t": 0.05, "texto": guion["titulo"].upper(),
            "x": 540, "y": 190, "tam": 68, "ate": round(min(4.0, total), 2),
        })
    return {
        "id": "short1",
        "mundo": "vertical",
        "duracao": total,
        "estilo": estilo,
        "planos": planos,
        "textos": textos,
        "efeitos": [],
    }


def main():
    ruta_guion = sys.argv[1]
    ruta_ficha = sys.argv[2] if len(sys.argv) > 2 else "ficha.json"
    estilo = sys.argv[3] if len(sys.argv) > 3 else "historieta"
    guion = json.load(open(ruta_guion, encoding="utf-8-sig"))
    ficha = convertir(guion, estilo)
    with open(ruta_ficha, "w", encoding="utf-8") as f:
        json.dump(ficha, f, ensure_ascii=False, indent=1)
    print(f"FICHA_OK {ruta_ficha} planos={len(ficha['planos'])} dur={ficha['duracao']}s")


if __name__ == "__main__":
    main()
