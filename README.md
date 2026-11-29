# video_edit_AI · Guia d'ús

> **Per a qui és aquest document.** Principalment per a la IA (Claude Code) que treballa en aquesta carpeta: li explica com fer servir les skills, les receptes i el codi, i com acompanyar un **usuari nou que comença de zero**, el **Dani**. També el pot llegir el Dani: està escrit perquè s'entengui sense saber programar.
>
> Les regles que no es poden saltar són a `CLAUDE.md` (Claude Code el carrega sol a cada sessió).

---

## 1. Què és això, en dues frases

Un sistema que, a partir del **material en brut** d'un capítol de *Memòria salada* (l'entrevista gravada amb dues càmeres i els plans de recurs), fa **tota la feina mecànica d'un primer muntatge**: inventaria el material, transcriu l'entrevista, cataloga els recursos, proposa un guió, munta el capítol a **DaVinci Resolve** amb color, grafisme, veu i música, el renderitza i en comprova la qualitat. L'editor rep un projecte de Resolve ja muntat i el remata.

El sistema s'ha creat i validat amb dos capítols:
- **Rossegall** (`projectes/rossegall_test`): un capítol ja publicat, reconstruït a cegues per comparar-lo amb el de l'editor.
- **Pepita 2** (`projectes/pepita2`): un capítol nou fet de cap a peus. És **l'exemple de referència** per aprendre.

---

## 2. Per a la IA: com començar una sessió

1. Llegeix `CLAUDE.md` (regles) i aquest README.
2. Esbrina què vol l'usuari:

| L'usuari vol… | Què fas |
|---|---|
| **Aprendre** com funciona (primer dia) | Segueix la secció 3, "Primer dia amb el Dani" |
| Fer un **capítol nou** | Secció 5, o directament la skill `/capitol` |
| **Reprendre** un capítol o aplicar **feedback** | Secció 6: comença per `projectes/<cap>/CAPITOL.md` |
| Analitzar un **capítol acabat** de l'editor (per aprendre'n o comparar) | Skill `/referencia` |
| Que alguna eina **no funciona** | Skill `/entorn` i secció 10 |

3. Abans de qualsevol recepta, executa la skill `/entorn` (o `tools/check_env.sh`). Si tot surt en verd, digues-ho en una línia i continua.

---

## 3. Primer dia amb el Dani (usuari nou)

El Dani farà servir el sistema pel seu compte i n'anirà aprenent. Objectiu del primer dia: que entengui **què fa cada pas, on queden els resultats i on ha de decidir ell**. No cal que entengui el codi.

**Com acompanyar-lo:**
1. **Comprova l'entorn** (`/entorn`) i explica-li el resultat en llenguatge planer: "ffmpeg és l'eina que llegeix els vídeos; Whisper és el que transcriu; Resolve ha d'estar obert per muntar".
2. **Ensenya-li el resultat abans que el procés.** Obre amb ell:
   - el màster de Pepita 2: `projectes/pepita2/08_render/Pepita2_master.mov`;
   - el guió que el va generar: `projectes/pepita2/04_guio/guio.md` (text de cada fragment, càmera i inserts);
   - la fitxa del capítol: `projectes/pepita2/CAPITOL.md` (decisions i feedback);
   - a Resolve, el projecte **"Pepita 2"**, timeline **"Muntatge v8"**.
3. **Recorre els passos** amb la taula de la secció 4, mostrant per a cada pas la carpeta de Pepita 2 on n'és el resultat (`01_inventari/resum.md`, `02_entrevista/index_tematic.md`, `03_recursos/cataleg_recursos.tsv`, `04_guio/guio.md`, `08_render/qc.md`).
4. Explica-li **els dos moments en què decideix ell:**
   - **el guió** (quines frases i en quin ordre: és la decisió editorial);
   - **la revisió del muntatge** a Resolve (què canviaria). Cada cosa que digui es converteix en una millora de les eines (secció 6).
