# -*- coding: utf-8 -*-
"""Aplica el estilo EXACTO de la referencia (video "vino prohibido") a una escena
generada por motor_shorts.py. Parchea los archivos copiados en la carpeta de la escena:

  - pecas/rig2/pessoas_svg_def.js : rigs de personajes identicos a la referencia
    (vendedor con sombrero de pal y delantal, sheriff con uniforme navy y estrella,
    viejo careca, vieja con coque y lentes).
  - pecas/rig2/pessoa_svg.js      : geometria del personaje al estilo referencia:
    piernas/brazos de palito finos, cabeza oval limpia (sin orejas ni rubor),
    ojos punto/grandes/fenda, cejas gruesas, sin pelo ("nenhum"), sombrero fedora,
    estrella en el uniforme, delantal largo, zapatos pequenos, man osos oscuros.
  - pecas/rig2/rig2.js            : expresiones (feliz = ojos ><, sorpreso = ojos grandes).

Uso: python aplicar_estilo.py <carpeta_escena>
"""
import os
import re
import sys

# ---------------------------------------------------------------------------
# Parches de persona_svg.js: (busca, reemplaza) — "RE" = regex con DOTALL
# ---------------------------------------------------------------------------
PE = [
    # piernas y brazos de palito finos (la referencia usa varas delgadas)
    ("capsula(200, 96, 86)", "capsula(200, 26, 22)"),
    ("capsula(220, 84, 70)", "capsula(220, 22, 18)"),
    ("capsula(190, 70, 60)", "capsula(190, 30, 26)"),
    ("capsula(160, 60, 52)", "capsula(160, 26, 22)"),
    # sin raya del pantalon sobre la perna fina
    ('(!saia && !vestido && !shorts) ? `<path d="M -36 190 L 36 190" stroke="${esc(cc, -0.3)}" stroke-width="6"/>` : ""',
     '""'),
    # cadera mas ancha (cuerpo continuo, sin cintura achatada) y sin cinturon dorado
    ('<path d="M -116 -10 L 116 -10 L 124 104 Q 60 116 6 96 L -6 96 Q -60 116 -124 104 Z" fill="${cc}" stroke="${C}" stroke-width="7" stroke-linejoin="round"/>',
     '<path d="M -140 -26 L 140 -26 L 138 92 Q 70 114 6 96 L -6 96 Q -70 114 -138 92 Z" fill="${cc}" stroke="${C}" stroke-width="7" stroke-linejoin="round"/>'),
    ('<rect x="-116" y="-10" width="232" height="22" fill="${esc(cc, -0.35)}" stroke="${C}" stroke-width="6"/><rect x="-18" y="-12" width="36" height="26" rx="5" fill="#c9a24a" stroke="${C}" stroke-width="5"/>',
     ''),
    # zapatos pequenos (los de la referencia son ovalitos chicos)
    ("M -58 -16 Q -72 36 -48 58 Q 10 68 80 54 Q 96 26 64 2 Q 30 -22 -58 -16 Z",
     "M -34 -8 Q -43 22 -28 35 Q 6 41 47 32 Q 57 16 38 1 Q 18 -12 -34 -8 Z"),
    ("M -54 -6 Q -66 34 -44 52 Q 10 60 70 46 Q 84 24 56 6 Q 0 -14 -54 -6 Z",
     "M -32 -4 Q -39 20 -26 31 Q 6 36 41 27 Q 49 14 33 4 Q 0 -8 -32 -4 Z"),
    ('<path d="M 0 2 Q 30 18 56 26" stroke="#fff" stroke-width="7" opacity=".35" stroke-linecap="round"/>',
     '<path d="M 0 1 Q 19 11 35 16" stroke="#fff" stroke-width="6" opacity=".35" stroke-linecap="round"/>'),
    # cabeza: ovalo limpio, SIN orejas, SIN rubor, SIN nariz (referencia)
    ("RE:`<circle cx=\"-205\" cy=\"-540\" r=\"42\".*?stroke-linecap=\"round\"/>`\\);",
     "`<path d=\"M 0 -814 C 130 -814 216 -706 216 -558 C 216 -410 130 -326 0 -326 C -130 -326 -216 -410 -216 -558 C -216 -706 -130 -814 0 -814 Z\" fill=\"${pele}\" stroke=\"${C}\" stroke-width=\"9\" stroke-linejoin=\"round\"/>`);"),
    # ojos estilo referencia: punto (neutro), grande blanco (sorpresa), fenda (enojo),
    # >< (feliz/rir), parpadeo punto+><
    ("""    add("olhos", "abertos", olho(-88) + olho(88));
    add("olhos", "semicerrados", olho(-88, "semi") + olho(88, "semi"));
    add("olhos", "fechados", olho(-88, "fechado") + olho(88, "fechado"));
    add("olhos", "piscadela", olho(-88) + olho(88, "fechado"));""",
     """    const ponto = (x) => `<ellipse cx="${x}" cy="-543" rx="17" ry="21" fill="${iris}" stroke="${C}" stroke-width="6"/>`;
    const grande = (x) => `<ellipse cx="${x}" cy="-545" rx="42" ry="48" fill="#fff" stroke="${C}" stroke-width="7"/><circle cx="${x + 2}" cy="-538" r="22" fill="${iris}"/><circle cx="${x + 2}" cy="-538" r="12" fill="#1b1520"/><circle cx="${x + 11}" cy="-550" r="8" fill="#fff"/>`;
    const fenda = (x) => `<ellipse cx="${x}" cy="-543" rx="31" ry="9" fill="${iris}" stroke="${C}" stroke-width="6"/>`;
    const xis = (x) => `<path d="M ${x - 40} -566 L ${x - 8} -543 L ${x - 40} -520 M ${x + 40} -566 L ${x + 8} -543 L ${x + 40} -520" fill="none" stroke="${C}" stroke-width="11" stroke-linecap="round" stroke-linejoin="round"/>`;
    add("olhos", "abertos", ponto(-88) + ponto(88));
    add("olhos", "grandes", grande(-88) + grande(88));
    add("olhos", "semicerrados", fenda(-88) + fenda(88));
    add("olhos", "fechados", xis(-88) + xis(88));
    add("olhos", "piscadela", ponto(-88) + xis(88));"""),
    # cejas gruesas (referencia)
    ('stroke="${cor_s}" stroke-width="17"', 'stroke="${cor_s}" stroke-width="24"'),
    # pelo: estilo "nenhum" (bajo el sombrero no se ve pelo en la referencia)
    ("const F = {", 'const F = { nenhum: "",'),
    ("g.insertAdjacentHTML(\"beforeend\", F[est] || F.curto);",
     "g.insertAdjacentHTML(\"beforeend\", est in F ? F[est] : F.curto);"),
    # sombrero fedora del sheriff (negro con banda)
    ("if (CH === \"capacete\") {",
     """if (CH === "fedora") { const c = chc || "#241F2B"; cab.insertAdjacentHTML("beforeend", `<path d="M -150 -724 L -145 -876 Q -142 -910 -76 -914 Q 0 -900 76 -914 Q 142 -910 145 -876 L 150 -724 Q 0 -754 -150 -724 Z" fill="${c}" stroke="${C}" stroke-width="8" stroke-linejoin="round"/><path d="M -149 -788 Q 0 -818 149 -788 L 148 -752 Q 0 -782 -148 -752 Z" fill="#15121A" stroke="${C}" stroke-width="6"/><ellipse cx="0" cy="-720" rx="256" ry="46" fill="${c}" stroke="${C}" stroke-width="8"/><path d="M -92 -882 Q -36 -896 24 -888" stroke="${esc(c, 0.3)}" stroke-width="9" fill="none" stroke-linecap="round" opacity=".45"/>`); }
    if (CH === "capacete") {"""),
    # camisa social: botones blancos + estrella de sheriff en el pecho
    ('fill="${esc(rc, -0.3)}"/>`).join("") +', 'fill="${R.estrela ? "#F7F1E4" : esc(rc, -0.3)}"/>`).join("") +'),
    ('<path d="M 50 -230 L 104 -230 L 104 -186 Q 77 -176 50 -186 Z" fill="none" stroke="${esc(rc, -0.25)}" stroke-width="5"/>`;',
     '<path d="M 50 -230 L 104 -230 L 104 -186 Q 77 -176 50 -186 Z" fill="none" stroke="${esc(rc, -0.25)}" stroke-width="5"/>` + (R.estrela ? `<path d="M -60 -294 L -50 -266 L -20 -265 L -44 -247 L -35 -218 L -60 -235 L -85 -218 L -76 -247 L -100 -265 L -70 -266 Z" fill="#F5C542" stroke="${C}" stroke-width="5" stroke-linejoin="round"/>` : "");'),
    # delantal largo hasta las rodillas (vendedor de la referencia)
    ('<path d="M -100 -250 L 100 -250 L 112 40 L -112 40 Z" fill="${R.avental}" stroke="${C}" stroke-width="7" stroke-linejoin="round"/><path d="M -100 -250 L -60 -330 M 100 -250 L 60 -330" stroke="${R.avental}" stroke-width="14"/><rect x="-60" y="-120" width="120" height="70" rx="8" fill="${esc(R.avental, -0.12)}" stroke="${C}" stroke-width="5"/><path d="M -140 -60 Q 0 -40 140 -60" stroke="${esc(R.avental, -0.25)}" stroke-width="10" fill="none"/>',
     '<path d="M -104 -252 L 104 -252 L 124 152 L -124 152 Z" fill="${R.avental}" stroke="${C}" stroke-width="7" stroke-linejoin="round"/><path d="M -104 -252 L -62 -334 M 104 -252 L 62 -334" stroke="${R.avental}" stroke-width="15"/><rect x="-62" y="-150" width="124" height="76" rx="8" fill="${esc(R.avental, -0.12)}" stroke="${C}" stroke-width="5"/><path d="M -120 96 Q 0 116 120 96" stroke="${esc(R.avental, -0.25)}" stroke-width="10" fill="none"/>'),
    # manos oscuras tipo guante (la referencia las dibuja casi negras)
    ("maosV[l] = maos(m, pele, l);", "maosV[l] = maos(m, D.mao_cor || pele, l);"),
]

