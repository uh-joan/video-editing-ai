# R7 · Color: aprendre el look i aplicar-lo amb LUTs

**Objectiu:** que el material en log surti amb el look de la sèrie sense haver de graduar clip a clip. L'API de Resolve no deixa tocar els paràmetres dels nodes, però sí aplicar LUTs.

**Script:** `"$VEA_PLUGIN"/tools/scripts/aprendre_look.py` (una sola vegada, o quan canviï el look de referència) · **Aplicació:** dins `munta_resolve.py`

## Com aprèn
1. Llegeix (només en lectura) el projecte de referència: el clip, el tram de font, la posició i el zoom de cada pla (`referencia_items.tsv`).
2. Per a cada **grup de càmera** (`lumix_entrevista`, `lumix_recursos`, `dji_4k`, `dji_1080`), agafa fins a 40 instants on aquell clip és el que es veu i no està reenquadrat. Retalla la font amb el mateix zoom i l'aparella amb el fotograma del render final.
3. Ajusta una funció polinòmica RGB→RGB (grau 3, amb regularització) entre la font en log i el final graduat, i l'avalua en una graella 33³ → `plantilles/luts/VEA_<grup>.cube`.
4. Copia les LUTs a `/Library/Application Support/Blackmagic Design/DaVinci Resolve/LUT/VEA/` perquè `SetLUT` les trobi.

```bash
"$VEA_PY" -I "$VEA_PLUGIN"/tools/scripts/aprendre_look.py --render material/rossegall/final/Rossegall.mov --items projectes/rossegall_test/referencia_items.tsv \
   --out "$VEA_WORK/luts" --entrevista P1000649.MOV,P1016653.MOV
```

## Dos models (lliçó de Pepita 2)
- **Primera versió (polinomi de grau 3 directe de log a final):** a Rossegall era la més precisa (ΔE 2,9 a l'entrevista), però sobreajustava. Sobre l'entrevista exterior i assolellada de Pepita **cremava els blancs i exagerava el blau**: havia après la paret blanca i la camisa blava de Rossegall.
- **Versió actual per a LUMIX:** base = **LUT oficial Panasonic V-Log → V-709** (inclosa a Resolve), i a sobre un **look senzill** (corbes per canal fins a grau 3 + matriu, 10 paràmetres per canal). Té una mica menys de precisió a la referència però **generalitza** a escenes noves: a Pepita dona un look brillant i saturat sense artefactes.
- **Dron DJI:** polinomi de grau 3 (no hi ha LUT oficial de D-Log M a Resolve).

**Interior o exterior (Pepita 2):** la LUT `lumix_entrevista` s'ha après d'una entrevista en interior (paret blanca). A l'exterior amb sol puja massa les llums i crema la pell. Per a entrevistes a l'exterior, cal fer servir `lumix_recursos` (apresa de plans exteriors): `munta_resolve.py --lut-entrevista recursos`.

**Igualació de càmeres:** `iguala_cameres.py` mesura en log la diferència entre la càmera A i la B en instants sincronitzats (percentils 30–70 % per canal) i l'aplica com a CDL Offset a la A. A Pepita era petita (−0,015), però el pas queda per als casos en què una càmera vagi més sobreexposada o amb un altre balanç.

**Regla:** quan s'aprengui d'una referència nova, prova sempre la LUT sobre fotogrames d'un capítol **diferent**, amb una altra llum, abans de fer-la servir.

## Resultats (après de Rossegall, ΔE en fotogrames que el model no havia vist)
| Grup | Sense LUT | Polinomi (v1) | Panasonic + look (v2, actual) |
|---|---|---|---|
| Entrevista LUMIX V-Log | 24,0 | 2,9 | **3,4** |
| Recursos LUMIX V-Log | 13,1 | 5,8 | **5,9** |
| LUMIX general (tot junt) | 17,7 | — | 7,5 |
| Dron DJI 4K | 5,7 | **1,4** | — |
| Dron DJI 1080p | 0,5 | 0,6 (a l'original no tenien grade; el muntatge hi fa servir la del dron 4K) | — |

## Límits
- La LUT reprodueix el look **mitjà** del capítol de referència. Els plans que l'editor va graduar a part (més càlids, més contrastats) no es poden aprendre amb una sola LUT.
- Si un capítol nou es grava amb una llum molt diferent, la LUT dona la base i l'editor ha d'afinar l'exposició (node 2).
- Alternativa futura: el servidor MCP "advanced" (Node.js) pot escriure grades DRX amb paràmetres concrets.