5. Proposa-li fer **el seu primer capítol** amb material nou (secció 5), pas a pas, amb la skill `/capitol` i aturant-te a cada punt de control per explicar què ha passat.

**Com parlar-li:** en català, frases curtes, sense jerga. Si fas servir un terme tècnic, explica'l la primera vegada (hi ha un glossari a la secció 11). Digues sempre on és el resultat (ruta del fitxer o nom del projecte i la timeline de Resolve) i què ha de mirar.

---

## 4. Mapa de carpetes

```
video_edit_AI/
├── README.md              ← aquesta guia
├── CLAUDE.md              ← regles per a la IA (es carrega sola)
├── format/
│   └── MEMORIA_SALADA.md  ← la "bíblia" de la sèrie: estructura, durades, pistes, color, so, grafisme, QC
├── receptes/              ← un document per pas (R0–R10): què fa, com, amb quines eines, com es va validar
├── .claude/skills/        ← les skills: instruccions pas a pas que segueix la IA (una per recepta)
├── tools/
│   ├── env.sh             ← "source tools/env.sh" a cada terminal: posa ffmpeg, Python i Resolve al lloc
│   ├── check_env.sh       ← comprova que tot funciona (només lectura)
│   ├── scripts/           ← el codi (Python): un script per feina
│   ├── bin/               ← ffmpeg i ffprobe
│   ├── venv/              ← el Python del projecte (Whisper, numpy…)
│   └── models/            ← el model de transcripció (funciona sense internet)
├── plantilles/            ← el que és comú a tots els capítols
│   ├── fonts/             ← tipografies de la sèrie (Acumin Pro, American Typewriter)
│   ├── musica/            ← la llibreria de música (12 pistes instrumentals)
│   ├── luts/              ← el color après del grade de l'editor (també copiades a la carpeta de LUTs de Resolve)
│   ├── rossegall_png/, cortines_originals/  ← grafisme original (mosca, crèdits, cartela…)
│   ├── grafisme.json      ← mides i posicions calibrades del títol i el rètol
│   ├── musica_usada.json  ← quina música ha fet servir cada capítol (perquè no es repeteixi)
│   └── CAPITOL_plantilla.md ← plantilla de la fitxa de capítol
├── projectes/             ← UNA CARPETA PER CAPÍTOL (vegeu a sota)
│   ├── pepita2/           ← capítol nou complet (l'exemple per aprendre)
│   ├── rossegall_test/    ← reconstrucció de validació
│   └── _arxiu/            ← inventari i fulls de contacte de l'arxiu compartit "Orígens"
├── material/              ← còpia LOCAL opcional del material (normalment es llegeix del disc extern: secció 4b)
│   └── rossegall/         ← entrevista/, recursos/, final/Rossegall.mov
├── referencies/
│   └── rossegall/         ← anàlisi a fons del capítol publicat (ANALISI_Rossegall.md, transcripcions, fulls)
└── docs/
    ├── PLA_RECEPTES.md    ← el pla original i les decisions de disseny
    └── INFORME_FINAL.md   ← l'informe de resultats i validacions
```

**Dins de cada capítol** (`projectes/<cap>/`), una carpeta per pas, numerada en ordre:

| Carpeta | Què hi ha | Fitxer per mirar primer |
|---|---|---|
| `CAPITOL.md` | **La fitxa del capítol**: dades, estat, decisions, feedback | aquest |
| `01_inventari/` | Llista de clips, càmeres, pista de veu, sincronia, moviment de càmera | `resum.md`, `alertes.md` |
| `02_entrevista/` | Transcripció (text, subtítols, paraules amb temps) i índex temàtic | `index_tematic.md` |
| `03_recursos/` | Fulls de contacte i catàleg dels plans de recurs | `cataleg_recursos.tsv` |
| `04_guio/` | Esborrany del guió, guió final, recursos encara lliures | `guio.md` |
| `05_grafisme/` | Títol, rètol, mosca, crèdits i cartela (vídeos amb transparència) | `titol.png`, `nom.png` |
| `06_audio/` | Veu tractada i música a mida | — |
| `07_resolve/` | Què s'ha muntat a Resolve | `muntatge.json` |
| `08_render/` | Màster, versió web i control de qualitat | `qc.md` |

