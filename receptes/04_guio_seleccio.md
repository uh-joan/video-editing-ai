# R4 · Guió de selecció (*paper edit*) — ✋ punt de control humà

**Objectiu:** decidir **què diu** el capítol (quins fragments de l'entrevista, en quin ordre) i **què es veu** mentre ho diu (quina càmera, quins inserts), amb temps precisos al fotograma. El resultat el valida una persona abans de muntar res a Resolve.

**Skill:** `/guio` · **Script:** `"$VEA_PLUGIN"/tools/scripts/guio.py` (+ `"$VEA_PLUGIN"/tools/scripts/sincronia.py`, complement de R1)

## Entrades
| De | Fitxer |
|---|---|
| R1 | `01_inventari/` (parella multicàmera, pista de veu) + `sincronia.tsv` |
| R2 | `02_entrevista/entrevista.json`, `entrevista_paragrafs.md`, `index_tematic.md` |
| R3 | `03_recursos/cataleg_recursos.tsv` |
| Format | `format/MEMORIA_SALADA.md` |

## Procés
1. **Sincronia** (si no s'ha fet): `"$VEA_PY" -I "$VEA_PLUGIN"/tools/scripts/sincronia.py --cap projectes/<cap>`. Correlaciona l'àudio de les dues càmeres de l'entrevista. A Rossegall dona −0,01 s, coherent amb el projecte real.
1b. **Moviment de càmera** (si no s'ha fet): `"$VEA_PY" -I "$VEA_PLUGIN"/tools/scripts/moviment.py --inventari --cap projectes/<cap>` (≈5× més ràpid que el temps real; llança-ho en segon pla). Mesura fotograma a fotograma les càmeres de l'entrevista i tots els recursos del catàleg i escriu `01_inventari/moviment.json` amb els trams on la càmera es mou (reenquadraments de l'operador, cops al trípode, sacsejades). Mesura 8 zones de la vora del quadre i en pren la mediana, perquè el moviment de la persona no compti. Llindars: entrevista > 2,5 px/fotograma (un trípode quiet fa ~0,2); recurs: tremolor > 6 px o > 60 px/fotograma (una panoràmica suau és vàlida).
2. **Esborrany** (Claude, seguint la skill): `04_guio/guio_esborrany.tsv`, amb el format de sota.
3. **Ajust i comprovació** (script): `"$VEA_PY" -I "$VEA_PLUGIN"/tools/scripts/guio.py --cap projectes/<cap>`
   - ajusta cada fragment a les **paraules exactes** (temps de Whisper, arrodonit a fotograma, amb 0,10 s de marge a l'entrada i 0,25 s a la sortida);
   - encadena la veu després de l'obert (13 s), alterna les càmeres A i B i calcula on va cada insert;
   - situa el grafisme segons la bíblia (títol, rètol sobre el primer pla general, mosca, crèdits, cartela);
   - **comprova** la veu total (4:30–5:15), la durada total (5–6 min), el % d'inserts (30–45 %), que no hi hagi trams de més de 35 s sense insert ni talls dins la mateixa càmera sense tapar, que els inserts siguin dins trams útils del catàleg i que tots els fragments s'hagin trobat a la transcripció;
   - **plans moguts** (des del feedback de Pepita 2): si la càmera triada es mou en algun tros visible del fragment, fa servir l'altra; si es mouen totes dues, és un ✘ i cal tapar-ho amb un insert. Els inserts amb sacsejades també són ✘;
   - **repeticions:** cada clip de recurs, una sola vegada (dos trams continus compten com un). Excepció: `repetir-ok` a les notes de tots dos usos, màxim 2, separats ≥ 60 s i sense fotogrames en comú;
   - **semblança visual** entre tots els inserts (fotograma central, lluminositat + color): ≥ 0,78 és ✘ (la mateixa casa, la mateixa barca), 0,72–0,78 és avís;
   - **varietat:** cap tema principal del catàleg més de 4 vegades;
   - escriu `recursos_lliures.md`: els trams del catàleg encara no usats i sense moviment, per tema. És d'on s'han de treure els inserts nous.
4. Claude repeteix els passos 2–3 fins que tot surt en ✔ (o els ✘ restants estan justificats).
5. **✋ L'usuari revisa `guio.md`** i l'aprova o el corregeix. Sense aprovació, no es passa a R6.

## Format de l'esborrany (`guio_esborrany.tsv`)
Columnes: `tipus id bloc sobre ent_in ent_out text_inici text_fi camera clip in_s durada_s posicio zoom notes`

| tipus | Camps que fa servir | Notes |
|---|---|---|
| `obert` | `clip in_s durada_s notes` | Plans abans de la veu, en ordre (≈13 s en total) |
| `veu` | `id bloc ent_in ent_out text_inici text_fi camera zoom` | `ent_in/out` en hh:mm:ss de l'entrevista (aproximats); `text_inici`/`text_fi` = 3–5 paraules **literals** de la transcripció; `camera` = `A`, `B` o `auto` (alterna) |
| `insert` | `sobre clip in_s durada_s posicio notes` | `sobre` = id del fragment de veu; `posicio` = `inici`, `mig`, `final`, `tall` (centrat sobre el tall amb el fragment següent), `tot` o `+N` (N s després de l'inici del fragment) |
| `tancament` | `clip in_s durada_s notes` | Plans finals; comencen 4 s abans que s'acabi la veu |

## Sortides (`04_guio/`)
- `guio.md`: el guió per llegir i aprovar (comprovacions, estructura, discurs amb text i inserts).
- `seleccio.tsv`: la **llista d'esdeveniments de muntatge** (pista, clip, src_in/out, rec_in/out, foses), que és l'entrada de R6.
- `guio.json`: el mateix en JSON.
- `recursos_lliures.md`: recursos no usats i nets de moviment, per tema.

## Validació
Prova a cegues sobre Rossegall: es compara el guió generat amb la selecció real (`referencies/rossegall/seleccio_entrevista.tsv` i la pista V3 de l'original). Resultats a la secció "Validació" de la skill.
