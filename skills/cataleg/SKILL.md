---
name: cataleg
description: Recepta R3 de Memòria salada. Fa fulls de contacte dels plans de recurs i els cataloga amb visió (trams útils amb segons d'entrada i sortida, escala, acció, qualitat, temes). Fes-la servir després de l'inventari i abans del guió.
---

# R3 · Catàleg visual dels recursos

> **Rutes del plugin.** El plugin és a `${CLAUDE_PLUGIN_ROOT}`. Cada ordre de Bash comença amb `source "${CLAUDE_PLUGIN_ROOT}/tools/env.sh"`, que defineix `$VEA_PLUGIN` (el codi), `$VEA_PY` (el Python), `$VEA_WORK` (la carpeta de treball, la que té `projectes/`) i `$VEA_SSD` (el disc del material). Les ordres s'executen des de la carpeta de treball, i `projectes/<cap>` és relatiu a ella.

Recepta completa: `${CLAUDE_PLUGIN_ROOT}/receptes/03_recursos_cataleg.md` (hi ha la definició de cada columna i el vocabulari de temes).

## Pas 1 · Fulls
```bash
source "${CLAUDE_PLUGIN_ROOT}/tools/env.sh"
"$VEA_PY" -I "$VEA_PLUGIN"/tools/scripts/fulls_cataleg.py --cap projectes/<cap>
```
Crea `03_recursos/fulls/<clip>.jpg` i l'esquelet `03_recursos/cataleg_recursos.tsv`.

## Pas 2 · Catalogar
Si hi ha més de 10 clips, reparteix-los entre 2–3 subagents. A cadascun li passes la llista de clips, la ruta dels fulls, aquesta skill i la recepta. Cadascun escriu `cataleg_<part>.tsv`, i al final les ajuntes a `cataleg_recursos.tsv`.

Per a cada full:
1. Mira la imatge sencera. Els números grocs són el segon dins el clip.
2. Separa el clip en **trams útils** (una fila per tram) quan l'acció o l'enquadrament canvien de manera clara. Un clip de 4 min sol tenir 3–6 trams; un de 15 s, 1.
3. Per a cada tram, omple totes les columnes de la recepta. `in_s` i `out_s` són els segons visibles als fotogrames que delimiten el tram.
4. A `temes` fes servir només el vocabulari comú (pots posar-ne diversos). A `frase_ideal`, descriu de què ha de parlar la veu perquè aquest pla l'il·lustri literalment.
5. Marca `qualitat = dolent` els trams desenfocats, tremolosos, tapats per gent o amb la càmera apuntant a terra, i explica per què a `notes`.

Format: TSV amb exactament les columnes de l'esquelet, sense tabuladors dins dels camps.

## Criteris (aclariments de la primera prova)
- **Trams dolents:** també es llisten (una fila amb `qualitat = dolent` i el motiu), perquè el guió sàpiga què evitar. Si el clip sencer no serveix, n'hi ha prou amb una fila.
- **`out_s`** = l'últim fotograma bo del full. La precisió és la del full; l'editor l'afina.
- **`lloc`:** fes servir els valors de la recepta i, si no encaixa, una paraula clara (`esplanada`, `moll`).
- **Temes:** només el que es veu. Les deduccions van a `notes`.

## Regles
- Descriu només el que es veu. No inventis noms de persones ni de llocs que no es puguin saber.
- No obris els vídeos sencers: n'hi ha prou amb els fulls.
- Per a qualsevol script, fes servir `$VEA_PY` (de `source "${CLAUDE_PLUGIN_ROOT}/tools/env.sh"`): el `python3` del sistema no funciona en aquest Mac.

## Validació (Rossegall, 29/11)
Dels 32 plans que va fer servir l'editor, el catàleg a cegues en tenia 30 (94 %) dins un tram útil i 2 en part. Cap no queia en un tram dolent. Validació: `"$VEA_PLUGIN"/tools/scripts/valida_cataleg.py`.
