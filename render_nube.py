# -*- coding: utf-8 -*-
"""Render en GitHub Actions con el motor de estudio-animado (sin usar tu PC).

Sube guion.json+ficha.json a tu repo, dispara el workflow, espera y descarga
el MP4 del artefacto. Config en config_cloud.json (en esta carpeta):
  {"repo": "tu_usuario/estudio-shorts", "token": "github_pat_..."}
o variables de entorno SHORTS_GH_REPO / SHORTS_GH_TOKEN.
Devuelve la ruta local del MP4 descargado, o None si algo falla.
"""
import os
import sys
import time
import json
import shutil
import zipfile
import subprocess

AQUI = os.path.dirname(os.path.abspath(__file__))


def _git_exe():
    cand = shutil.which("git") or r"C:\Program Files\Git\cmd\git.exe"
    return cand if cand and os.path.exists(cand) else ""


def cargar_config():
    cfg = {}
    ruta = os.path.join(AQUI, "config_cloud.json")
    if os.path.exists(ruta):
        try:
            cfg = json.load(open(ruta, encoding="utf-8"))
        except Exception:
            cfg = {}
    repo = os.environ.get("SHORTS_GH_REPO") or cfg.get("repo", "")
    token = os.environ.get("SHORTS_GH_TOKEN") or cfg.get("token", "")
    return str(repo).strip(), str(token).strip()


def _git(args, cwd, timeout=180):
    exe = _git_exe()
    if not exe:
        return 1, "sin git"
    r = subprocess.run([exe] + args, cwd=cwd, capture_output=True, text=True,
                       encoding="utf-8", errors="ignore", timeout=timeout)
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def _api(repo, token, metodo, ruta, cuerpo=None, timeout=60):
    import urllib.request
    url = f"https://api.github.com/repos/{repo}/{ruta}"
    data = json.dumps(cuerpo).encode("utf-8") if cuerpo is not None else None
    req = urllib.request.Request(url, data=data, method=metodo)
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Accept", "application/vnd.github+json")
    if data:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            cuerpo_r = resp.read()
            return resp.status, cuerpo_r
    except Exception as e:
        return 0, str(e).encode("utf-8", errors="ignore")


