# R5 + R6 · Projecte i primer muntatge a DaVinci Resolve

**Objectiu:** convertir la selecció aprovada (R4) en un projecte de Resolve amb la timeline muntada, a punt perquè l'editor la remati.

**Skill:** `/muntatge` · **Script:** `"$VEA_PLUGIN"/tools/scripts/munta_resolve.py` · **Temps:** ~5 s (sense contar la càrrega del material)

## Requisits
- DaVinci Resolve **Studio** obert, amb *External scripting* = Local (comprovació: `"${CLAUDE_PLUGIN_ROOT}/tools/check_env.sh"`).
- Fets: R4 (`04_guio/guio.json`), R7 (LUTs a `plantilles/luts` i a `…/DaVinci Resolve/LUT/VEA/`), R8 (`05_grafisme/`), R9a (`06_audio/veu.wav`, `musica.wav`).

## Ordre
```bash
source "${CLAUDE_PLUGIN_ROOT}/tools/env.sh"
PYTHONPATH="$RESOLVE_SCRIPT_API/Modules" "$RESOLVE_PY" "$VEA_PLUGIN"/tools/scripts/munta_resolve.py --cap projectes/<cap> --projecte "<Nom>_AI"
# per a un nom sense _AI (p. ex. "Pepita 2"), afegeix --nou-permes; només funciona si el projecte no existeix o l'ha creat l'eina
```

## Què construeix
| Pista | Contingut | Detall |
|---|---|---|
| V5 | Mosca "d" + crèdits | ProRes 4444 amb alfa, foses incloses |
| V4 | Títol, rètol, degradat, cartela | idem |
| V3 | Obert, inserts, tancament | zoom 110 % (LUMIX) o 100 % (dron 4K) |
| V2 | Càmera B (general) | zoom 109 % |
| V1 | Càmera A (pla mitjà) | zoom 110,5 % |
| A1 | Veu (`veu.wav`, fitxer sencer del lavalier ja tractat) | els temps del guió hi valen tal qual |
| A2 | Música (`musica.wav`, una sola peça amb l'envolupant) | sense trams dobles |

- **Color (R7):** a cada clip de càmera, la LUT apresa del seu grup al node 1 (`VEA/VEA_<grup>.cube`).
- **Seguretat:** només crea o obre projectes `…_AI` o projectes que ha creat ella mateixa (marca a `07_resolve/creat_per_vea.txt`). Si el projecte ja existeix, crea una timeline nova "Muntatge vN" i no toca les anteriors.

## Què ha de rematar l'editor
- Afinar els talls de veu i les respiracions (els talls van a la paraula, amb un marge de 0,10 s a l'entrada i 0,25 s a la sortida).
- Afinar el grade dels recursos (la LUT apresa dona la base; ΔE ~6 respecte del grade fet a mà).
- Transicions, si en vol (la sèrie fa servir talls secs).

## Lliçons de Pepita 2
- **Flaixos negres:** la veu té una pausa de 0,12 s entre fragments. Si la imatge de l'entrevista també s'aturava, hi havia 3 fotogrames negres a cada tall sense insert (43 a Pepita 2 i també a Rossegall_AI). Ara `guio.py` fa durar la imatge fins al fragment següent, i `render_qc.py` revisa cada fotograma.
- **Càmera tapada:** a la prèvia de Pepita, la càmera A encara tenia la tapa. `guio.py` compara la lluminositat de les dues càmeres en cada fragment i, si la A és fosca, fa servir la B.
- **Càmera partida:** la càmera A va gravar en dos fitxers amb 8 s de forat entre ells. `inventari.py` els uneix en una presa, `sincronia.py` sincronitza cada fitxer per separat i `guio.py` tria el fitxer correcte (o la B si cau al forat).
- **Interior o exterior:** opció `--lut-entrevista` (vegeu R7).

## Lliçons de l'API (Resolve 21.2)
- `AppendToTimeline`: `endFrame` **no s'inclou**; si dos clips se solapen a la mateixa pista, el segon es rebutja **sense error**. Per això l'script els col·loca un a un i registra els que fallen.
- Els PNG fixos duren com a màxim 5 s: per això el grafisme va en vídeo ProRes 4444.
- Els WAV agafen els fps del projecte quan s'importen: cal posar 25 fps **abans** d'importar.
- `SetLUT` només troba LUTs que són dins el directori mestre de Resolve (per això es copien a `LUT/VEA/`).

## Validació (Rossegall_AI, 29/11)
- 107 elements col·locats, 0 fallits; 67 LUTs aplicades.
- Mateix fotograma de font comparat amb l'original: **ΔE 2,4–3,2 a l'entrevista** (pràcticament idèntic) i ~8–12 als recursos (graduats a mà a l'original). Vegeu `projectes/rossegall_test/08_render/comparacio.md`.
