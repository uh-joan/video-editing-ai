---
name: entorn
description: Comprova i repara l'entorn de video_edit_AI (ffmpeg, Whisper local, DaVinci Resolve Studio, servidor MCP, SSD, fonts de la sèrie). Fes-la servir abans de qualsevol recepta de Memòria salada, o quan una eina falla o no es troba.
---

# Entorn de video_edit_AI (recepta R0)

Recepta completa: `receptes/00_entorn.md`. Format de la sèrie: `format/MEMORIA_SALADA.md`.

## Passos

1. Executa `tools/check_env.sh` des de l'arrel del projecte. És només lectura.
2. Llegeix el resultat:
   - **Tot en verd:** digues-ho en una línia i continua amb la tasca.
   - **Avisos en groc:** explica'ls a l'usuari (p. ex. "obre DaVinci Resolve") i continua si la tasca no en depèn.
   - **Errors en vermell:** fes el que indica la línia "→". Abans de descarregar res (ffmpeg, model, paquets), demana permís a l'usuari dient què, d'on i quina mida té.
3. A qualsevol script o ordre que facin servir les receptes, comença amb `source tools/env.sh`. Això posa al PATH `ffmpeg`/`ffprobe` de `tools/bin`, defineix `$VEA_PY` (el Python del venv) i `HF_HOME` (el model local).
4. Executa els scripts Python amb `"$VEA_PY" -I` (mode aïllat).

## Regles

- **No modifiquis cap projecte existent de Resolve.** Llegeix-los sense tocar-los. Tot el que escriguis va a projectes nous amb el sufix `_AI`.
- No moguis ni esborris material de l'SSD ni de `material/`. El material nou es deixa on és (SSD) o es copia a `material/<cap>/`; mai es modifica.
- Resolve s'ha de controlar amb les eines MCP `davinci-resolve` quan estiguin carregades. Si no ho estan, fes servir `$RESOLVE_PY` amb `PYTHONPATH="$RESOLVE_SCRIPT_API/Modules"` i `import DaVinciResolveScript`, com fa `check_env.sh`.