---

## 4b. On és el material: disc dur extern (el cas habitual) o còpia local

**El cas normal és treballar llegint el material directament d'un disc dur extern**, sense copiar-lo a l'ordinador. Els vídeos en 4K ocupen molt (Pepita: unes desenes de GB; Rossegall: 116 GB), i totes les eines llegeixen de qualsevol carpeta. Al disc no s'hi escriu mai: tot el que es genera va a `projectes/<cap>/`, dins l'ordinador.

| Opció | Quan | Com |
|---|---|---|
| **Disc extern** (recomanada) | Gairebé sempre | Connecta el disc i passa les seves carpetes a `nou_capitol.py --material` i a l'inventari |
| **Còpia local** a `material/<cap>/` | Si cal treballar sense el disc o el disc és lent | Copia (no moguis) les carpetes a `material/<cap>/entrevista/` i `material/<cap>/recursos/`, i fes servir aquestes rutes |

**Com treballar amb un disc extern:**
1. **Connecta el disc** abans de començar. A macOS apareix a `/Volumes/<nom del disc>/`. Per veure quins discos hi ha connectats: `ls /Volumes`.
2. **Digues-li a l'eina quin és el disc**, si no és el de sempre. Per defecte és **Extreme SSD**. Per fer-ne servir un altre, escriu-ne la ruta a `tools/disc.local` (una sola línia, només per a aquesta màquina):
   ```bash
   echo "/Volumes/NomDelDisc" > tools/disc.local
   ```
   Si l'hi poses, `tools/check_env.sh` mira aquest disc; si no està connectat, avisa i diu quins discos hi ha. Les rutes del material no depenen d'això: es passen sempre senceres. L'únic que és al disc de sempre és l'arxiu compartit `Origens/`.
3. **Indica les carpetes del capítol** amb la ruta sencera i **entre cometes**. Els noms de disc i de carpeta sovint tenen espais (p. ex. `"/Volumes/Extreme SSD/Pepita /"`, amb un espai al final).
   ```bash
   "$VEA_PY" -I tools/scripts/nou_capitol.py --nom agusti2 --material "/Volumes/Extreme SSD/Agusti" "/Volumes/Extreme SSD/Recursos Agusti"
   ```
   Si una carpeta no existeix (disc desconnectat o nom mal escrit), `nou_capitol.py` avisa.
4. **El disc ha d'estar connectat** durant:
   - l'inventari, la transcripció, el catàleg i la mesura de moviment, perquè llegeixen els vídeos;
   - el muntatge i el render, perquè Resolve enllaça els clips directament al disc.

   El guió, el grafisme i l'àudio no el necessiten: treballen amb el que ja s'ha extret a `projectes/<cap>/`.
5. **Resolve recorda el disc pel seu nom.** Si un altre dia el disc es connecta amb un altre nom, o el material es copia a un altre lloc, Resolve mostra els clips com a "Media Offline". Hi ha dues solucions:
   - torna a connectar el disc amb el mateix nom;
   - a Resolve, selecciona els clips → *Relink Media* → la carpeta nova. Si és un projecte creat per aquesta eina, ho pot fer la IA amb `MediaPool.RelinkClips`.
6. **Velocitat:** un SSD per USB-C va bé. Amb un disc mecànic, la transcripció i la mesura de moviment van més lentes; si cal, fes una còpia local només de l'entrevista.

