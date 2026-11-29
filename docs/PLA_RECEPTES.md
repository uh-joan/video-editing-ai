# Pla: receptes per replicar projectes tipus *Memòria salada*

**Objectiu:** convertir tot el que hem après de *#Lo Rossegall* en un sistema de receptes reutilitzables. Les receptes han de cobrir tot el cicle, de l'anàlisi del material en brut fins a una primera versió muntada a DaVinci Resolve, que l'editor acaba a mà.

**Data:** 29/11/2026 · **Estat: COMPLET.** Totes les fases fetes, inclosa la prova real "Pepita 2". Resultats i pendents a **`INFORME_FINAL.md`**.

---

## 1. D'on partim

### Fonts de coneixement

| Font | Què aporta | On és |
|---|---|---|
| **A. Anàlisi perceptiva** (aquesta sessió) | Com *es veu i se sent* el final: estructura, ritme, color, so, grafisme, la transcripció i el mapa de selecció de la veu | `analisi/ANALISI_Rossegall.md`, `analisi/*.tsv/txt`, [doc](https://claude.ai/artifact/EzRrBcWRAXQvCiHy1ptjrJ) |
| **B. Anàlisi del projecte a Resolve** (sessió "DaVinci Resolve MCP integration") | Com *està construït*: pistes, clips, zooms, grades, foses, música, media pool, render | [doc](https://claude.ai/artifact/CPwfYskQEA4TaiMouPh9Vt) |
| **C. Servidor MCP de Resolve** | Què es pot automatitzar i què no | `~/mcp/davinci-resolve-mcp` (v5.7.4, Resolve Studio 21.2) |
| **D. Arxiu de la sèrie** | Altres capítols i material compartit | `Extreme SSD/Origens/` (22 carpetes) + projectes a Resolve: Agusti, Origens, Palmeros, Pepita, RecordGuinesJota, ReelRossegall |

### Què ens diu la font B que corregeix la A

| Deducció A (perceptiva) | Realitat B (Resolve) |
|---|---|
| Port de nit i fanalets de `Farolet/` | Surten de `Proceso/` (P1004557, P1004574); `Farolet` no es fa servir |
| "Llit musical baix" | Una sola cançó, *Second Light – Exhalation*, muntada en 6 trossos per allargar-la, amb dos trams on sona doble (possible error) |
| Grafisme "fet a Resolve" | **PNG 4K amb transparència** a V4/V5, amb foses d'11–12 fotogrames; el bug "d" és una superposició PNG a V5 durant 6:22 |
| Color "LUT + grade" | Node únic amb **OFX CST** (V-Log → 709) + primàries, sense LUT, YRGB sense gestió de color |
| Multicàmera | Dues pistes apilades (V2 = càmera B a sobre, V1 = A a sota), sincronitzades per desplaçament de fitxer, sense clip multicàmera |

**Conclusió:** les dues anàlisis són complementàries. Una recepta d'anàlisi de referència ha de fer **les dues i reconciliar-les**.

### Què pot automatitzar Claude a Resolve (segons l'API i el servidor MCP)

| ✅ Sí | ⚠️ Amb rodeig | ❌ No (ho fa l'editor) |
|---|---|---|
| Crear projectes, bins, importar media | Línies de temps: construir-les de cop amb `AppendToTimeline` (in/out de font, pista, posició) o important FCPXML/OTIO; no es poden retallar ni moure clips després | Ajustar paràmetres de nodes de color un a un |
| Zoom, pan, tilt, opacitat (transform) | Color: aplicar un **DRX de referència** o un CDL/LUT, no dial per dial | Corbes i volums de Fairlight (lectura i escriptura limitades) |
| Marcadors, metadades, colors de clip | Transicions: es poden crear a 21.1+, però no llegir | Velocitat i rampes |
| Configurar i llançar renders | Títols: com a PNG pre-renderitzats (com a l'original), no com a Text+ editable | Fotogrames clau de l'inspector |
| Llegir tot el projecte per fer control de qualitat | | |

**Nota (29/11):** aquests límits són de l'**API de scripting de Blackmagic**, no de la llicència: ja tenim Studio 21.2. El paquet MCP inclou un **servidor "advanced" opcional** (Node.js) que llegeix i escriu fitxers `.drp/.drx` sense Resolve obert. Pot escriure **paràmetres de grade concrets**, calibrats contra Studio. Opció per a la fase 4 (R7, color): cal instal·lar Node.js, amb permís previ.

---

## 2. Arquitectura proposada

```
video_edit_AI/
├── PLA_RECEPTES.md                ← aquest document
├── format/
│   └── MEMORIA_SALADA.md          ← "bíblia" del format: totes les regles, mides i valors
├── receptes/                      ← una recepta = un pas del procés (llegible per humans)
│   ├── 00_entorn.md
│   ├── 01_ingesta_inventari.md
│   ├── 02_entrevista_transcripcio.md
│   ├── 03_recursos_cataleg.md
│   ├── 04_guio_seleccio.md        ← punt de control humà
│   ├── 05_resolve_projecte.md
│   ├── 06_resolve_muntatge.md     ← punt de control humà
│   ├── 07_color.md
│   ├── 08_grafisme.md
│   ├── 09_so_render_qc.md
│   └── 10_analisi_referencia.md   ← l'enginyeria inversa que hem fet avui, empaquetada
├── tools/                         ← scripts reutilitzables (Python + ffmpeg + MCP)
├── plantilles/                    ← DRX de color, PNG de grafisme, presets de render, music_cues
├── .claude/skills/                ← les mateixes receptes com a skills invocables (/ingesta, /munta…)
├── projectes/
│   └── <capitol>/                 ← sortides per capítol: inventari, transcripció, guió, EDL, QC
└── analisi/                       ← (ja existeix) anàlisi de Rossegall
```

**Doble format:** cada recepta existeix com a document per a persones (`receptes/`) i com a **skill de Claude Code** (`.claude/skills/`) que executa els passos amb els scripts de `tools/`. La recepta explica el *perquè*; la skill, el *com*.

---

## 3. Les receptes

Per a cada recepta: l'entrada, què fa, la sortida i les eines.

### R0 · Entorn
- **Problema detectat:** ffmpeg, Whisper i el model (1,6 GB) són ara a la **carpeta temporal de la sessió**, que pot desaparèixer.
- **Què fa:** ho mou a una ubicació durable (`~/video_edit_AI/tools/bin` + un entorn Python amb `uv`), i comprova Resolve Studio, el servidor MCP i el disc dur.
- **Sortida:** `tools/check_env.sh`, que diu en verd o vermell què hi ha i què falta.

### R1 · Ingesta i inventari del material
- **Entrada:** les carpetes de material d'un capítol.
- **Què fa:** ffprobe de tots els clips (càmera, resolució, fps, log/709, pistes d'àudio, timecode, data). **Detecta parelles multicàmera** (mateixa durada i inici proper), identifica la **millor pista d'àudio** (soroll de fons, pics) i marca les incompatibilitats (p. ex. dron a 59,94 fps en un muntatge de 25 fps, PNG de 2161 px).
- **Sortida:** `inventari.tsv` + tires de fotogrames per clip + `alertes.md`.

### R2 · Entrevista: transcripció i índex
- **Entrada:** l'entrevista (pista lavalier).
- **Què fa:** Whisper large-v3-turbo en català amb un *prompt* de vocabulari local (Ràpita, rossegall, vol, malletes…). Segmenta per temes i marca les frases-titular candidates, les anècdotes i les parts a descartar (prèvia, preguntes, autopresentació).
- **Sortida:** `transcripcio.txt/json` amb timecodes + `index_tematic.md`.

### R3 · Recursos: catàleg visual
- **Entrada:** les carpetes de recursos, el dron i l'arxiu *Orígens*.
- **Què fa:** fulls de contacte per clip, i descripció i etiquetatge de cada pla amb visió (escala general/mitjà/detall, acció, lloc, moment del dia, qualitat i moviment de càmera). Relaciona els plans amb els temes de l'entrevista (R2).
- **Sortida:** `cataleg_recursos.tsv` (clip, in/out útils, etiquetes, temes) + els fulls.

### R4 · Guió de selecció (*paper edit*) — ✋ punt de control humà
- **Entrada:** R2 + R3 + `format/MEMORIA_SALADA.md`.
- **Què fa:** proposa ~6 min de veu (~18 % de l'entrevista) en ordre cronològic, organitzats en 4 blocs, amb frases-titular, 1–2 moments d'humor i un final reflexiu. Assigna a cada frase la càmera (A/B, alternant) i les ràfegues d'inserts adequades, i marca les anècdotes potents que queden fora (com el naufragi).
- **Sortida:** `guio.md` (per llegir i corregir) + `seleccio.tsv` (màquina). **L'editor l'aprova o el corregeix abans de continuar.**

### R5 · Resolve: projecte
- **Què fa:** crea el projecte amb la configuració de la sèrie (1080p25, YRGB, Rec.709, nivells legals, optimized media ProRes 422 HQ, memòria cau a l'SSD), i els bins amb la mateixa estructura que Rossegall (`Miguel`, `Rosegall`, `DroneRosegall`, `Menjar`…). Importa el media i els gràfics. Els PNG es copien a l'SSD, no a l'Escriptori: era un dels problemes detectats.
- **Eina:** servidor MCP de Resolve.

### R6 · Resolve: muntatge — ✋ punt de control humà
- **Què fa:** construeix la timeline amb l'estructura de pistes de Rossegall:

  | Pista | Contingut |
  |---|---|
  | V5 | Superposició de marca ("d") + crèdits |
  | V4 | Títol, rètol de nom, cortines finals |
  | V3 | Inserts i dron |
  | V2 | Entrevista, càmera B (a sobre) |
  | V1 | Entrevista, càmera A (a sota) |
  | A1 | Veu (lavalier) |
  | A2/A3 | Música |

  Ho fa amb `AppendToTimeline` (o important un FCPXML generat des de `seleccio.tsv`), i aplica zooms base (~110 %) i *punch-ins* puntuals.
- **Sortida:** la timeline "Muntatge v1" a Resolve + `muntatge_v1.edl/otio` com a còpia de seguretat.
- **L'editor revisa el ritme i ho acaba a mà** (talls fins, respiracions, transicions).

### R7 · Color
- **Què fa:** exporta de Rossegall un **DRX de referència per a cada tipus de càmera** (LUMIX V-Log entrevista, LUMIX V-Log recursos, dron DJI) i l'aplica a cada clip del muntatge nou. Comprova que cap clip quedi sense grade (com DJI_0557/0574 a Rossegall).
- **Límit:** l'afinament pla a pla el fa l'editor.

### R8 · Grafisme
- **Què fa:** genera els PNG del capítol nou a partir de plantilles (títol "#[Tema]", rètol amb nom i "#àlies", crèdits) amb les tipografies i el cian #B9DFE2 de la sèrie, i els col·loca a V4/V5 amb foses de 12 fotogrames.
- **Cal decidir:** si partim dels fitxers de disseny originals (`~/Desktop/Tot/Memòria Salada/04_Arts/`) o regenerem els PNG per codi (pregunta 4).

### R9 · So, render i control de qualitat
- **So:** col·locar la música (amb foses i sense trams dobles), deixar la veu al davant i apuntar a la sonoritat de destinació.
- **Render:** dos presets: **màster** (H.264 alt o ProRes, PCM) i **web** (H.264, AAC, −14/−16 LUFS, −1 dBTP).
- **QC automàtic, en dues bandes:**
  - *Llegint Resolve:* clips sense grade, trams de música doble, talls sense fosa, desajustos de fps, desfasaments de sincronia d'1 fotograma, clips d'1 fotograma, media fora de l'SSD, projecte desat després del render.
  - *Mesurant el fitxer exportat:* LUFS, true peak, fotogrames negres o congelats, durada.
- **Sortida:** `qc.md` amb verd, groc o vermell per a cada punt.

### R10 · Anàlisi de referència (enginyeria inversa)
- **Què fa:** empaqueta el que hem fet avui. Analitza una peça acabada de dues maneres: **perceptiva** (talls, fulls de contacte, LUFS, espectrograma, grafismes) i **estructural** (lectura del projecte a Resolve). Hi afegeix la **transcripció alineada** amb l'entrevista bruta, reconcilia les dues lectures i actualitza `format/MEMORIA_SALADA.md`.
- **Ús:** passar-la pels altres capítols per fer el format més robust.

---

## 4. Fases d'execució

| Fase | Què | Resultat verificable |
|---|---|---|
| **1. Fonaments** | R0 (entorn durable) + `format/MEMORIA_SALADA.md` a partir de les dues anàlisis de Rossegall, amb les correccions | `check_env.sh` en verd; la bíblia del format revisada per tu |
| **2. Receptes d'anàlisi** | R1, R2, R3 com a scripts + skills | Executades sobre Rossegall, reprodueixen l'inventari, la transcripció i el catàleg |
| **3. Guió** | R4 | **Prova a cegues:** generar el guió de Rossegall des del brut i comparar-lo amb la selecció real (`seleccio_entrevista.tsv`): quantes frases coincideixen |
| **4. Resolve + grafisme** | R5–R9 (els gràfics es regeneren per codi) | Reconstruir Rossegall a un **projecte nou** ("Rossegall_AI"), sense tocar l'original, i comparar-lo amb l'original pla a pla |
| **5. Prova real: "Pepita 2"** | Totes les receptes sobre el material de *Pepita*, creant un projecte nou "Pepita 2" (l'original no es toca) | Un primer muntatge que l'editor valora; les diferències amb el *Pepita* original revelen què cal ajustar a la bíblia i a les receptes |

*Fora d'abast per ara (decisió 29/11):* analitzar els altres projectes de Resolve per generalitzar el format. La bíblia es basa només en Rossegall i s'ajustarà amb el que surti de la prova de Pepita 2.

**Regla de seguretat per a tot el procés:** els projectes existents a Resolve es llegeixen sense modificar-los. Tot el que s'escriu va a projectes nous amb el sufix `_AI`.

---

## 5. Decisions

| # | Tema | Decisió (29/11) |
|---|---|---|
| 1 | Format de les receptes | **Document + skill invocable** |
| 2 | Abast a Resolve | **Primer muntatge automàtic** (projecte, bins, timeline amb entrevista, inserts, gràfics, música i color base); l'editor l'acaba |
| 3 | Altres capítols | **Per ara no.** Quan estigui fet, prova real creant **"Pepita 2"** |
| 4 | Grafisme | **Regenerar els PNG per codi** (tipografies i cian de la sèrie + text de cada capítol) |
| 5 | Música | **Mig resolt:** hi ha una llibreria de la sèrie amb 12 pistes (`~/Desktop/Tot/Memòria Salada/06_Musica`). La recepta n'hi triarà una. Falta saber si hi ha criteri de tria (bíblia, dubte 3). |

**Conseqüència de la decisió 4:** cal identificar les tipografies exactes (la grotesca i la slab de màquina d'escriure) i tenir-les instal·lades. Si no són al Mac, es fa servir l'alternativa més propera i es marca a la bíblia.

---

## 6. Riscos

| Risc | Mitigació |
|---|---|
| L'API de Resolve no deixa moure ni retallar clips un cop posats | Generar la timeline sencera de cop (FCPXML/OTIO o `AppendToTimeline`), i regenerar-la si cal canviar-la |
| La transcripció en dialecte té errors | Fer servir els temps (fiables) per muntar, i revisar a mà el text només si va a subtítols |
| Un guió automàtic sense criteri editorial | El punt de control R4 és obligatori; la prova a cegues de la fase 4 mesura la qualitat |
| Eines a la carpeta temporal | Fase 1, R0 |
| Modificar un projecte real per error | Regla `_AI` + lectura sense modificar els projectes existents |
