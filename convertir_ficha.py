# -*- coding: utf-8 -*-
"""Convierte nuestro guion tecnico (guion.json del panel) a la ficha del
motor de estudio-animado (motor_shorts.py): planos con camara por palabra,
actores con acciones palavra:N, objetos del catalogo por tema, textos y
efeitos. Los tiempos de palabra se calculan proporcionales a los caracteres
de cada texto_voz (palavras.json), igual que la sincronia local.

Uso: python convertir_ficha.py <guion.json> <ficha.json> [estilo]
"""
import json
import sys
import unicodedata


def _sin_acento(t):
    return "".join(c for c in unicodedata.normalize("NFD", t or "") if unicodedata.category(c) != "Mn").lower()


def _seg_escena(esc):
    try:
        return float(esc.get("segundos_real") or esc.get("segundos") or 3.5)
    except Exception:
        return 3.5


def _palavras_de(guion):
    """Tiempos ini/fim por palabra (aproximados por caracteres) para toda la narracion."""
    palabras = []
    t = 0.0
    for esc in guion.get("escenas", []):
        seg = _seg_escena(esc)
        texto = (esc.get("texto_voz") or esc.get("texto") or "").strip()
        words = texto.split()
        if not words:
            t += seg
            continue
        total_chars = sum(len(w) + 1 for w in words) or 1
        acum = 0
        for w in words:
            ini = t + seg * acum / total_chars
            acum += len(w) + 1
            palabras.append({"palavra": w, "ini": round(ini, 3), "fim": round(t + seg * acum / total_chars, 3)})
        t += seg
    return palabras


def _cenario(escena):
    t = _sin_acento((escena.get("texto_voz") or "") + " " + (escena.get("descripcion_visual") or ""))
    if any(w in t for w in ("vinedo", "viñedo", "vides", "vineyard")):
        return "terrenoCima"
    if any(w in t for w in ("vino", "vinho", "alcohol", "licor", "adega", "bodega", "uva", "vid", "wine")):
        return "restaurante"
    if any(w in t for w in ("mar", "playa", "oceano", "barco", "vela", "iate")):
        return "marAberto"
    if any(w in t for w in ("bosque", "montana", "naturaleza", "campo", "arbol", "praia")):
        return "terrenoCima"
    if any(w in t for w in ("vino", "vinho", "adega", "alcohol", "licor", "prohibicion", "proibicao")):
        return "restaurante"
    if any(w in t for w in ("cafe", "lanchonete", "cafeteria")):
        return "balcaoLanchonete"
    if any(w in t for w in ("banco", "cofre", "vault")):
        return "cofre"
    if any(w in t for w in ("restaurante", "comida")):
        return "restaurante"
    if any(w in t for w in ("dinero", "oro", "financ", "empresa", "escritorio", "negocio")):
        return "andarEscritorio"
    if any(w in t for w in ("casa", "hogar", "familia", "cuarto", "habitacion")):
        return "salaApto"
    if any(w in t for w in ("calle", "ciudad", "noche", "rua", "ruaComercio", "techo", "azotea", "prohibido", "sheriff", "tienda")):
        return "ruaComercio"
    if any(w in t for w in ("escuela", "clase", "universidad", "aula")):
        return "salaApto"
    return "quarto"


def _segundo_actor(escena):
    t = _sin_acento((escena.get("texto_voz") or "") + " " + (escena.get("texto_pantalla") or ""))
    if any(w in t for w in ("guardia", "seguridad", "policia", "vigilante", "sheriff", "alguacil", "agente")):
        return "seguranca_svg", "seg"
    if any(w in t for w in ("mujer", "ella", "mama", "madre", "clienta", "gerente mujer")):
        return "mulher_svg", "mulher"
    if any(w in t for w in ("abuela", "abuelita", "vieja", "anciana", "senora mayor")):
        return "mulher_velha_svg", "abuela"
    if any(w in t for w in ("senor", "jefe", "gerente", "viejo", "abuelo", "cliente", "rival", "otro", "senhora")):
        return "senhor_svg", "senhor"
    if any(w in t for w in ("rival", "otro gallo", "contrincante", "enemigo")):
        return "seguranca_svg", "rival"
    return None, None