**Discos que coneixem ara:** **Extreme SSD**, amb aquestes carpetes:
- `Pepita /` (entrevista), `Recursos Cases Alcanar/` (recursos de Pepita);
- `Origens/` (arxiu compartit de la sèrie: `Rosegall`, `Miguel`, `DroneRosegall`, `Menjar`, `Proceso`, `remendar`…);
- altres capítols de l'editor.

La còpia local de Rossegall és a `material/rossegall/`. Vegeu també `material/LLEGEIX.md`.

---

## 5. Fer un capítol nou, pas a pas

La manera fàcil: **skill `/capitol`**, que encadena totes les altres. Aquest és el detall de què passa a cada pas. Totes les ordres s'executen des de l'arrel del projecte, després de `source tools/env.sh`.

### Pas 0 · Preparar
- Connecta el **disc extern** amb el material (secció 4b) i obre **DaVinci Resolve Studio** (cal per als passos 6–7). Executa `tools/check_env.sh`: ha de dir que el disc està connectat.
- Demana a l'usuari: **nom curt** del capítol (p. ex. `agusti2`), **carpetes de material al disc extern** (entrevista, recursos i, si n'hi ha, carpetes d'`Origens`; si no sap la ruta, mira-la amb ell amb `ls "/Volumes/<disc>"`), **títol** ("#Tema"), **nom complet** i **àlies** de l'entrevistat, i paraules de l'ofici (per ajudar la transcripció).
- Crea les carpetes i la fitxa:
  ```bash
  "$VEA_PY" -I tools/scripts/nou_capitol.py --nom agusti2 --persona "Nom Cognom" --alies "#àlies" --titol "#Tema" \
      --material "/Volumes/Extreme SSD/Agusti" "/Volumes/Extreme SSD/Recursos …"
  ```

### Els passos

| # | Pas | Skill | Què fa | Temps aprox. | Decideix l'usuari? |
|---|---|---|---|---|---|
| 1 | **Inventari** | `/inventari` | Llista cada clip (càmera, format, log o no), troba les dues càmeres de l'entrevista, tria la pista de veu i les sincronitza | 2–5 min | Revisar les alertes |
| 2 | **Transcripció** | `/transcripcio` | Whisper transcriu l'entrevista (local, sense internet) i la IA en fa un índex per temes, amb les millors frases | 5–15 min | — |
| 3 | **Catàleg** | `/cataleg` | Fulls de contacte de cada recurs; la IA els mira i apunta què s'hi veu, els trams útils i la qualitat | 10–20 min | — |
| 3b | **Moviment de càmera** | (dins `/guio`) | Mesura on es mouen les càmeres (reenquadraments, cops, sacsejades) per no fer-ho servir | ~1/5 del temps de material, en segon pla | — |
| 4 | **Guió** | `/guio` | La IA tria les frases i els inserts; `guio.py` ho ajusta a la paraula i ho comprova tot | 10–30 min | ✋ **Sí: aprova el guió** |
| 5 | **Grafisme i àudio** | `/muntatge` | Títol i rètol amb la tipografia de la sèrie; veu tractada; música instrumental a mida | 2 min | Confirmar nom i títol |
| 6 | **Muntatge a Resolve** | `/muntatge` | Crea el projecte, importa, munta les pistes, aplica el color | 2 min | — |
| 7 | **Render i QC** | `/muntatge` | Màster, versió web i unes 16 comprovacions automàtiques | 3 min | — |
| 8 | **Revisió visual** | `/muntatge` | La IA mira tot el màster en fulls de contacte | 5 min | ✋ **Sí: revisa a Resolve** |

Cada pas deixa el resultat a la seva carpeta i **actualitza `CAPITOL.md`**. Les ordres exactes de cada pas són a la seva skill i a la seva recepta (`receptes/0X_….md`).

