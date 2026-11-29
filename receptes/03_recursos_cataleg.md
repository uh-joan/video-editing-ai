# R3 · Recursos: catàleg visual

**Objectiu:** saber què hi ha a cada pla de recurs, i en quin segon, per poder triar inserts que il·lustrin literalment el que diu la veu (regla 2 de la bíblia, §5).

**Skill:** `/cataleg` · **Script:** `"$VEA_PLUGIN"/tools/scripts/fulls_cataleg.py` · **Temps:** ~1 min de fulls per a 28 clips + la catalogació amb visió

## Pas 1 · Fulls de contacte (script)
```bash
source "${CLAUDE_PLUGIN_ROOT}/tools/env.sh"
"$VEA_PY" -I "$VEA_PLUGIN"/tools/scripts/fulls_cataleg.py --cap projectes/<cap>
```
Per a cada clip que no és entrevista, fa un full de fins a 24 fotogrames, amb el segon dins el clip escrit a cada fotograma. Crea l'esquelet `03_recursos/cataleg_recursos.tsv`.

## Pas 2 · Catalogació amb visió (Claude, seguint la skill)
Claude mira cada full i omple **una o més files per clip, una per cada tram útil** (un clip llarg pot tenir diversos moments diferents):

| Columna | Valors |
|---|---|
| `in_s`, `out_s` | Segons dins el clip del tram útil (estable, ben enquadrat): `in_s` és el primer fotograma bo i `out_s` l'**últim fotograma bo** del full. La precisió és la del full (±2–12 s); l'editor afina els punts a Resolve. |
| `escala` | `dron-zenital`, `dron-picat`, `dron-general`, `general`, `mitja`, `primer-pla`, `detall` |
| `accio` | Què passa, en poques paraules ("pescadors estiren la xarxa des de la platja") |
| `lloc` | `platja`, `aigua`, `port`, `carrer`, `plaça`, `interior`… |
| `moment` | `matí`, `migdia`, `tarda`, `nit` o `indeterminat` (si la llum no ho deixa saber; la data i l'hora de l'inventari poden ajudar) |
| `moviment_camera` | `fix`, `mà`, `seguiment`, `dron-avançant`, `dron-girant`… |
| `qualitat` | `bo`, `acceptable` o `dolent`, amb el motiu a `notes`. **`dolent`** = no es pot fer servir (desenfocat, tremolós, càmera a terra, subjecte tapat del tot). **`acceptable`** = es pot fer servir amb reserves (contrallum, cames o gent en primer terme però el subjecte es veu). |
| `temes` | Etiquetes del vocabulari comú, separades per comes (vegeu sota). Només el que **es veu**; si un tema es dedueix del context (p. ex. hi ha d'haver peix però no es veu), escriu-ho a `notes`, no a `temes`. |
| `frase_ideal` | El tipus de frase de l'entrevista que il·lustraria ("quan parla de les malletes"). Buida als trams `dolent`. |

**Vocabulari comú de temes** (per poder creuar-los amb l'índex de l'entrevista): `preparacio`, `cordes-xarxes`, `cercavila`, `port-barques`, `rem`, `entrar-aigua`, `calar`, `arrossegar`, `peix-captura`, `coves`, `repartiment-public`, `llotja-subhasta`, `maquinaria-barca`, `cases-poble`, `cosir-xarxes`, `cadira-buida` (i altres plans simbòlics), `feina-casa`, `fotos-arxiu`, `cavall-carro`, `comunitat-gent`, `menjar`, `festa-ball`, `nit`, `detall-mans`, `peus-aigua`, `paisatge`, `retrat`, `infants`, `gent-gran`.

Els trams dolents també es llisten (amb el motiu), perquè el guió sàpiga què evitar.

## Sortida
`03_recursos/cataleg_recursos.tsv` + `fulls/`.

## Validació (Rossegall, 29/11)
Prova a cegues, feta per dos subagents seguint la skill: 92 trams en 28 clips. Comparats amb els 32 plans que l'editor va fer servir de veritat (llegits de la pista V3 del projecte original, només en lectura):
- **30 (94 %) dins un tram útil**, 2 en part, 0 en trams dolents.
- Eina: `"$VEA_PLUGIN"/tools/scripts/valida_cataleg.py <cataleg.tsv> <referencia_resolve_v3.tsv>`.

## Límits
- Els fulls mostren 1 fotograma cada ≥2 s: una acció molt curta pot quedar entre dos fotogrames.
- L'arxiu *Orígens* és gran: s'hauria de catalogar una sola vegada en un catàleg compartit, no a cada capítol.
