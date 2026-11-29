---
name: entorn
description: Comprova, instal·la i repara l'entorn del plugin Memòria salada (carpeta de treball, ffmpeg, Whisper local, DaVinci Resolve Studio, servidor MCP, disc del material, fonts, música i LUTs de la sèrie). Fes-la servir abans de qualsevol recepta de Memòria salada, o quan una eina falla o no es troba.
---

# Entorn de video_edit_AI (recepta R0)

> **Rutes del plugin.** El plugin és a `${CLAUDE_PLUGIN_ROOT}`. Cada ordre de Bash comença amb `source "${CLAUDE_PLUGIN_ROOT}/tools/env.sh"`, que defineix `$VEA_PLUGIN` (el codi), `$VEA_PY` (el Python), `$VEA_WORK` (la carpeta de treball, la que té `projectes/`) i `$VEA_SSD` (el disc del material). Les ordres s'executen des de la carpeta de treball, i `projectes/<cap>` és relatiu a ella.

Recepta completa: `${CLAUDE_PLUGIN_ROOT}/receptes/00_entorn.md`. Format de la sèrie: `${CLAUDE_PLUGIN_ROOT}/format/MEMORIA_SALADA.md`.

## Passos

1. Executa la comprovació des de la carpeta de treball (és només lectura):
   ```bash
   source "${CLAUDE_PLUGIN_ROOT}/tools/env.sh"; bash "$VEA_PLUGIN/tools/check_env.sh"
   ```
2. Llegeix el resultat:
   - **Tot en verd:** digues-ho en una línia i continua amb la tasca.
   - **Avisos en groc:** explica'ls a l'usuari (p. ex. "obre DaVinci Resolve") i continua si la tasca no en depèn.
   - **Errors en vermell:** fes el que indica la línia "→" (vegeu la taula de sota).
3. A qualsevol script o ordre de les receptes, comença amb `source "${CLAUDE_PLUGIN_ROOT}/tools/env.sh"`. Això posa `ffmpeg`/`ffprobe` al PATH i defineix `$VEA_PY` (el Python del venv), `HF_HOME` (el model local) i les rutes.
4. Executa els scripts Python amb `"$VEA_PY" -I "$VEA_PLUGIN"/tools/scripts/<script>.py` (mode aïllat).

## Instal·lar o reparar (`tools/installa.sh`)

Ordre: `source "${CLAUDE_PLUGIN_ROOT}/tools/env.sh"; bash "$VEA_PLUGIN/tools/installa.sh" <pas>`. Amb `--prova` diu què faria sense fer res.

| Pas | Què fa | Baixa? |
|---|---|---|
| `carpeta` | Prepara la carpeta de treball: `projectes/`, `estat/`, `luts/` i el fitxer `.memoria-salada` | No |
| `ffmpeg` | Enllaça ffmpeg/ffprobe (Homebrew o una còpia antiga) a les eines del plugin; `--de <carpeta>` per indicar-ne una | No |
| `venv` | Python 3.12 + mlx-whisper, huggingface_hub, Pillow, numpy | **Sí, ~1,1 GB de PyPI** |
| `model` | Model Whisper large-v3-turbo (MLX) | **Sí, ~1,5 GB de Hugging Face** |
| `luts` | Copia les LUTs `VEA_*.cube` al directori de LUTs de Resolve (no en sobreescriu cap) | No |

- **Abans d'un pas que baixa coses, demana permís** a l'usuari dient què, d'on i quina mida té (regla 4). Llança'ls en segon pla: triguen uns minuts.
- **Carpeta de treball:** si la sessió no és en una carpeta de la sèrie, proposa `~/MemoriaSalada` (o la que digui l'usuari), crea-la amb el pas `carpeta` des d'allà i digues-li que obri Claude Code en aquella carpeta. Si té capítols d'un altre ordinador, s'han de copiar a `projectes/`.
- **Disc, música, fonts i servidor MCP** són a la configuració del plugin: `/plugin configure memoria-salada@gurugu`. La música i les fonts tenen llicència i no viatgen amb el plugin.

## Regles

- **No modifiquis cap projecte existent de Resolve.** Llegeix-los sense tocar-los. Tot el que escriguis va a projectes nous amb el sufix `_AI`.
- No moguis ni esborris material de l'SSD ni de `material/`. No esborris mai res de la carpeta de dades del plugin ni de la carpeta de treball sense que l'usuari ho demani. El material nou es deixa on és (SSD) o es copia a `material/<cap>/`; mai es modifica.
- Resolve s'ha de controlar amb les eines MCP `davinci-resolve` quan estiguin carregades. Si no ho estan, fes servir `$RESOLVE_PY` amb `PYTHONPATH="$RESOLVE_SCRIPT_API/Modules"` i `import DaVinciResolveScript`, com fa `check_env.sh`.
