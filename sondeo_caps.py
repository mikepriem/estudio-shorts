# -*- coding: utf-8 -*-
"""Sondea la escena: seek a t y vuelca tl.time() + opacidad de cada caption."""
import os
import subprocess
import sys

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

carpeta = os.path.abspath(sys.argv[1])
t = float(sys.argv[2])
html = open(os.path.join(carpeta, "index.html"), encoding="utf-8").read()
probe = (
    "tl.seek(%s);\n"
    "setTimeout(function(){\n"
    "  var out='TIME='+tl.time().toFixed(3)+'\\n';\n"
    "  for(var k=0;k<40;k++){\n"
    "    var e=document.getElementById('txt'+k);\n"
    "    if(!e) break;\n"
    "    out+='txt'+k+' op='+getComputedStyle(e).opacity+' | '+e.textContent+'\\n';\n"
    "  }\n"
    "  document.body.innerHTML='<pre id=sondeo style=\"font-size:26px\">'+out.replace(/</g,'&lt;')+'</pre>';\n"
    "}, 300);"
) % t
h2 = html.replace("tl.seek(0);", probe, 1)
assert h2 != html, "no se encontro tl.seek(0)"
ruta = os.path.join(carpeta, "sondeo.html")
open(ruta, "w", encoding="utf-8").write(h2)
salida = os.path.join(carpeta, ("sondeo_%g" % t).replace(".", "_") + ".png")
if os.path.exists(salida):
    os.remove(salida)
subprocess.run([
    CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
    "--user-data-dir=" + os.path.join(os.environ.get("TEMP", "."), "chrome_shot_tmp"),
    "--window-size=1080,1920", "--virtual-time-budget=8000",
    "--screenshot=" + salida, "file:///" + ruta.replace("\\", "/"),
], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print("OK" if os.path.exists(salida) else "FALLO")
