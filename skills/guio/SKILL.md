---
name: guio
description: Recepta R4 de Memòria salada. Construeix el guió de selecció (paper edit): quins fragments de l'entrevista, en quin ordre, amb quina càmera i quins inserts, ajustats al fotograma i comprovats contra la bíblia del format. Fes-la servir després de l'inventari, la transcripció i el catàleg, i abans de muntar a Resolve.
---

# R4 · Guió de selecció

> **Rutes del plugin.** El plugin és a `${CLAUDE_PLUGIN_ROOT}`. Cada ordre de Bash comença amb `source "${CLAUDE_PLUGIN_ROOT}/tools/env.sh"`, que defineix `$VEA_PLUGIN` (el codi), `$VEA_PY` (el Python), `$VEA_WORK` (la carpeta de treball, la que té `projectes/`) i `$VEA_SSD` (el disc del material). Les ordres s'executen des de la carpeta de treball, i `projectes/<cap>` és relatiu a ella.

Recepta: `${CLAUDE_PLUGIN_ROOT}/receptes/04_guio_seleccio.md` (format de l'esborrany). Regles: `${CLAUDE_PLUGIN_ROOT}/format/MEMORIA_SALADA.md` (§2 estructura, §3 discurs, §5 muntatge).

## Abans de començar
Llegeix sencers: la bíblia, `02_entrevista/index_tematic.md`, `02_entrevista/entrevista_paragrafs.md` i `03_recursos/cataleg_recursos.tsv`. Si no hi ha `01_inventari/sincronia.tsv`, executa `"$VEA_PLUGIN"/tools/scripts/sincronia.py`. Si no hi ha `01_inventari/moviment.json`, executa `"$VEA_PLUGIN"/tools/scripts/moviment.py --inventari --cap projectes/<cap>` en segon pla (uns minuts): sense això l'script no pot evitar els plans moguts. Per als scripts, `source "${CLAUDE_PLUGIN_ROOT}/tools/env.sh"` i `"$VEA_PY" -I`.

## Criteri editorial (el que fa que surti un capítol de Memòria salada)

**Pressupost de veu: 4:30–5:15 en total.**

| Tram | Veu aproximada | Contingut |
|---|---|---|
| Frase d'entrada | 5–10 s | La millor frase-titular que defineixi la tradició (la diu en off, sobre el dron) |
| Bloc ofici | ~1:30 | Què era, com es feia, la duresa, la recompensa |
| Bloc comunitat-memòria | ~1:00 | Com es vivia; una anècdota d'humor |
| Bloc tècnica-avui | ~1:00 | El detall pràctic de la recreació; pont amb el present |
| Bloc reflexió | ~0:45 | Biografia, homenatge, frase final de sentit |

1. **Només blocs `alt` i `alt (humor)` de l'índex.** Un `mitjà` només si cal per entendre's. Mai `baix`, `fora-de-fil` ni els descartables de la §8. Les frases `(sensible)` no s'hi posen: es llisten a l'usuari com a opció.
2. **Ordre cronològic de l'entrevista.** Es permeten com a màxim 2–3 desplaçaments, només per rematar un bloc (p. ex. un cop d'humor al final).
3. **Fragments de 3–20 s.** Per treure titubejos, repeticions, "bueno" o arrencades en fals, divideix una resposta en diversos fragments seguits. `text_inici`/`text_fi` són 3–5 paraules **copiades literalment** de la transcripció, que l'script farà servir per trobar el tall exacte.
   Pots tallar entre qualsevol parella de paraules, dividint en tantes files com calgui. Talla sempre les frases adreçades a l'equip ("ja ho heu vist"), els "no, no" de començament i els noms que no se sap què són.
4. **Frases-titular:** procura obrir i tancar cada bloc amb una frase-titular de la secció 5 de l'índex, però **l'ordre cronològic té prioritat**. Si un bloc no en té cap al lloc adequat, no la forcis. El capítol sí que ha d'acabar amb la frase final de sentit.
5. **Càmera:** deixa-la en `auto`. L'script ja fa que el primer fragment visible (no tapat per inserts) sigui la càmera B, per al rètol, i alterna la resta. Força `A`/`B` només per una raó concreta.
   **Columna `bloc`:** fes servir només `entrada`, `ofici`, `comunitat-memoria`, `tecnica-avui` o `reflexio`. Si l'índex classifica una frase en un altre bloc però l'ordre cronològic la porta aquí, val l'ordre cronològic.
