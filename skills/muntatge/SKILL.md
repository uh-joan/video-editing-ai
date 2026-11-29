---
name: muntatge
description: Receptes R5–R9 de Memòria salada. A partir del guió aprovat (R4): genera el grafisme, prepara la veu i la música, crea el projecte i el primer muntatge a DaVinci Resolve amb color, i en fa el render, la versió web i el control de qualitat. Fes-la servir després de /guio.
---

# R5–R9 · Del guió al render

> **Rutes del plugin.** El plugin és a `${CLAUDE_PLUGIN_ROOT}`. Cada ordre de Bash comença amb `source "${CLAUDE_PLUGIN_ROOT}/tools/env.sh"`, que defineix `$VEA_PLUGIN` (el codi), `$VEA_PY` (el Python), `$VEA_WORK` (la carpeta de treball, la que té `projectes/`) i `$VEA_SSD` (el disc del material). Les ordres s'executen des de la carpeta de treball, i `projectes/<cap>` és relatiu a ella.

Receptes: `${CLAUDE_PLUGIN_ROOT}/receptes/05_06_resolve_muntatge.md`, `07_color.md`, `08_grafisme.md`, `09_so_render_qc.md`. Regles: `${CLAUDE_PLUGIN_ROOT}/format/MEMORIA_SALADA.md`.

## Abans
- `"${CLAUDE_PLUGIN_ROOT}/tools/check_env.sh"` en verd i **DaVinci Resolve Studio obert**.
- `projectes/<cap>/04_guio/guio.json` existeix i el guió està aprovat (o l'usuari ha dit que no cal aprovar-lo).
- Necessites el **títol** ("#Tema"), el **nom complet** i l'**àlies** ("#àlies") de l'entrevistat. Pregunta'ls si no són a l'índex.
- Les LUTs `VEA_*.cube` han de ser a `$VEA_WORK/luts` (o, si no n'hi ha, a `$VEA_PLUGIN/plantilles/luts`) i a `/Library/Application Support/Blackmagic Design/DaVinci Resolve/LUT/VEA/`. Si no hi són, executa `aprendre_look.py` (${CLAUDE_PLUGIN_ROOT}/receptes/07_color.md).

## Passos (des de la carpeta de treball; `source "${CLAUDE_PLUGIN_ROOT}/tools/env.sh"`)
1. **Grafisme:** `"$VEA_PY" -I "$VEA_PLUGIN"/tools/scripts/grafisme.py --cap projectes/<cap> --titol "#…" --nom "…" --alies "#…"`
2. **Veu:** `"$VEA_PY" -I "$VEA_PLUGIN"/tools/scripts/audio.py veu --cap projectes/<cap>`
3. **Música:** `"$VEA_PY" -I "$VEA_PLUGIN"/tools/scripts/audio.py musica --cap projectes/<cap>` (tria automàtica d'una pista instrumental no usada, o `--pista`).
4. **Igualació de càmeres:** `"$VEA_PY" -I "$VEA_PLUGIN"/tools/scripts/iguala_cameres.py --cap projectes/<cap>` (offset de la càmera A respecte de la B, que s'aplica com a CDL).
5. **Resolve:** `PYTHONPATH="$RESOLVE_SCRIPT_API/Modules" "$RESOLVE_PY" "$VEA_PLUGIN"/tools/scripts/munta_resolve.py --cap projectes/<cap> --projecte "<Nom>_AI" --lut-entrevista <entrevista|recursos>`
   - `--lut-entrevista entrevista` per a entrevistes en **interior** (com Rossegall); `recursos` per a l'**exterior** amb sol (com Pepita). Si en dubtes, fes un fotograma de prova de cada una amb `ffmpeg … lut3d="$VEA_PLUGIN"/plantilles/luts/VEA_lumix_<x>.cube` i mira'ls.
   - Comprova a `07_resolve/muntatge.json` que `fallits` sigui buit i que no hi hagi LUTs fallides.
6. **Render + QC:** `PYTHONPATH="$RESOLVE_SCRIPT_API/Modules" "$RESOLVE_PY" "$VEA_PLUGIN"/tools/scripts/render_qc.py --cap projectes/<cap> --projecte "<Nom>_AI"` (~2–4 min). Ara també revisa la lluminositat de cada fotograma per trobar flaixos negres, i escaneja el moviment de càmera de tot el màster (`moviment.py --master`): un moviment greu és ✘, i els lleus es llisten per mirar-los.
7. **Revisa visualment TOT el màster** amb fulls de contacte (1 fotograma cada 4–6 s: `ffmpeg -vf "fps=1/5,scale=320:-1,tile=7x4"`) i mira'ls tots. El QC automàtic no ho veu tot: a Pepita 2 la revisió visual va trobar la càmera A tapada a la prèvia i una pell cremada per la LUT d'interior. Mira també cada moviment que llisti el QC (fes una tira a 4 fotogrames/s del tram) i que **cap pla es repeteixi**. Mira el títol, el rètol, els crèdits, la cartela, el color de les dues càmeres (han de casar) i que cap insert sigui fosc, desenfocat o no tingui sentit.
8. Explica a l'usuari el resultat: on és el projecte (el nom i la timeline), on són els fitxers (`08_render/`), el QC i què ha de rematar l'editor.

## Regles
- **Mai** escriguis en un projecte de Resolve que no sigui `_AI` o creat per aquesta eina (l'script ja ho impedeix: no ho saltis).
- Si `AppendToTimeline` rebutja un clip (solapament), corregeix el guió (R4) i torna a muntar. Una timeline nova no esborra l'anterior.
