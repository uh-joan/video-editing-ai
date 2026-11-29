# R1 · Ingesta i inventari del material

**Objectiu:** saber exactament què hi ha abans de tocar res: quins clips, de quina càmera, en quin format, quines són les càmeres de l'entrevista, quina pista d'àudio és la bona i què pot donar problemes al muntatge.

**Skill:** `/inventari` · **Script:** `"$VEA_PLUGIN"/tools/scripts/inventari.py` · **Temps:** ~4 min per a 116 GB (Rossegall)

## Entrada
Les carpetes de material del capítol: l'entrevista, els recursos i, si cal, carpetes de l'arxiu *Orígens*.

## Ordre
```bash
source "${CLAUDE_PLUGIN_ROOT}/tools/env.sh"
"$VEA_PY" -I "$VEA_PLUGIN"/tools/scripts/inventari.py --out projectes/<capitol>/01_inventari <carpeta1> <carpeta2> ...
```

## Què fa
1. **ffprobe** de cada fitxer de vídeo, imatge i àudio: càmera (deduïda pel nom: `P…` LUMIX, `DJI_` dron), resolució, fps, còdec, bits, durada, data, timecode i pistes d'àudio.
2. **Detecta log vs Rec.709** mesurant la lluminositat de 3 fotogrames: el log té els negres alçats (>5 %) i les llums altes baixes (<75 %).
3. **Aparella les càmeres de l'entrevista:** clips de més de 5 min amb la mateixa durada (±2 s) i inici separat menys de 15 min.
4. **Tria la pista de veu:** mesura cada pista d'àudio de l'entrevista (RMS, pic, soroll de fons) i recomana la de més relació senyal/soroll. A Rossegall encerta el lavalier: P1016653, pista 1, amb 34 dB de SNR.
5. **Genera alertes** de les incompatibilitats amb el format: fps diferents de 25, dron a 1080p (no admet zoom), imatges de mida estranya, fitxers a l'Escriptori, veu amb pics saturats.
6. **Tires de 8 fotogrames clau** per clip, per fer-se una idea ràpida.

7. **Moviment de càmera** (`"$VEA_PLUGIN"/tools/scripts/moviment.py --inventari`, després del catàleg R3): trams on es mouen les càmeres de l'entrevista i els recursos → `moviment.json`. El fa servir R4.

## Sortides (`01_inventari/`)
| Fitxer | Contingut |
|---|---|
| `resum.md` | Resum per carpeta + entrevista + pista recomanada |
| `inventari.tsv` / `.json` | Una fila per fitxer amb totes les dades |
| `parelles_multicam.tsv` | Càmeres de l'entrevista |
| `audio_pistes.tsv` | Mesures d'àudio i la pista recomanada |
| `alertes.md` | Problemes a resoldre abans de muntar |
| `tires/` | 8 fotogrames clau per clip |

## Validació (Rossegall)
- ✔ 30 fitxers, totes les càmeres identificades i tot detectat com a log.
- ✔ Parella P1000649 ↔ P1016653, amb l'inici separat 121 s.
- ✔ Pista recomanada: P1016653, pista 1 (lavalier).
- ✔ Detecta pics a 0 dBFS a la veu (no ho sabíem).

## Límits
- La càmera es deduïx pel nom del fitxer: amb càmeres noves, cal ampliar la funció `camera()`.
- El llindar log/709 és empíric: un pla molt fosc en 709 podria semblar log. Revisa la columna `corba` si alguna cosa no quadra.