6. **Inserts:**
   - Il·lustren **literalment** el que diu la veu: creua els temes del bloc amb `temes` i `frase_ideal` del catàleg.
   - Van en ràfegues de 2–6 plans d'1,5–5 s, de general a detall, cada 15–30 s de veu, amb **un 35–40 % de la pantalla** en total.
   - Fes servir `posicio = tall` per tapar els talls entre fragments.
   - Només trams amb `qualitat` `bo` o `acceptable`, i amb `in_s` + `durada_s` dins el tram.
   - El dron puntua: almenys un dron en cada canvi de bloc. També se'n pot fer servir dins d'un bloc, per a la rima visual.
   - Busca una **rima visual** amb **una altra presa** del mateix lloc, mai el mateix pla: la imatge de l'obert no es repeteix.
   - **Cap presa repetida** (feedback de l'usuari, Pepita 2): cada clip una sola vegada al capítol. Si la veu torna a dir "casa" o "barca", busca una altra casa o una altra barca a `recursos_lliures.md`. Tampoc encadenis el mateix motiu (barca amarrada, gent passejant) més de 3–4 vegades al capítol, encara que siguin clips diferents: varia l'escala i el lloc. Només un motiu simbòlic deliberat (p. ex. la cadira buida) pot tornar, amb `repetir-ok` a les notes, màxim 2 vegades i separades.
   - Abans de triar un tram, mira'l: les sacsejades i els cops de càmera no han de sortir mai.
7. **Obert:** 2–3 plans de dron (≈13 s) que acabin en la imatge més forta. La veu entra sobre un insert de dron (`posicio = inici` sobre el primer fragment), no sobre la cara.
8. **Tancament:** 1–2 plans de dron amb moviment (8–11 s). L'script el fa començar 4 s abans que s'acabi la veu: és intencionat, la frase final se sent sobre el dron (com a Rossegall).

## Iterar
1. Escriu `04_guio/guio_esborrany.tsv` (format a la recepta).
2. Executa `"$VEA_PY" -I "$VEA_PLUGIN"/tools/scripts/guio.py --cap projectes/<cap>` i llegeix les comprovacions.
3. Corregeix l'esborrany fins que tot surti en ✔. Si un ✘ es manté per una raó editorial, explica-la a `guio.md` a l'usuari.
4. ✋ **Presenta el guió a l'usuari:** la durada, els blocs amb la primera frase de cadascun, què s'ha deixat fora (sobretot les anècdotes i les frases sensibles) i els dubtes. No passis a R6 sense la seva aprovació.

## Què comprova l'script (i què corregeix sol)
- Ajusta cada tall a les paraules, amb marge, sense passar de la meitat del silenci amb la paraula veïna.
- Si dos fragments seguits se solapen a l'entrevista, retalla el primer i avisa.
- Avisa dels fragments de menys de 2 s o de més de 25 s.
- Si hi ha inserts solapats de fragments diferents, retalla el primer i avisa. El % de pantalla no compta els solapaments dues vegades.
- Assigna les càmeres i situa el grafisme. Si la càmera que tocava es mou (reenquadrament o cop), passa a l'altra i ho avisa; si es mouen totes dues, ✘ "pla mogut": tapa-ho amb un insert.
- ✘ si un insert té sacsejades, si una presa es repeteix, si dos inserts s'assemblen massa (mateixa casa o barca) o si un tema surt més de 4 vegades. Avisa dels parells força semblants: mira'ls.
Llegeix sempre la llista **d'avisos**, no només els ✔.

## Validació (Rossegall, 29/11)
Prova a cegues amb un subagent (33 fragments, 4:48 de veu, 5:17 en total):
- comença i acaba amb **les mateixes frases** que el muntatge real;
- el **76 %** de la veu triada també la va fer servir l'editor, amb la mateixa distribució pels trams de l'entrevista (tots dos se salten els minuts 15–20 i 25–30);
- el **88 %** dels inserts són dels mateixos clips que va fer servir l'editor, i un 29 % del mateix moment exacte.
Eina: `"$VEA_PLUGIN"/tools/scripts/valida_guio.py`.

## Regles
- No inventis text: tot el que diu la veu surt de la transcripció.
- No facis servir clips que no són al catàleg. Si l'arxiu *Orígens* no està catalogat, no el facis servir i digues-ho com a mancança.