### On es decideix (punts de control)
- **Guió (pas 4):** la IA presenta `guio.md` amb la durada, els blocs, la primera frase de cada bloc, què ha deixat fora (sobretot anècdotes i frases sensibles) i els dubtes. No es munta sense l'aprovació de l'usuari, tret que digui "fes-ho tot sense parar".
- **Muntatge (pas 8):** l'usuari mira el capítol a Resolve i diu què canviaria → secció 6.

---

## 6. Reprendre un capítol o aplicar feedback

1. Llegeix `projectes/<cap>/CAPITOL.md` (estat, decisions, feedback anterior) i `04_guio/guio.md`.
2. Tradueix el feedback a temps concrets: l'usuari parla en temps del **màster** (p. ex. "al minut 2:45"). Per saber què hi ha en aquell moment, mira `04_guio/guio.json` (cada esdeveniment té `rec_in`/`rec_out`) i fes una tira de fotogrames: `ffmpeg -ss 165 -t 4 -i 08_render/<nom>_master.mov -vf "fps=4,scale=240:-1,tile=8x2" -frames:v 1 tira.jpg`.
3. Corregeix on toqui:
   - **Discurs o inserts** → edita `04_guio/guio_esborrany.tsv` (fes-ne abans una còpia `.vN`) i torna a executar `guio.py` fins que tot surti en ✔. Els inserts nous es trien de `04_guio/recursos_lliures.md`.
   - **Rètol o títol** → `grafisme.py` amb el text nou.
   - **Música** → `audio.py musica --pista "<nom>.wav"`.
4. Torna a muntar: `munta_resolve.py` crea una **timeline nova** ("Muntatge vN+1") al mateix projecte i **no esborra les anteriors**. Després, `render_qc.py` i la revisió visual.
5. **Millora el sistema, no només el capítol.** Si el feedback revela un error que es pot repetir, corregeix l'eina (script o skill) i la recepta, i apunta-ho a la fitxa. Exemples reals de Pepita 2:
   - "surt la mateixa casa diverses vegades" → `guio.py` ara prohibeix repetir preses i compara visualment tots els inserts;
   - "hi ha moviments de càmera" → eina nova `moviment.py` i comprovacions al guió i al QC.
6. Actualitza `CAPITOL.md`: data, què s'ha dit, què s'ha canviat i quina és la timeline bona.

---

## 7. Les eines (scripts)

Totes a `tools/scripts/`. Els de Python s'executen amb `"$VEA_PY" -I tools/scripts/<script>.py`; els que parlen amb Resolve, amb `PYTHONPATH="$RESOLVE_SCRIPT_API/Modules" "$RESOLVE_PY" tools/scripts/<script>.py`.

| Script | Pas | Què fa |
|---|---|---|
| `nou_capitol.py` | 0 | Crea `projectes/<cap>/` amb les carpetes i la fitxa |
| `inventari.py` | 1 | Inventari del material, càmeres de l'entrevista, pista de veu, alertes |
| `sincronia.py` | 1 | Sincronitza les dues càmeres de l'entrevista per l'àudio |
| `transcriu.py` | 2 | Transcripció amb Whisper (temps per paraula) |
| `fulls_cataleg.py` | 3 | Fulls de contacte i esquelet del catàleg |
| `moviment.py` | 3b, 7 | Mesura el moviment de càmera (`--inventari` abans del guió; `--master` al QC) |
| `guio.py` | 4 | De l'esborrany al guió precís i comprovat (vegeu les comprovacions a sota) |
| `grafisme.py` | 5 | Títol, rètol, mosca, crèdits i cartela |
| `audio.py` | 5 | Veu (`veu`), música a mida (`musica`), detecció d'instrumentals (`instrumental`) |
| `iguala_cameres.py` | 5 | Iguala el color de la càmera A amb la B |
| `munta_resolve.py` | 6 | Crea el projecte i la timeline a Resolve (Resolve) |
| `render_qc.py` | 7 | Render, versió web i control de qualitat (Resolve) |
| `llegeix_resolve.py` | ref. | Llegeix una timeline de qualsevol projecte, **només lectura** (Resolve) |
| `aprendre_look.py` | ref. | Aprèn LUTs del grade d'un capítol acabat |
| `compara_render.py`, `valida_cataleg.py`, `valida_guio.py`, `alinea.py`, `informe.py` | ref. | Validació contra un capítol de l'editor |

