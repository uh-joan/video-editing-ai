---
name: inventari
description: Recepta R1 de Memòria salada. Inventaria el material d'un capítol (càmeres, formats, log/709, parella multicàmera de l'entrevista, millor pista de veu, alertes). Fes-la servir quan arribi material nou o abans de començar un capítol.
---

# R1 · Inventari del material

> **Rutes del plugin.** El plugin és a `${CLAUDE_PLUGIN_ROOT}`. Cada ordre de Bash comença amb `source "${CLAUDE_PLUGIN_ROOT}/tools/env.sh"`, que defineix `$VEA_PLUGIN` (el codi), `$VEA_PY` (el Python), `$VEA_WORK` (la carpeta de treball, la que té `projectes/`) i `$VEA_SSD` (el disc del material). Les ordres s'executen des de la carpeta de treball, i `projectes/<cap>` és relatiu a ella.

Recepta completa: `${CLAUDE_PLUGIN_ROOT}/receptes/01_ingesta_inventari.md`. Regles del format: `${CLAUDE_PLUGIN_ROOT}/format/MEMORIA_SALADA.md`.

## Passos

1. Si no s'ha fet en aquesta sessió, comprova l'entorn amb la skill `entorn`.
2. El material sol ser en un **disc dur extern** (README §4b): comprova que està connectat (`ls /Volumes`) i fes servir les rutes senceres, entre cometes (sovint tenen espais). Si el disc no és l'habitual, canvia'l a la configuració del plugin: `/plugin configure memoria-salada@gurugu` (camp "Disc del material"). No copiïs el material si no cal.
3. Pregunta o dedueix el **nom curt del capítol** (p. ex. `pepita2`) i les **carpetes de material**: l'entrevista, els recursos i, si n'hi ha, carpetes de `$VEA_SSD/Origens/`.
4. Executa des de la carpeta de treball (triga uns minuts amb material 4K; llança-ho en segon pla si passa de 2 min):
   ```bash
   source "${CLAUDE_PLUGIN_ROOT}/tools/env.sh"
   "$VEA_PY" -I "$VEA_PLUGIN"/tools/scripts/inventari.py --out projectes/<cap>/01_inventari <carpetes...>
   ```
5. Llegeix `resum.md` i `alertes.md` i explica a l'usuari, breument:
   - quants clips i minuts hi ha per carpeta, i de quines càmeres;
   - quina és la parella de l'entrevista i quina pista de veu es farà servir;
   - cada alerta i què vol dir per al muntatge (p. ex. 59,94 fps → salts; dron a 1080p → no admet zoom).
6. Si no s'ha trobat la parella multicàmera o la pista recomanada té un SNR baix (<20 dB), avisa-ho clarament: afecta R2.

7. Quan el catàleg (R3) estigui fet, cal mesurar el moviment de càmera (`"$VEA_PLUGIN"/tools/scripts/moviment.py --inventari`): ho demana la skill `guio`.

## Regles
- Només lectura: no moguis, no renomenis i no converteixis cap fitxer de material.
- No obris Resolve en aquest pas.