def _descargar_zip(repo, token, art_id, timeout=300):
    """ZIP del artefacto vía urllib SIN depender de requests.

    El endpoint 302 redirige a una URL firmada en otro host; si Authorization
    viaja a ese host la CDN responde 401. Este opener retira el header al
    saltar de host (requests lo hace solo; urllib no).
    """
    import urllib.request

    class _SinAuthAlRedirigir(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            nuevo = super().redirect_request(req, fp, code, msg, headers, newurl)
            if nuevo is not None:
                for hdr in ("Authorization", "authorization"):
                    nuevo.headers.pop(hdr, None)
                    nuevo.unredirected_hdrs.pop(hdr, None)
            return nuevo

    url = f"https://api.github.com/repos/{repo}/actions/artifacts/{art_id}/zip"
    req = urllib.request.Request(url)
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Accept", "application/vnd.github+json")
    op = urllib.request.build_opener(_SinAuthAlRedirigir)
    try:
        with op.open(req, timeout=timeout) as resp:
            return resp.read()
    except Exception as ex:
        print(f"[AVISO] descarga zip: {ex}", flush=True)
        return b""


def renderizar(guion, estilo, proyecto_dir, timeout_total=1500, dry_run=False):
    """Sube el guion, renderiza en Actions y descarga el MP4. None si falla."""
    repo, token = cargar_config()
    if not repo or not token:
        print("[AVISO] Nube sin configurar (falta config_cloud.json con repo+token).", flush=True)
        return None
    try:
        sys.path.insert(0, AQUI)
        import convertir_ficha as _cf
        ficha = _cf.convertir(guion, estilo)
    except Exception as ex:
        print(f"[AVISO] No se pudo convertir la ficha: {ex}", flush=True)
        return None
    # Archivos a publicar en el repo
    with open(os.path.join(AQUI, "guion.json"), "w", encoding="utf-8") as f:
        json.dump(guion, f, ensure_ascii=False, indent=1)
    with open(os.path.join(AQUI, "ficha.json"), "w", encoding="utf-8") as f:
        json.dump(ficha, f, ensure_ascii=False, indent=1)
    try:
        with open(os.path.join(AQUI, "palavras.json"), "w", encoding="utf-8") as f:
            json.dump({"palavras": _cf._palavras_de(guion)}, f, ensure_ascii=False, indent=1)
    except Exception:
        pass
    if dry_run:
        print("[DEV] dry-run: subiria guion+ficha y dispararia el workflow", flush=True)
        return None
    # Git: init si hace falta, commit y push con token (URL con token solo en el push)
    if not os.path.isdir(os.path.join(AQUI, ".git")):
        _git(["init", "-b", "main"], AQUI)
        _git(["config", "user.email", "estudio@local"], AQUI)
        _git(["config", "user.name", "EstudioCinematograficoIA"], AQUI)
    _git(["add", "-A"], AQUI)
    rc, _ = _git(["commit", "-m", f"short {ficha.get('id')} {int(time.time())}"], AQUI)
    # push (si no habia cambios, commit falla y el push es no-op)
    url_push = f"https://{token}@github.com/{repo}.git"
    rc, salida = _git(["push", url_push, "main"], AQUI, timeout=300)
    if rc != 0:
        print(f"[AVISO] git push fallo: {salida[-400:]}", flush=True)
        return None
    # Disparar workflow
    st, cuerpo = _api(repo, token, "POST", "actions/workflows/render-short.yml/dispatches",
                      {"ref": "main", "inputs": {"nota": str(ficha.get("id", "short"))}})
    if st not in (200, 204):
        print(f"[AVISO] No se pudo disparar el workflow (HTTP {st}).", flush=True)
        return None
    print("[PASO] Render en la nube lanzado (GitHub Actions + motor estudio-animado)...", flush=True)
    t0 = time.time()
    run_id = None
    while time.time() - t0 < timeout_total:
        time.sleep(15)
        st, cuerpo = _api(repo, token, "GET", "actions/runs?per_page=3")
        if st != 200:
            continue
        try:
            runs = json.loads(cuerpo.decode("utf-8", errors="ignore")).get("workflow_runs", [])
        except Exception:
            continue
        if not runs:
            continue
        run = runs[0]
        run_id = run.get("id")
        estado = run.get("status")
        print(f"[PASO] Nube: {estado} ({int(time.time()-t0)}s, run {run_id})", flush=True)
        if estado == "completed":
            if run.get("conclusion") != "success":
                print(f"[AVISO] El render en la nube termino con: {run.get('conclusion')}", flush=True)
                return None
            break
    if not run_id:
        print("[AVISO] Tiempo de espera de la nube agotado.", flush=True)
        return None
    # Descargar artefacto short-final
    st, cuerpo = _api(repo, token, "GET", f"actions/runs/{run_id}/artifacts")
    if st != 200:
        print("[AVISO] No se pudieron listar los artefactos de la nube.", flush=True)
        return None
    try:
        arts = json.loads(cuerpo.decode("utf-8", errors="ignore")).get("artifacts", [])
    except Exception:
        return None
    art = next((a for a in arts if a.get("name") == "short-final"), None)
    if not art:
        print("[AVISO] La nube no entrego el artefacto short-final.", flush=True)
        return None
    # OJO: la descarga del artefacto redirige a una URL firmada en otro host;
    # si el header Authorization viaja a ese host GitHub responde 401. Se usa un
    # opener que retira Authorization al saltar de host (sin depender de requests).
    zip_data = b""
    try:
        import requests as _rq
        _dl = _rq.get(f"https://api.github.com/repos/{repo}/actions/artifacts/{art['id']}/zip",
                      headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
                      timeout=300)
        if _dl.status_code == 200 and _dl.content[:2] == b"PK":
            zip_data = _dl.content
    except Exception:
        zip_data = b""
    if not zip_data:
        zip_data = _descargar_zip(repo, token, art["id"])
    if not zip_data or zip_data[:2] != b"PK":
        print("[AVISO] No se pudo descargar el video de la nube.", flush=True)
        return None
    destino = os.path.join(proyecto_dir, "video_nube.mp4")
    ruta_zip = os.path.join(proyecto_dir, "short_final.zip")
    open(ruta_zip, "wb").write(zip_data)
    try:
        with zipfile.ZipFile(ruta_zip) as zf:
            nombres = [n for n in zf.namelist() if n.lower().endswith(".mp4")]
            if not nombres:
                return None
            zf.extract(nombres[0], proyecto_dir)
            extraido = os.path.join(proyecto_dir, nombres[0])
            if os.path.abspath(extraido) != os.path.abspath(destino):
                shutil.copy2(extraido, destino)
    except Exception as ex:
        print(f"[AVISO] No se pudo abrir el ZIP de la nube: {ex}", flush=True)
        return None
    print(f"[PASO] Video de la nube descargado: {destino}", flush=True)
    return destino if os.path.exists(destino) else None


if __name__ == "__main__":
    if "--dry" in sys.argv:
        repo, token = cargar_config()
        print(f"CONFIG repo={'OK' if repo else 'FALTA'} token={'OK' if token else 'FALTA'}")