def _objetos_escena(escena):
    t = _sin_acento((escena.get("texto_voz") or "") + " " + (escena.get("descripcion_visual") or "") + " " + (escena.get("texto_pantalla") or ""))
    ps = set(w.strip(".,;:!?¡¿()") for w in t.split())  # palabras exactas (evita "mes" en "mesa")
    objs = []
    # Cartel de la tienda (como en la referencia): SIEMPRE en escenarios de
    # restaurante, DETRAS de los personajes (camada meio) y con texto auto-ajustado.
    if _cenario(escena) == "restaurante":
        objs.append({"tipo": "cartaz", "x": 713, "pes": 494, "escala": 0.95, "camada": "meio",
                     "w": 520, "texto": "VINO PROHIBIDO", "cor": "#8E2B3A", "corTexto": "#F2C14E"})
    if any(w in t for w in ("calle", "ciudad", "rua", "transito", "carro", "auto")):
        objs.append({"tipo": "carroHatch", "cor": "#e2544f", "camada": "frente", "x": -500, "pes": 1015, "escala": 0.55,
                     "mover": {"t": 0.4, "ate_x": 2400, "dur": 3.2, "rodas": True}})
    if any(w in t for w in ("oro", "dinero", "billete", "moneda", "riquez")):
        # Centro de la mesa (la referencia apila el oro EN MEDIO, al frente).
        # Rango visible en zoom 0.95: mundo x 640..1280.
        objs.append({"tipo": "mesaLonga", "x": 660, "pes": 950, "escala": 0.9})
        objs.append({"tipo": "montanhaDinheiro", "x": 622, "pes": 970, "escala": 0.45})
        objs.append({"tipo": "sacoDinheiro", "x": 700, "pes": 940, "escala": 0.6})
        objs.append({"tipo": "maco", "x": 1240, "pes": 950, "escala": 0.8})
        objs.append({"tipo": "maosMultidao", "camada": "frente", "x": 960, "pes": 1080, "escala": 0.5})
        objs.append({"tipo": "moeda", "x": 960, "pes": 520, "escala": 0.7,
                     "cair": {"quantas": 5, "intervalo": 0.18, "colunas": 3, "dx": 70, "dy": 320, "escala": 0.7}})
    if any(w in t for w in ("banco", "cofre", "vault")):
        objs.append({"tipo": "cofreFechado", "x": 1260, "pes": 900, "escala": 0.8})
    if any(w in t for w in ("negocio", "empresa", "financ", "credito", "deuda", "salario")):
        objs.append({"tipo": "laptop", "x": 1220, "pes": 900, "escala": 0.9})
        objs.append({"tipo": "graficoLinha", "x": 760, "pes": 430, "escala": 0.9})
    if any(w in t for w in ("escuela", "libro", "tarea", "estudio", "clase")):
        objs.append({"tipo": "quadroTarefas", "x": 700, "pes": 420, "escala": 0.85})
    if any(w in t for w in ("casa", "hogar", "familia", "sala")):
        objs.append({"tipo": "sofaGigante", "x": 1250, "pes": 905, "escala": 0.85})
    if any(w in t for w in ("deporte", "futbol", "campeonato", "gana", "trofeo", "podio")):
        objs.append({"tipo": "podio", "x": 1250, "pes": 905, "escala": 0.8})
    if any(w in t for w in ("telefono", "celular", "llamada", "wifi", "internet")):
        objs.append({"tipo": "celularGrande", "x": 1230, "pes": 880, "escala": 0.85})
    if any(w in t for w in ("vino", "vinho", "adega", "licor", "alcohol")):
        pass  # la cristaleria ya viene en el escenario de restaurante
    if ps & {"calendario", "semana", "fecha", "dias", "dia", "mes", "ano", "tiempo"}:
        objs.append({"tipo": "calendario", "x": 1250, "pes": 520, "escala": 0.9})
    return objs


