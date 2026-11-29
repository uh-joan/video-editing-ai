# Informe final · Receptes de *Memòria salada*

*29/11/2026*

**Resultat:** hi ha un sistema complet de **11 receptes** (document + skill + scripts) que porta un capítol del material en brut fins a un **primer muntatge a DaVinci Resolve renderitzat i amb control de qualitat**. S'ha validat de dues maneres:
- **Rossegall_AI:** reconstrucció a cegues d'un capítol existent, comparada amb el muntatge de l'editor.
- **Pepita 2:** un capítol nou fet de cap a peus.

---

## 1. Pepita 2 (la prova real)

| | |
|---|---|
| Projecte de Resolve | **"Pepita 2"**, timeline **"Muntatge v8"** (la v1–v7 són versions anteriors; la v8 incorpora el feedback de repeticions i moviment, vegeu §1b) |
| Màster | `projectes/pepita2/08_render/Pepita2_master.mov` (5:28, H.264 1080p25, LPCM) |
| Versió web | `projectes/pepita2/08_render/Pepita2_web.mp4` (−13,9 LUFS, −1,4 dBTP) |
| Guió per llegir | `projectes/pepita2/04_guio/guio.md` |
| QC | `projectes/pepita2/08_render/qc.md`: **15/15 ✔** |
| Títol · rètol | "#La remendadora" · "Pepita Rodríguez · #alcantara" (títol i nom confirmats per l'usuari el 29/11) |
| Música | Daniel Catalá – Bloom (instrumental) |

**Contingut:** Pepita, remendadora de xarxes de les Cases d'Alcanar, i la vida de la dona del mariner.
- **Veu:** 49 fragments, 4:58 de veu, en l'ordre de l'entrevista.
- **Imatge:** 43 % d'inserts: port, llotja, cases, mans remendant (de l'arxiu *Orígens*), la cadira buida davant el mar com a imatge simbòlica, i drons a l'obert i al tancament.
- **Fora:** l'anècdota de l'ofegament (19:55–22:20) i dues frases sobre la mort del marit, per sensibles. Són opcions per a l'editor.

**Comparació amb el Pepita de l'editor** (llegit a Resolve en només lectura):
- **El seu és un altre format:** 13:18, gairebé tot entrevista (només 34 s d'inserts), amb la mosca "g".
- **Veu:** el **69 %** de la veu de Pepita 2 també la va triar l'editor. Ell va fer servir la meitat de l'entrevista, així que una tria a l'atzar coincidiria un 50 %.
- **L'editor sí que va fer servir l'anècdota de l'ofegament.**

### ✔ Decisions editorials
Tot confirmat per l'usuari (29/11): rètol **"Pepita Rodríguez"**, títol **"#La remendadora"** i **sense** l'anècdota de l'ofegament. Muntat, renderitzat i QC en ✔.

### 1b. Feedback de l'usuari sobre la v6 i correcció (29/11)
**1. Imatges repetides.** A la v6 hi havia:
- 2 plans repetits fotograma a fotograma: el dron de l'obert a 2:00 i la barca blava a 0:22 i 3:03;
- 6 preses repetides: la casa, la reixa, les xarxes, la cadira tres vegades i els drons;
- la barca al port 9 vegades i gent passejant 4 vegades.

Ningú portava el compte del que s'havia fet servir. A la v8 no es repeteix cap presa. Les úniques excepcions són dues, marcades `repetir-ok`:
- el vol de dron de l'obertura i el del tancament, amb parts diferents;
- la cadira buida, un motiu deliberat amb tres preses diferents.

**2. Moviments de càmera.** Els tres trams assenyalats (0:38, 0:57–0:59 i 2:45–2:48) són reals, i n'hi havia més:
- l'operador de la càmera A reenquadrava sovint, i a més hi havia plans de mans amb la càmera a la mà i derives lentes;
- a 0:38, la càmera B rep un cop.

Eina nova, `tools/scripts/moviment.py`:
- **Com mesura:** fotograma a fotograma, amb la mediana de 8 zones de la vora del quadre, perquè el moviment de la persona no compti.
- **Llindar:** s'adapta al soroll de cada càmera.
- **Deriva lenta:** detecta les derives amb un desplaçament net de 80 px o més.

**On s'aplica:**
- **Guió:** `guio.py` canvia de càmera quan la que toca es mou i obliga a tapar els talls que en resulten.
- **Inserts:** també rebutja els que tenen sacsejades i compara visualment tots els inserts entre ells.
- **Control de qualitat:** escaneja el màster.

**Resultat de la v8:**
- 9 fragments han canviat de càmera.
- Hi ha 8 inserts nous de cobertura.
- 13 inserts s'han canviat o tret.
- El control de qualitat surt sense cap moviment greu; els lleus, revisats a la imatge, són Pepita que es mou.

---

## 2. Les receptes

| # | Recepta | Skill | Validació |
|---|---|---|---|
| R0 | Entorn (ffmpeg, Whisper local, Resolve, fonts) | `/entorn` | `tools/check_env.sh` 11/11 ✔ |
| R1 | Inventari: formats, log/709, càmeres de l'entrevista (també partides en fitxers), pista de veu, sincronia | `/inventari` | Rossegall i Pepita: parelles i pista correctes; sincronia −0,01 s (igual que l'original) |
| R2 | Transcripció (Whisper large-v3-turbo) + índex temàtic | `/transcripcio` | El 97 % de la veu triada per l'editor de Rossegall era en blocs marcats "alt" |
| R3 | Catàleg visual dels recursos | `/cataleg` | El 94 % dels plans de l'editor eren en trams marcats útils |
| R4 | Guió de selecció ajustat a la paraula | `/guio` | Rossegall: mateix inici i final, 76 % de precisió; Pepita: 69 % |
| R5–R6 | Projecte i primer muntatge a Resolve | `/muntatge` | 107 i 144 elements col·locats, 0 errors |
| R7 | Color: LUT apresa del grade de l'editor + igualació de càmeres | (dins `/muntatge`) | Entrevista ΔE 2,6–3,8 respecte de l'original |
| R8 | Grafisme generat per codi (títol i rètol) + originals | (dins `/muntatge`) | Calibrat contra els PNG originals |
| R9 | Veu, música a mida, render, versió web, QC | (dins `/muntatge`) | 15/15 ✔ en tots dos capítols |
| R10 | Anàlisi d'un capítol de referència + arxiu *Orígens* | `/referencia` | Arxiu: 208 clips inventariats i amb fulls de contacte |
| — | Capítol sencer | `/capitol` | Pepita 2 |

