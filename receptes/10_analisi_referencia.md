# R10 · Anàlisi de referència (enginyeria inversa d'un capítol acabat)

**Objectiu:** aprendre d'un capítol ja muntat per l'editor: com està fet, quines decisions va prendre, i quin look té. Serveix per alimentar la bíblia (`format/MEMORIA_SALADA.md`), per **validar** les receptes (comparar el que generen amb el que va fer l'editor) i per **aprendre el color** (R7).

**Skill:** `/referencia`

## Entrades
- El render final (`.mov`) del capítol.
- El projecte de Resolve del capítol, **només en lectura**.
- L'entrevista bruta (per alinear-hi la transcripció).

## Passos i eines
| # | Què | Eina |
|---|---|---|
| 1 | Metadades del màster | `ffprobe -show_format -show_streams` |
| 2 | Talls i fulls de contacte a 1 fps | `ffmpeg -vf "select='gt(scene,0.25)',showinfo"` i `fps=1,scale=320:-1,drawtext=…,tile=6x5` (vegeu `referencies/rossegall/ANALISI_Rossegall.md`) |
| 3 | Sonoritat, true peak, estèreo i espectrograma | `ebur128=peak=true`, `astats` sobre L−R, `showspectrumpic` |
| 4 | Lectura del projecte (posicions, trams de font, zooms, nodes) | `"$VEA_PLUGIN"/tools/scripts/llegeix_resolve.py --projecte "<Nom>" --out referencia_items.tsv` |
| 5 | Transcripció del final i de l'entrevista, i alineació frase a frase | `transcriu.py` (×2) → `alinea.py final.json entrevista.json alineacio.json` → `informe.py <dir> <sortida>` (selecció, marques ►, descarts) |
| 6 | Aprendre el look | `aprendre_look.py --render <final> --items referencia_items.tsv --entrevista <clipA>,<clipB>` |
| 7 | Reconciliar les lectures perceptiva i estructural, i actualitzar la bíblia | Claude (vegeu la skill) |

## Validació de receptes amb una referència
- Catàleg (R3): `valida_cataleg.py <cataleg.tsv> <referencia (V3)>`
- Guió (R4): `valida_guio.py <seleccio.tsv> <seleccio_entrevista.tsv> <referencia>`
- Render (R5–R9): `compara_render.py --cap … --render … --original … --items …`

## Arxiu *Orígens* (catàleg compartit)
El material d'arxiu es fa servir en diversos capítols i es cataloga **una sola vegada** a `projectes/_arxiu/`:
1. `inventari.py --sense-audio --out projectes/_arxiu/01_inventari <carpetes d'Orígens>` (sense mesurar àudio, que aquí no cal).
2. `fulls_cataleg.py --cap projectes/_arxiu`.
3. Catalogació amb visió (skill `cataleg`) de les carpetes que facin falta, a mesura que es necessitin (no cal fer-ho tot de cop).
4. Per fer-lo servir en un capítol: afegeix les files del catàleg i les de l'inventari d'aquelles carpetes al catàleg i a l'inventari del capítol.

## Lliçons de Rossegall (perquè no es repeteixin)
- L'anàlisi perceptiva sola es va equivocar en tres coses: d'on sortien els plans de nit (`Proceso`, no `Farolet`), que la música era una sola cançó repetida (i amb trams dobles) i que el grafisme són PNG. **Cal llegir sempre el projecte de Resolve.**
- La lectura de Resolve no veu el contingut visual ni sonor: **calen totes dues lectures.**
