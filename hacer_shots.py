# -*- coding: utf-8 -*-
"""Capturas de escena con Chrome headless (sin PowerShell, que doble-codifica).

Uso: python hacer_shots.py <carpeta_escena> [t1,t2,...]
Salida: <carpeta_escena>/shot_<t>.png
"""
import os
import re
import subprocess
import sys

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"


def main():
    carpeta = os.path.abspath(sys.argv[1])
    tiempos = [float(x) for x in (sys.argv[2] if len(sys.argv) > 2 else "1.6,8.5,16.0").split(",")]
    html = open(os.path.join(carpeta, "index.html"), encoding="utf-8").read()
    for t in tiempos:
        nombre = ("shot_%g" % t).replace(".", "_")
        h2 = re.sub(r"tl\.seek\(0\);", "tl.seek(%s);" % t, html, count=1)
        ruta_html = os.path.join(carpeta, nombre + ".html")
        open(ruta_html, "w", encoding="utf-8").write(h2)
        salida = os.path.join(carpeta, nombre + ".png")
        if os.path.exists(salida):
            os.remove(salida)
        subprocess.run([
            CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
            "--window-size=1080,1920", "--virtual-time-budget=12000",
            "--screenshot=" + salida,
            "file:///" + ruta_html.replace("\\", "/"),
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        ok = os.path.exists(salida)
        print("SHOT", nombre, "OK" if ok else "FALLO")
        if not ok:
            sys.exit(1)


if __name__ == "__main__":
    main()