Documents a `receptes/`, skills a `.claude/skills/`, scripts a `tools/scripts/`, format a `format/MEMORIA_SALADA.md`.

---

## 3. Errors trobats i corregits durant la prova

| Problema | Com es va trobar | Solució |
|---|---|---|
| **43 flaixos negres** de 3 fotogrames als talls d'entrevista | Revisió visual dels fulls de contacte (el QC no ho veia) | La imatge cobreix la pausa entre fragments; el QC revisa cada fotograma |
| **Càmera A tapada** a la prèvia | Revisió visual | `guio.py` compara la lluminositat A/B i fa servir la B |
| **LUT d'entrevista d'interior** que cremava la pell a l'exterior | Prova de la LUT sobre Pepita | Model nou (LUT oficial Panasonic + look senzill) i opció `--lut-entrevista recursos` |
| **Càmera partida** en 2 fitxers amb un forat de 8 s | Inventari de Pepita | Preses i sincronia per fitxer |
| Dron en log classificat com a Rec.709 | Full de contacte | Llindar per a 10 bits |
| Faltaven plans de mans remendant | L'agent del guió | Plans de l'arxiu `remendar`, catalogats i afegits |
| True peak del màster a −0,3 dBTP | QC | Limitador de veu a −2,5 dBFS → −1,8 dBTP |
| Render fallit després de canviar el rètol: Resolve recordava el `nom.mov` antic amb la mateixa ruta | Error del render ("Failed to decode") | `grafisme.py` desa cada versió amb un nom segons el contingut (`nom_<hash>.mov`) |
| Whisper "sent" paraules a la música | Detecció d'instrumentals | Només compten els segments amb confiança alta |

---

## 4. Estat de Resolve i del disc

- **Projectes creats** (no s'ha modificat cap projecte existent):
  - **"Rossegall_AI"**: Muntatge v1 (buida, d'un primer intent fallit), v2 (amb flaixos negres) i **v3 (bona)**.
  - **"Pepita 2"**: v1–v7 (anteriors) i **v8 (bona: "Pepita Rodríguez", sense repeticions ni plans moguts)**.
  - **"_AI_proves"**: proves de l'API; es pot esborrar.
- **Projectes llegits en només lectura:** Rosegall i Pepita.
- **LUTs** copiades a `/Library/Application Support/Blackmagic Design/DaVinci Resolve/LUT/VEA/`.
- **Disc:** `projectes/` ocupa ~4,5 GB (renders, gràfics ProRes, veu i música) i `tools/`, ~2,8 GB.

## 5. Següents passos recomanats
1. **Revisar Pepita 2 a Resolve** (timeline "Muntatge v8") i dir què canviaries. Cada correcció millora les skills.
2. **Catalogar amb visió l'arxiu *Orígens*** (skill `/cataleg` sobre `projectes/_arxiu`). Ja té l'inventari i els fulls fets; és el que més milloraria els inserts (menjar, nit, oficis).
3. **Un capítol de referència d'exterior:** si l'editor gradua Pepita 2, `/referencia` pot aprendre'n una LUT d'exterior específica.
4. **Opcional:** el servidor MCP "advanced" (Node.js) permetria escriure grades amb paràmetres i no només LUTs.