def _acciones(escena, base_global):
    """Acciones por palabra (palavra:N global, 1-based) segun las palabras de la escena."""
    acciones = [{"t": 0, "piscar": True}]
    texto = (escena.get("texto_voz") or escena.get("texto") or "")
    palabras = texto.split()
    for wi, w in enumerate(palabras):
        wl = _sin_acento(w).strip(".,!?¡¿")
        tn = f"palavra:{base_global + wi + 1}"
        if any(k in wl for k in ("camina", "corre", "llega", "entra")):
            acciones.append({"t": tn, "andar_ate": 1080, "dur": 1.4})
        elif any(k in wl for k in ("mira", "olha", "aqui", "esto", "vea", "observa", "ve", "muestra", "senala", "señala", "ensenna", "enseña")):
            acciones.append({"t": tn, "gesto": "apontar", "lado": "d", "dur": 1.0})
        elif any(k in wl for k in ("gana", "gano", "triunfa", "celebra", "campeon", "vence", "victoria")):
            acciones.append({"t": tn, "gesto": "comemorar", "lado": "d", "dur": 1.1})
            acciones.append({"t": tn, "expressao": "feliz"})
        elif any(k in wl for k in ("piensa", "pregunta", "misterio", "duda")):
            acciones.append({"t": tn, "gesto": "pensar", "lado": "d", "dur": 1.2})
            acciones.append({"t": tn, "expressao": "preocupado"})
        elif any(k in wl for k in ("increible", "sorpresa", "wow", "descubre", "impresionante")):
            acciones.append({"t": tn, "expressao": "surpreso"})
            acciones.append({"t": tn, "gesto": "susto", "lado": "d", "dur": 0.8})
        elif any(k in wl for k in ("hola", "bienvenido", "saluda")):
            acciones.append({"t": tn, "gesto": "acenar", "lado": "d", "dur": 1.0})
            acciones.append({"t": tn, "expressao": "feliz"})
        elif any(k in wl for k in ("pelea", "discute", "discusion", "bravo", "grita")):
            acciones.append({"t": tn, "expressao": "bravo"})
            acciones.append({"t": tn, "gesto": "apontar", "lado": "d", "dur": 1.0})
        elif any(k in wl for k in ("sospecha", "miente", "engana", "enganan", "raro", "extrano")):
            acciones.append({"t": tn, "expressao": "desconfiado"})
        elif any(k in wl for k in ("telefono", "celular", "llama", "llamada")):
            acciones.append({"t": tn, "gesto": "celular", "lado": "d", "dur": 1.2})
    return acciones