**Què comprova `guio.py`** (tot ha de sortir en ✔):
- veu total de 4:30 a 5:15;
- durada total de 5 a 6 min;
- inserts al 30–45 % de la pantalla;
- cap tram de més de 35 s sense insert;
- cap tall dins la mateixa càmera sense tapar;
- inserts dins trams útils del catàleg;
- **cap pla mogut a pantalla**;
- **cap presa repetida**;
- **cap parell d'inserts massa semblants**;
- **varietat de temes**: cap tema en més del 30 % dels inserts;
- fragments trobats a la transcripció.

Llegeix també sempre els **avisos**.

---

## 8. DaVinci Resolve: què cal saber

- Cal la versió **Studio** (la gratuïta no es deixa controlar des de fora), amb *Preferences › General › External scripting using* = **Local**, i ha d'estar **oberta**.
- **Projectes existents = només lectura** (regla 1 de `CLAUDE.md`). Els projectes que ha creat aquesta eina: "Rossegall_AI", "Pepita 2" i "_AI_proves" (proves; es pot esborrar si l'usuari ho demana).
- Cada muntatge nou és una **timeline nova** dins el mateix projecte ("Muntatge v1", "v2"…). La bona és la que diu la fitxa del capítol.
- **El que l'API de Resolve no deixa fer** (límit de Blackmagic, no de la llicència):
  - retallar o moure un clip ja col·locat: per canviar el muntatge, es torna a muntar;
  - editar els paràmetres dels nodes de color: el color s'aplica amb una LUT i un CDL;
  - automatitzar la mescla a Fairlight: la veu i la música arriben ja mesclades en WAV.
- Les LUTs han de ser a `/Library/Application Support/Blackmagic Design/DaVinci Resolve/LUT/VEA/`, perquè Resolve només les troba allà.
- Si Resolve es tanca o es penja a mig muntatge, torna'l a obrir (`open -a "DaVinci Resolve"`) i repeteix el pas. No queda res a mitges: la timeline nova es crea de zero.

---

## 9. Lliçons apreses (llegeix-les abans de muntar)

| Problema que va passar | Com s'evita ara |
|---|---|
| **Flaixos negres** de 3 fotogrames entre fragments | La imatge cobreix la pausa; el QC revisa cada fotograma |
| **Càmera A tapada** (tapa de l'objectiu) | `guio.py` compara la lluminositat de les càmeres i fa servir la B |
| **LUT d'interior que cremava la pell** a l'exterior | `--lut-entrevista recursos` per a entrevistes a l'exterior; prova la LUT abans |
| **Càmera partida en 2 fitxers** | L'inventari i la sincronia treballen per fitxer |
| **Plans repetits** (la mateixa casa, la mateixa barca) | `guio.py` ho prohibeix i compara les imatges; `recursos_lliures.md` per triar-ne d'altres |
| **Moviments de càmera** (reenquadraments, cops) | `moviment.py` mesura les càmeres abans del guió; `guio.py` canvia de càmera; el QC escaneja el màster |
| **Render fallit** en canviar un gràfic | `grafisme.py` desa cada versió amb un nom diferent |
| **Nom del rètol equivocat** a la plantilla de la sèrie | Confirmar **sempre** el nom amb l'usuari |
| **El QC deia que tot estava bé, però no** | Revisió visual completa després de cada render |

---

## 10. Màquina nova o eines que fallen

**Si vens del repositori de GitHub** (`github.com/uh-joan/video-editing-ai`, que és públic): només hi ha el sistema. Per motius de llicència i de privacitat, s'hi ha deixat fora tot això (vegeu `.gitignore`), que cal posar a mà:
- **Fonts:** `plantilles/fonts/` (Acumin Pro i `AmericanTypewriter.ttc`). Venen de `Memòria Salada/01_Typos/`; vegeu `plantilles/fonts/README.md`.
- **Música:** les 12 pistes de la llibreria de la sèrie, a `plantilles/musica/`. Venen de `Memòria Salada/06_Musica/`.
- **LUT oficial de Panasonic:** "V-Log to V-709", a `plantilles/luts/VEA_lumix_vlog.cube`. Es descarrega de la web de Panasonic LUMIX.
- **Entorn local:** `tools/bin`, `tools/venv` i `tools/models`. Es reconstrueix amb `receptes/00_entorn.md`.
- **Capítols i referències:** `projectes/`, `referencies/` i `material/`. Tenen transcripcions d'entrevistes, que són dades personals, i vídeos. Es copien d'una màquina a l'altra a part, mai a GitHub.

- `tools/check_env.sh` diu què falta i com arreglar-ho (verd, groc i vermell). La recepta `receptes/00_entorn.md` explica com reconstruir l'entorn des de zero: ffmpeg, Python amb `uv`, Whisper i el model.
- **Tot el necessari és dins la carpeta**, menys cinc coses que depenen de la màquina:
  - DaVinci Resolve Studio;
  - el servidor MCP de Resolve a `~/mcp/davinci-resolve-mcp`: el seu Python (`$RESOLVE_PY`) és el que parla amb Resolve;
  - la còpia de les LUTs a la carpeta de LUTs de Resolve;
  - les fonts de la sèrie instal·lades, per si l'editor les vol fer servir a Resolve: són a `plantilles/fonts`;
  - el disc extern amb el material (secció 4b); si té un altre nom, escriu-lo a `tools/disc.local`.
- Recordatori: abans de descarregar res, demana permís (regla 4).

---

## 11. Glossari

| Paraula | Què vol dir aquí |
|---|---|
| **Càmera A / B** | Les dues càmeres de l'entrevista. **B** = pla general fix, amb la veu bona (micròfon de solapa); **A** = pla més tancat, des del costat |
| **Insert / recurs** | Un pla que no és l'entrevista (el port, les mans, una casa) i que es posa a sobre de la veu |
| **Fragment** | Un tros de l'entrevista que entra al capítol (3–20 s) |
| **Esborrany del guió** | `guio_esborrany.tsv`: la llista de fragments i inserts que escriu la IA; `guio.py` el converteix en el guió precís |
| **Log / V-Log / D-Log** | Gravació "plana", sense color, que s'ha de corregir; ho fa la **LUT** |
| **LUT** | Una taula de color: converteix la imatge plana en el look de la sèrie |
| **Títol, rètol, mosca, crèdits, cartela** | Grafisme de la sèrie: "#Tema" a l'inici; nom de l'entrevistat; la "d" a la cantonada; crèdits finals; pantalla final amb logos |
| **Màster / versió web** | El render final a qualitat alta / la còpia comprimida per a xarxes (−14 LUFS) |
| **QC** | Control de qualitat automàtic (`08_render/qc.md`) |
| **Timeline** | Una versió del muntatge dins el projecte de Resolve |
| **Orígens** | Arxiu compartit de plans de la sèrie a l'SSD; inventariat a `projectes/_arxiu` |

---

## 12. On aprofundir
- Format de la sèrie: `format/MEMORIA_SALADA.md`.
- Cada pas: `receptes/00_entorn.md` … `receptes/10_analisi_referencia.md`.
- Instruccions exactes que segueix la IA: `.claude/skills/<nom>/SKILL.md`.
- Com es va construir i validar tot: `docs/PLA_RECEPTES.md` i `docs/INFORME_FINAL.md`.
- Un exemple sencer: `projectes/pepita2/` (comença per `CAPITOL.md`).
