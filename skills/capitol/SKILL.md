---
name: capitol
description: Produeix un capítol sencer de Memòria salada a partir del material en brut (entrevista + recursos): inventari, transcripció, catàleg, guió, muntatge a DaVinci Resolve, color, grafisme, so, render i QC. Fes-la servir quan l'usuari vulgui fer un capítol nou de principi a fi.
---

# Capítol sencer (R1 → R9)

> **Rutes del plugin.** El plugin és a `${CLAUDE_PLUGIN_ROOT}`. Cada ordre de Bash comença amb `source "${CLAUDE_PLUGIN_ROOT}/tools/env.sh"`, que defineix `$VEA_PLUGIN` (el codi), `$VEA_PY` (el Python), `$VEA_WORK` (la carpeta de treball, la que té `projectes/`) i `$VEA_SSD` (el disc del material). Les ordres s'executen des de la carpeta de treball, i `projectes/<cap>` és relatiu a ella.

Punt d'entrada: `${CLAUDE_PLUGIN_ROOT}/README.md`. Pla i historial: `${CLAUDE_PLUGIN_ROOT}/docs/PLA_RECEPTES.md`. Format: `${CLAUDE_PLUGIN_ROOT}/format/MEMORIA_SALADA.md`. Cada pas té la seva skill: segueix-la.

| # | Skill | Sortida a `projectes/<cap>/` | Punt de control |
|---|---|---|---|
| 0 | `entorn` | — | — |
| 1 | `inventari` (+ `"$VEA_PLUGIN"/tools/scripts/sincronia.py`; accepta càmeres partides en diversos fitxers) | `01_inventari/` | Revisa les alertes |
| 2 | `transcripcio` | `02_entrevista/` | — |
| 3 | `cataleg` (també les carpetes d'arxiu triades) | `03_recursos/` | — |
| 3b | `"$VEA_PLUGIN"/tools/scripts/moviment.py --inventari` (en segon pla) | `01_inventari/moviment.json` | — |
| 4 | `guio` | `04_guio/` | ✋ L'usuari aprova el guió |
| 5 | `muntatge` | `05_grafisme/`, `06_audio/`, `07_resolve/`, `08_render/` | ✋ L'editor revisa el muntatge a Resolve |

## Fitxa del capítol
Cada capítol té `projectes/<cap>/CAPITOL.md`: dades (persona, títol, material, projecte de Resolve), estat de cada pas, decisions editorials i feedback. **Llegeix-la abans de fer res** en un capítol que ja existeix i **actualitza-la** en acabar cada pas.
Per a un capítol nou, crea-la (i les carpetes 01–08) amb:
```bash
"$VEA_PY" -I "$VEA_PLUGIN"/tools/scripts/nou_capitol.py --nom <cap> --persona "<Nom complet>" --alies "#<àlies>" --titol "#<Tema>" --material "<carpeta entrevista>" "<carpeta recursos>"
```

## Abans de començar, pregunta (o dedueix del material)
1. Nom curt del capítol (carpeta) i nom del projecte a Resolve (per defecte `<Tema>_AI`).
2. Carpetes de material: l'entrevista, els recursos i l'arxiu *Orígens* que es pugui fer servir.
3. Títol "#Tema", nom complet i "#àlies" de l'entrevistat, i vocabulari de l'ofici per a la transcripció.

## Arxiu *Orígens*
El catàleg compartit és a `projectes/_arxiu/03_recursos/cataleg_recursos.tsv` (vegeu `${CLAUDE_PLUGIN_ROOT}/receptes/10_analisi_referencia.md`, secció Arxiu). Per fer servir arxiu en un capítol, copia les files de les carpetes que encaixin amb el tema al catàleg del capítol, i les carpetes a l'inventari (perquè `munta_resolve.py` en trobi els fitxers).

## Exemples complets
- `projectes/rossegall_test/` → Resolve "Rossegall_AI" (reconstrucció d'un capítol existent per validar-ho tot).
- `projectes/pepita2/` → Resolve "Pepita 2" (capítol nou de cap a peus; l'informe és `${CLAUDE_PLUGIN_ROOT}/docs/INFORME_FINAL.md`).

## Si l'usuari diu "fes-ho tot sense parar"
Fes els punts de control tu mateix, amb criteri, i deixa'ls documentats perquè els revisi al final: `04_guio/guio.md` i un resum a l'informe del capítol.
