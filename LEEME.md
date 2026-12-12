# Render en la nube (GitHub Actions + Manim) — paso a paso para Mikael

Tu PC NO renderiza: solo sube el guion y baja el MP4 ya hecho. La calidad es de Manim (misma técnica que usa Claude para animar por código).

## Lo que ya quedó listo en esta carpeta
- `manim_scene.py` — la escena Manim que lee `guion.json` (título, personajes por estilo, caption palabra por palabra, barra de progreso).
- `guion.json` — guion de ejemplo (historieta, gallo ninja).
- `.github/workflows/render-short.yml` — el robot de GitHub que renderiza 720x1280 y entrega el MP4 como artefacto.

## Lo que SOLO tú puedes hacer (5 minutos, una sola vez)
1. Crea tu cuenta en https://github.com (si no tienes).
2. Crea un repositorio **público** llamado `estudio-shorts` (sin README obligatorio).
3. Crea un token: GitHub → Settings → Developer settings → Personal access tokens → **Fine-grained tokens**:
   - Repo: solo `estudio-shorts`. Permisos: **Contents: Read and write** y **Actions: Read and write**. Caducidad: 90 días (renovable).
4. Pégame aquí: la URL del repo (`https://github.com/TU_USUARIO/estudio-shorts`) y el token.

Con eso el agente sube cada guion, dispara el render en la nube, espera la luz verde y descarga el video a tu carpeta del proyecto en `D:`.

## Costo
Repositorio público = minutos de Actions estándar gratis. Cada Short consume ~2-6 minutos de robot. Sin tarjeta.