def convertir(guion, estilo="historieta"):
    escenas = guion.get("escenas", [])
    planos = []
    textos = []
    t_acum = 0.0
    base_pal = 0
    palabras_glob = _palavras_de(guion)  # tiempos absolutos ini por palabra
    for i, esc in enumerate(escenas):
        seg = _seg_escena(esc)
        # Personaje MEDIANO dentro de la escena (no primer plano gigante):
        # el escenario completo con utileria manda, el personaje actua en el.
        _rig_principal = "principal2_svg" if any(w in _sin_acento((esc.get("texto_voz") or "") + " " + (esc.get("descripcion_visual") or "")) for w in ("oro", "dinero", "campo", "fabrica", "trabajador")) else "principal"
        actor = {
            "id": "eu",
            "rig": _rig_principal,
            "x": 830,
            "pes": 890,
            "escala": 0.52,
            "fala": True,
            "acoes": _acciones(esc, base_pal),
        }
        atores = [actor]
        rig2, id2 = _segundo_actor(esc)
        if rig2:
            atores.append({
                "id": id2, "rig": rig2, "x": 1130, "pes": 890, "escala": 0.52,
                "acoes": [{"t": 0, "piscar": True},
                          {"t": f"palavra:{base_pal + 1}", "expressao": "preocupado"}],
            })
        # Camara editorial: zoom a la palabra clave (como el montaje de referencia)
        _palabras_esc = (esc.get("texto_voz") or esc.get("texto") or "").split()
        _idx_trig = next((ii for ii, ww in enumerate(_palabras_esc)
                          if any(k in _sin_acento(ww).strip(".,!?¡¿") for k in ("oro", "dinero", "gana", "celebra", "triunfa", "mira", "cafe", "wifi", "victoria", "campeon", "akí", "aqui"))),
                         len(_palabras_esc) // 2)
        # Planos variados por escena (ancho / medio) con movimiento suave:
        # zoom base alterno y acercamiento leve en la palabra clave, nunca primer plano.
        _zoom_base = [1.0, 1.12, 0.95, 1.08][i % 4]
        _camara = [
            {"t": round(t_acum, 2), "zoom": round(_zoom_base, 2), "x": 960, "y": 540},
            {"t": f"palavra:{base_pal + _idx_trig + 1}", "zoom": round(min(1.22, _zoom_base * 1.12), 2), "x": 920, "y": 560, "ease": "power2.inOut"},
            {"t": round(t_acum + seg - 0.35, 2), "zoom": round(_zoom_base, 2), "x": 960, "y": 540, "ease": "power2.inOut"},
        ]
        planos.append({
            "t": round(t_acum, 2),
            "cenario": {"tipo": _cenario(esc)},
            # Estilo referencia: PLANO, sin nebulosa ni rayos de luz naranja
            "atmosfera": False,
            "camera": _camara,
            "atores": atores,
            "objetos": _objetos_escena(esc),
        })
        # La caida de monedas empieza en la palabra clave de ESTA escena
        for _o in planos[-1].get("objetos", []):
            if isinstance(_o.get("cair"), dict) and "t" not in _o["cair"]:
                _o["cair"]["t"] = f"palavra:{base_pal + _idx_trig + 1}"
        # Captions estilo referencia: VENTANA DE 2 PALABRAS, minusculas, blanco con
        # contorno negro, SIN recuadro, sincronizadas palabra a palabra (palavra:N).
        palabras_esc = (esc.get("texto_voz") or esc.get("texto") or "").split()
        for wi, w in enumerate(palabras_esc):
            ventana = [palabras_esc[wi - 1], w] if wi > 0 else [w]
            limpio = " ".join(x.lower().strip(".,!?¡¿;:") for x in ventana).strip()
            if not limpio:
                continue
            # El caption anterior termina de fundirse JUSTO cuando aparece el
            # nuevo. El motor: (a) hace aparecer el siguiente en ini-0.12s
            # (ANTECIPA) con opacidad 1 instantanea, y (b) funde el anterior
            # durante 0.15s desde `ate`. Para cero solape: ate + 0.15 <= ini-0.12
            # -> ate = ini - 0.27. Nunca antes de su propia aparicion (t se
            # recorta a >=0.04 en el motor: un ate negativo dejaba el caption
            # visible TODA la linea de tiempo).
            try:
                ini_prox = palabras_glob[base_pal + wi + 1]["ini"]
                aparece = max(palabras_glob[base_pal + wi]["ini"] - 0.12, 0.04)
                ate = max(round(ini_prox - 0.27, 3), round(aparece, 3))
            except Exception:
                ate = round(t_acum + seg, 2)
            textos.append({
                "t": f"palavra:{base_pal + wi + 1}",
                "texto": limpio,
                "x": 540, "y": 1275, "tam": 66, "cor": "#FFFFFF", "placa": False,
                "ate": ate,
            })
        base_pal += len(palabras_esc)
        t_acum += seg
    total = round(t_acum, 2)
    ficha = {
        "id": "short1",
        "duracao": total,
        "estilo": estilo,
        "palavras": "palavras.json",
        "planos": planos,
        "textos": textos,
        "efeitos": [],
    }
    return ficha


def main():
    ruta_guion = sys.argv[1]
    ruta_ficha = sys.argv[2] if len(sys.argv) > 2 else "ficha.json"
    estilo = sys.argv[3] if len(sys.argv) > 3 else "historieta"
    guion = json.load(open(ruta_guion, encoding="utf-8-sig"))
    ficha = convertir(guion, estilo)
    with open(ruta_ficha, "w", encoding="utf-8") as f:
        json.dump(ficha, f, ensure_ascii=False, indent=1)
    import os
    ruta_pal = os.path.join(os.path.dirname(os.path.abspath(ruta_ficha)), "palavras.json")
    with open(ruta_pal, "w", encoding="utf-8") as f:
        json.dump({"palavras": _palavras_de(guion)}, f, ensure_ascii=False, indent=1)
    print(f"FICHA_OK {ruta_ficha} planos={len(ficha['planos'])} dur={ficha['duracao']}s")


if __name__ == "__main__":
    main()