# Parches de rig2.js: expresiones del estilo referencia
RIG2 = [
    ('feliz: { olhos: "abertos", sobrancelhas: "levantadas", boca: "sorriso_aberto" },',
     'feliz: { olhos: "fechados", sobrancelhas: "levantadas", boca: "sorriso_aberto" },'),
    ('surpreso: { olhos: "abertos", sobrancelhas: "levantadas", boca: "O" },',
     'surpreso: { olhos: "grandes", sobrancelhas: "levantadas", boca: "O" },'),
]

# Rigs identicos a la referencia (se agregan al final del def: pisan los anteriores)
RIGS = r'''
/* ====== ESTILO REFERENCIA (copia exacta del short "vino prohibido") ====== */
window.RIGS["principal_svg"] = { tipo: "svg", pele: "#F8E7CF", olhos_cor: "#241F2B", sobrancelha_cor: "#241F2B",
  cabelo: { estilo: "nenhum", cor: "#241F2B" },
  roupa: { tipo: "camiseta", cor: "#F7F1E2", manga: "curta", avental: "#8E2B3A" },
  calca: { tipo: "calca", cor: "#2C2740" }, sapato: { tipo: "social", cor: "#241F2B" },
  extras: { chapeu: "palha" }, mao_cor: "#241F2B" };
window.RIGS["principal2_svg"] = window.RIGS["principal_svg"];
window.RIGS["principal_pijama"] = window.RIGS["principal_svg"];
window.RIGS["seguranca_svg"] = { tipo: "svg", pele: "#F8E7CF", olhos_cor: "#241F2B", sobrancelha_cor: "#241F2B",
  cabelo: { estilo: "nenhum", cor: "#241F2B" },
  roupa: { tipo: "social", cor: "#2E3A5C", manga: "longa", estrela: true },
  calca: { tipo: "calca", cor: "#2E3A5C" }, sapato: { tipo: "social", cor: "#241F2B" },
  extras: { chapeu: "fedora" }, mao_cor: "#241F2B" };
window.RIGS["senhor_svg"] = { tipo: "svg", pele: "#F8E7CF", olhos_cor: "#241F2B", sobrancelha_cor: "#C9C9CF",
  cabelo: { estilo: "careca", cor: "#C9C9CF" },
  roupa: { tipo: "social", cor: "#EAE7DF", manga: "longa" },
  calca: { tipo: "calca", cor: "#8E8E96" }, sapato: { tipo: "social", cor: "#241F2B" },
  extras: {}, mao_cor: "#241F2B" };
window.RIGS["mulher_svg"] = { tipo: "svg", pele: "#F8E7CF", olhos_cor: "#241F2B", sobrancelha_cor: "#241F2B",
  cabelo: { estilo: "chanel", cor: "#3A2E28" },
  roupa: { tipo: "vestido", cor: "#8E2B3A" },
  calca: { tipo: "saia", cor: "#8E2B3A" }, sapato: { tipo: "sapatilha", cor: "#241F2B" },
  extras: { batom: true }, mao_cor: "#241F2B" };
window.RIGS["mulher_velha_svg"] = { tipo: "svg", pele: "#F8E7CF", olhos_cor: "#241F2B", sobrancelha_cor: "#C9C9CF",
  cabelo: { estilo: "coque", cor: "#C9C9CF" },
  roupa: { tipo: "vestido", cor: "#37476B" },
  calca: { tipo: "saia", cor: "#37476B" }, sapato: { tipo: "sapatilha", cor: "#241F2B" },
  extras: { oculos: "redondo" }, mao_cor: "#241F2B" };
'''


