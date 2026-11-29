---
name: referencia
description: Recepta R10 de Memòria salada. Analitza un capítol ja acabat (render + projecte de Resolve en només lectura + entrevista bruta) per aprendre'n l'estructura, la selecció de l'entrevista i el color, i per validar les receptes. També cataloga l'arxiu Orígens compartit. Fes-la servir quan arribi un capítol acabat de referència o calgui catalogar arxiu.
---

# R10 · Anàlisi de referència

> **Rutes del plugin.** El plugin és a `${CLAUDE_PLUGIN_ROOT}`. Cada ordre de Bash comença amb `source "${CLAUDE_PLUGIN_ROOT}/tools/env.sh"`, que defineix `$VEA_PLUGIN` (el codi), `$VEA_PY` (el Python), `$VEA_WORK` (la carpeta de treball, la que té `projectes/`) i `$VEA_SSD` (el disc del material). Les ordres s'executen des de la carpeta de treball, i `projectes/<cap>` és relatiu a ella.

Recepta: `${CLAUDE_PLUGIN_ROOT}/receptes/10_analisi_referencia.md`. Exemple complet: `referencies/rossegall/ANALISI_Rossegall.md` + `projectes/rossegall_test/`.

## Passos
1. **Perceptiu:** metadades, talls, fulls de contacte a 1 fps (mira'ls tots), sonoritat i espectrograma. Escriu `referencies/<cap>/ANALISI_<cap>.md` amb l'estructura de l'anàlisi de Rossegall.
2. **Estructural:** `llegeix_resolve.py --projecte "<Nom>"`. És **només lectura**: no desis res ni canviïs de timeline. Torna sempre al projecte que hi havia obert.
3. **Discurs:** transcriu el final i l'entrevista, alinea'ls (`alinea.py`) i genera la selecció (`informe.py`).
4. **Reconcilia:** on la lectura perceptiva i la de Resolve no coincideixen, val la de Resolve per a l'estructura i la perceptiva per al contingut. Anota les correccions a l'anàlisi.
5. **Bíblia:** actualitza `${CLAUDE_PLUGIN_ROOT}/format/MEMORIA_SALADA.md`. Si un valor es repeteix en dos capítols, passa a ser regla; si varia, posa'n el rang. No esborris les decisions de l'usuari.
6. **Color (opcional):** si el look del capítol és la nova referència, executa `aprendre_look.py` i explica la ΔE a l'usuari abans de substituir les LUTs (fes-ne una còpia de seguretat).

## Regles
- Projectes existents de Resolve: **només lectura**, sempre.
- Els fitxers grans (renders, wav) es queden on són; a `referencies/<cap>/` només hi van resultats lleugers.
