# R8 · Grafisme

**Objectiu:** tenir el grafisme de cada capítol fet per codi, idèntic a l'estil de la sèrie i amb la durada exacta del guió.

**Script:** `"$VEA_PLUGIN"/tools/scripts/grafisme.py` · **Configuració:** `estat/grafisme.json` (carpeta de treball; la base és `$VEA_PLUGIN/plantilles/grafisme.json`) (calibrada)

## Elements
| Element | Com es fa | Pista | Foses (fotogrames) |
|---|---|---|---|
| Títol "#[Tema]" + "Memòria salada" | **Generat**: Acumin Pro Light 381 px + American Typewriter Bold 140 px, alineat a la dreta (x 3539 en 4K) | V4 | 12/12 |
| Rètol nom + "#àlies" | **Generat**: Acumin Pro SemiBold 80 px + Regular 49 px, a baix a l'esquerra | V4 | 11/11 |
| Mosca "d" | PNG original (`rossegall_png/carme…png`) | V5 | — |
| Degradat cian | PNG original de la plantilla | V4 | 11/0 |
| Crèdits (versió curta) | PNG original (`creditsmemoria.png`) | V5 | 12/0 |
| Cartela (gurugú + logos) | PNG original | V4 | 0/11 |

Tots es converteixen a **ProRes 4444 1920×1080 25p amb alfa**, amb les foses incloses i la durada del guió (`04_guio/guio.json`).

## Ordres
```bash
# una sola vegada: calibrar contra els originals de Rossegall
"$VEA_PY" -I "$VEA_PLUGIN"/tools/scripts/grafisme.py --calibra
# per capítol
"$VEA_PY" -I "$VEA_PLUGIN"/tools/scripts/grafisme.py --cap projectes/<cap> --titol "#Lo Rossegall" --nom "Nom Complet" --alies "#Àlies"
```
Cada gràfic es desa també com a `<nom>_<hash>.mov`, i aquest és el que es munta. **Per què:** si es canvia un text i es reescriu el fitxer amb la mateixa ruta, Resolve fa servir la versió antiga que té a memòria i el render falla ("Failed to decode"). Va passar en canviar el rètol de Pepita 2. Després de canviar un gràfic, torna a muntar: es crea una timeline nova.

## Validació
`plantilles/grafisme_calibracio/*_comparacio.png`: el blanc és on el text generat i l'original coincideixen; el vermell només és a l'original i el cian només al generat. Només hi ha vores d'1–2 px (IoU de la tinta 0,83 al títol i 0,69 al rètol, amb traços prims). Els títols llargs es redueixen automàticament perquè no passin de 2700 px d'amplada en 4K.