# Parches de objetos.js: montana de dinero de la referencia = ORO (monedas y
# barras), no billetes verdes.
OBJ = [
    ('<path d="${d}" fill="#5e9a4e" stroke="${C}" stroke-width="7" stroke-linejoin="round"/>',
     '<path d="${d}" fill="#D9A83F" stroke="${C}" stroke-width="7" stroke-linejoin="round"/>'),
    ("""      if (tipo < 0.62) s += macoSvg(xx, yy, 96, 40, "", (rnd(k + 2) - 0.5) * 40);
      else if (tipo < 0.82) s += nota(xx, yy, 88, 38, (rnd(k + 3) - 0.5) * 90);
      else if (tipo < 0.94) s += moedaSvg(xx, yy, 18);
      else s += barraOuro(xx, yy + 10, 0.8);""",
     """      if (tipo < 0.65) s += moedaSvg(xx, yy, 20);
      else if (tipo < 0.85) s += barraOuro(xx, yy + 6, 0.85);
      else if (tipo < 0.95) s += macoSvg(xx, yy, 96, 40, "", (rnd(k + 2) - 0.5) * 40);
      else s += nota(xx, yy, 88, 38, (rnd(k + 3) - 0.5) * 90);"""),
]


def _aplicar(ruta, parches, etiqueta):
    if not os.path.exists(ruta):
        print(f"AVISO {etiqueta}: no existe {ruta}")
        return 0
    s = open(ruta, encoding="utf-8").read()
    orig = s
    n = 0
    for busca, reemplaza in parches:
        if busca.startswith("RE:"):
            pat = busca[3:]
            if re.search(pat, s, re.S):
                if reemplaza not in s:
                    s = re.sub(pat, lambda m: reemplaza, s, count=1, flags=re.S)
                    n += 1
            elif reemplaza in s:
                pass  # ya aplicado
            else:
                raise AssertionError(f"{etiqueta}: no se encontro /{pat}/")
        else:
            if busca in s:
                if s.count(busca) != 1:
                    raise AssertionError(f"{etiqueta}: patron ambiguo ({s.count(busca)}x): {busca[:70]}")
                s = s.replace(busca, reemplaza, 1)
                n += 1
            elif reemplaza and reemplaza in s:
                pass  # ya aplicado
            else:
                raise AssertionError(f"{etiqueta}: no se encontro: {busca[:90]}")
    if s != orig:
        open(ruta, "w", encoding="utf-8").write(s)
    return n


def aplicar(pasta):
    base = os.path.join(pasta, "assets", "perfil", "pecas", "rig2")
    n1 = _aplicar(os.path.join(base, "pessoa_svg.js"), PE, "pessoa_svg")
    n2 = _aplicar(os.path.join(base, "rig2.js"), RIG2, "rig2")
    n4 = _aplicar(os.path.join(pasta, "assets", "perfil", "pecas", "svg", "objetos.js"),
                  OBJ, "objetos")
    ruta_def = os.path.join(base, "pessoas_svg_def.js")
    n3 = 0
    if os.path.exists(ruta_def):
        s = open(ruta_def, encoding="utf-8").read()
        if "ESTILO REFERENCIA" not in s:
            open(ruta_def, "a", encoding="utf-8").write(RIGS)
            n3 = 1
    print(f"ESTILO_OK persona_svg={n1} rig2={n2} rigs={n3} objetos={n4} -> {pasta}")
    return n1 + n2 + n3 + n4


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    aplicar(sys.argv[1])
